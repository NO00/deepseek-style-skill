#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency deterministic Chinese style-fingerprint auditor for deepseek-style.

Standard library only (Python 3.10+). Evaluates:
- Source-model flavor residue (GPT bureaucracy, Claude politeness/translationese, Gemini list uniformity)
- Sentence-length rhythm & burstiness (CV, short-sentence punches, super-long caps, choppy runs)
- Natural Chinese function-word density
- Mode-aware rhetorical budget (em-dashes, reframing contrasts)
- Anti-cringe guardrails (greasy internet filler, aphorism spam)
- Fact-preservation guard on compare (numbers, inline code spans, URLs, fenced code blocks)
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import statistics
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


MODE_PROFILES: dict[str, dict[str, Any]] = {
    "v3-tech": {
        "label": "V3 工程老司机体",
        "mean_len_range": (16.0, 28.0),
        "cv_min": 0.40,
        "short_ratio_range": (0.18, 0.38),
        "long_cap": 45,
        "long_ratio_max": 0.10,
        "func_density_min": 0.13,
        "em_dash_per_600_max": 1,
        "contrast_per_600_max": 1,
    },
    "r1-essay": {
        "label": "R1 锐评散文体",
        "mean_len_range": (18.0, 34.0),
        "cv_min": 0.42,
        "short_ratio_range": (0.14, 0.34),
        "long_cap": 50,
        "long_ratio_max": 0.12,
        "func_density_min": 0.14,
        "em_dash_per_600_max": 3,
        "contrast_per_600_max": 2,
    },
    "direct": {
        "label": "极简直给体",
        "mean_len_range": (12.0, 24.0),
        "cv_min": 0.36,
        "short_ratio_range": (0.22, 0.48),
        "long_cap": 42,
        "long_ratio_max": 0.08,
        "func_density_min": 0.14,
        "em_dash_per_600_max": 1,
        "contrast_per_600_max": 1,
    },
}

# Source-model flavor patterns: (family, label, compiled regex)
SOURCE_FLAVOR_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    # GPT-flavor bureaucracy & grand framing
    ("gpt", "趋势宏大开场", re.compile(r"随着.{0,24}?(?:快速|飞速|迅猛|不断|持续|蓬勃)发展")),
    ("gpt", "背景浪潮套语", re.compile(r"在.{0,20}?(?:大背景|背景|浪潮|时代)下")),
    ("gpt", "首先其次最后模板", re.compile(r"首先[\s\S]{0,160}?其次[\s\S]{0,160}?(?:最后|最终)")),
    ("gpt", "综上所述/总而言之", re.compile(r"综上所述|总而言之|总的来说|简而言之|综合来看")),
    ("gpt", "公文黑话(赋能/抓手等)", re.compile(r"赋能|助力|抓手|深度融合|全方位|多维度|新范式|提质增效|降本增效|全链条")),
    ("gpt", "重要意义/广阔前景套话", re.compile(r"(?:具有|具备).{0,10}(?:重要|重大).{0,10}(?:意义|价值)|(?:广阔|良好).{0,6}(?:应用)?前景")),
    ("gpt", "奠定基础/提供支撑套话", re.compile(r"(?:提供|奠定)(?:了)?.{0,6}(?:有力|坚实|重要)(?:的)?(?:支撑|基础|保障)|发挥(?:着)?.{0,6}(?:重要|关键|不可替代)(?:的)?作用")),
    ("gpt", "提供新思路收束", re.compile(r"为.{0,24}?提供(?:了)?(?:新的|有益的|重要的)?(?:思路|视角|参考|借鉴|启示)")),
    ("gpt", "不仅而且升华", re.compile(r"不仅.{1,30}?(?:而且|更是|更).{1,30}?(?:提升|降低|带来|推动|促进)")),
    # Claude-flavor politeness, hedging & translationese
    ("claude", "助手寒暄/客套", re.compile(r"这是一个(?:非常)?好的问题|希望(?:这些|以上)(?:信息|内容)?对(?:你|您)有所?帮助|很高兴为您解答")),
    ("claude", "防御性路标词", re.compile(r"值得(?:注意|一提|关注)的是|需要指出的是|不可否认(?:的是)?|显而易见|毋庸置疑|不言而喻|众所周知")),
    ("claude", "黏糊过渡词", re.compile(r"与此同时|换句话说|具体而言|进一步来说|在此基础上|诚然.{1,40}?但是")),
    ("claude", "强迫症双边平衡", re.compile(r"一方面[\s\S]{0,120}?另一方面|取决于(?:您|你)?的?具体(?:业务)?场景|并没有绝对的标准答案")),
    ("claude", "英文式长定语堆叠", re.compile(r"一个能够[^。！？\n]{12,50}?的(?:解决方案|架构|框架|系统|工具|方法)")),
    # Gemini-flavor smooth list & repetitive bridging
    ("gemini", "便于/有助于套话", re.compile(r"(?:从而|进而)?(?:便于|有助于)(?:用户|工程师|开发者)?(?:快速|有效|全面|进一步)")),
    ("gemini", "四字并列形容词堆叠", re.compile(r"(?:高效|稳定|安全|可靠|清晰|直观|全面|准确|灵活|便捷)(?:、|，)(?:高效|稳定|安全|可靠|清晰|直观|全面|准确|灵活|便捷)(?:、|，)(?:高效|稳定|安全|可靠|清晰|直观|全面|准确|灵活|便捷)")),
    ("gemini", "一是二是三是罗列", re.compile(r"一是[\s\S]{0,120}?二是[\s\S]{0,120}?三是")),
    ("gemini", "此外同时另外堆叠", re.compile(r"此外[\s\S]{0,120}?同时[\s\S]{0,120}?另外")),
]

# Anti-cringe guardrails: patterns that make fake-DeepSeek sound greasy or hollow
CRINGE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("油腻口水词", re.compile(r"说白了|你品[，,]?你细品|懂的都懂|家人们|咱就是说|绝绝子|狠狠拿捏|一整个爱住|直接起飞")),
    ("伪深度排比格言", re.compile(r"真正的[^。！？\n]{2,12}[，,][^。！？\n]{4,24}[。！？]\s*真正的[^。！？\n]{2,12}[，,]")),
    ("过度煽情叹号堆叠", re.compile(r"！[^。！？\n]{0,20}！[^。！？\n]{0,20}！")),
]

CONTRAST_RE = re.compile(r"(?:并非|不是|不只是|不仅仅是)[^。！？；\n]{1,30}?而是|与其说[^。！？；\n]{1,24}?不如说")
EM_DASH_RE = re.compile(r"——")
BOLD_BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]{2,18}\*\*\s*[：:]", re.M)

CHINESE_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
FUNC_CHARS = set("的了在把对跟给从就再才也都还只但可却而与和或并因为所以如果要是虽却得着过吧呢吗啊别没不先再")

FENCED_CODE_RE = re.compile(r"```[\s\S]*?```|~~~[\s\S]*?~~~")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
URL_RE = re.compile(r"https?://[^\s)>\]\"'”’]+")
NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?(?![A-Za-z0-9_])")
FRONTMATTER_RE = re.compile(r"\A---\r?\n[\s\S]*?\r?\n---\r?\n?")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？!?])\s*|(?<=\n)\s*")


@dataclass
class AuditReport:
    mode: str
    modeLabel: str
    totalChars: int
    chineseChars: int
    sentenceCount: int
    meanSentenceLen: float
    sentenceLengthStd: float
    sentenceLengthCV: float
    shortSentenceCount: int
    shortSentenceRatio: float
    longSentenceCount: int
    longSentenceRatio: float
    maxSentenceLen: int
    choppyRunMax: int
    functionWordDensity: float
    emDashCount: int
    contrastCount: int
    boldBulletStackCount: int
    sourceFlavorHits: list[dict[str, Any]]
    sourceFlavorTotal: int
    cringeHits: list[dict[str, Any]]
    cringeTotal: int
    styleFitScore: int
    scoreBreakdown: dict[str, int]
    warnings: list[str]
    suggestions: list[str]


def read_input_text(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8")


def strip_markdown_non_prose(text: str) -> str:
    """Remove frontmatter, fenced code blocks, tables, headings, and link URLs for prose auditing."""
    cleaned = FRONTMATTER_RE.sub("", text)
    cleaned = FENCED_CODE_RE.sub("\n", cleaned)
    cleaned = MD_LINK_RE.sub(r"\1", cleaned)
    cleaned = URL_RE.sub("", cleaned)

    prose_lines: list[str] = []
    for raw_line in cleaned.splitlines():
        line = raw_line.strip()
        if not line:
            prose_lines.append("")
            continue
        # Skip Markdown headings, horizontal rules, HTML comments, and pipe tables
        if re.match(r"^#{1,6}\s+", line):
            continue
        if re.match(r"^[-*_]{3,}$", line):
            continue
        if line.startswith("|") and line.endswith("|"):
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        # Strip blockquote marker & list prefix so sentence length reflects prose
        line = re.sub(r"^>+\s*", "", line)
        line = re.sub(r"^(?:[-*+]|\d+[.)、])\s+", "", line)
        # Remove markdown bold/italic wrappers without dropping text
        line = re.sub(r"\*\*([^*]+)\*\*", r"\1", line)
        line = re.sub(r"__([^_]+)__", r"\1", line)
        prose_lines.append(line)

    return "\n".join(prose_lines)


def split_sentences(prose: str) -> list[str]:
    parts: list[str] = []
    for block in re.split(r"\n+", prose):
        block = block.strip()
        if not block:
            continue
        for seg in re.split(r"(?<=[。！？!?])", block):
            seg = seg.strip()
            # Keep meaningful prose sentences (>= 3 non-space chars and containing CJK or letters)
            compact = re.sub(r"\s+", "", seg)
            if len(compact) >= 3 and re.search(r"[\u4e00-\u9fffA-Za-z]", compact):
                parts.append(compact)
    return parts


def max_choppy_run(lengths: list[int], threshold: int = 8) -> int:
    best = 0
    cur = 0
    for n in lengths:
        if n <= threshold:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def audit_text(text: str, mode: str = "v3-tech") -> AuditReport:
    if mode not in MODE_PROFILES:
        raise ValueError(f"Unsupported mode: {mode}. Choose from {list(MODE_PROFILES)}")

    profile = MODE_PROFILES[mode]
    prose = strip_markdown_non_prose(text)
    compact_prose = re.sub(r"\s+", "", prose)
    total_chars = len(compact_prose)
    cn_chars = CHINESE_CHAR_RE.findall(compact_prose)
    chinese_count = len(cn_chars)

    sentences = split_sentences(prose)
    lengths = [len(s) for s in sentences]
    sent_count = len(lengths)

    if sent_count > 0:
        mean_len = statistics.mean(lengths)
        std_len = statistics.pstdev(lengths) if sent_count > 1 else 0.0
        cv = (std_len / mean_len) if mean_len > 0 else 0.0
        short_count = sum(1 for n in lengths if n <= 14)
        short_ratio = short_count / sent_count
        long_count = sum(1 for n in lengths if n > profile["long_cap"])
        long_ratio = long_count / sent_count
        max_len = max(lengths)
        choppy_max = max_choppy_run(lengths, threshold=8)
    else:
        mean_len = std_len = cv = short_ratio = long_ratio = 0.0
        short_count = long_count = max_len = choppy_max = 0

    func_hits = sum(1 for ch in cn_chars if ch in FUNC_CHARS)
    func_density = (func_hits / chinese_count) if chinese_count > 0 else 0.0

    # Source-model flavor scan
    source_hits: list[dict[str, Any]] = []
    source_total = 0
    for family, label, pattern in SOURCE_FLAVOR_PATTERNS:
        matches = [m.group(0)[:36] for m in pattern.finditer(prose)]
        if matches:
            source_total += len(matches)
            source_hits.append(
                {
                    "family": family,
                    "signal": label,
                    "count": len(matches),
                    "samples": matches[:3],
                }
            )

    # Detect Gemini-style repetitive "**标题**：..." stacks (3+ consecutive or >=4 in doc)
    bold_bullets = BOLD_BULLET_RE.findall(text)
    bold_bullet_count = len(bold_bullets)
    if bold_bullet_count >= 4:
        source_total += 1
        source_hits.append(
            {
                "family": "gemini",
                "signal": "机械加粗标签清单堆叠",
                "count": bold_bullet_count,
                "samples": [b.strip()[:28] for b in bold_bullets[:3]],
            }
        )

    # Anti-cringe scan
    cringe_hits: list[dict[str, Any]] = []
    cringe_total = 0
    for label, pattern in CRINGE_PATTERNS:
        matches = [m.group(0)[:36] for m in pattern.finditer(prose)]
        if matches:
            cringe_total += len(matches)
            cringe_hits.append({"signal": label, "count": len(matches), "samples": matches[:3]})

    em_dash_count = len(EM_DASH_RE.findall(prose))
    contrast_count = len(CONTRAST_RE.findall(prose))

    # --- Explainable Scoring (0..100) ---
    # 1. Detox score (35 pts): penalize source-model residue
    detox_score = max(0, 35 - source_total * 7)

    # 2. Rhythm score (30 pts): CV, short-sentence punch, long-sentence cap, mean len
    rhythm_score = 30
    warnings: list[str] = []
    suggestions: list[str] = []

    if sent_count >= 4:
        if cv < profile["cv_min"]:
            gap = profile["cv_min"] - cv
            rhythm_score -= min(12, int(math.ceil(gap * 45)))
            warnings.append(f"句长节奏偏均匀（CV={cv:.2f} < {profile['cv_min']:.2f}）。")
            suggestions.append("拉大长短句反差：把说明句和 6–14 字短断言/提醒句交错排布。")

        s_min, s_max = profile["short_ratio_range"]
        if short_ratio < s_min:
            rhythm_score -= 8
            warnings.append(f"极短句偏少（<=14字占比 {short_ratio:.1%} < {s_min:.0%}）。")
            suggestions.append("在关键边界或结论处补少量 6–14 字短句收口（不要硬拆正常复句）。")
        elif short_ratio > s_max + 0.12:
            rhythm_score -= 6
            warnings.append(f"短句过多（<=14字占比 {short_ratio:.1%}），容易显得碎。")
            suggestions.append("把连续碎句合并回自然复句，保留节奏感而不是电报体。")

        if long_ratio > profile["long_ratio_max"]:
            rhythm_score -= 8
            warnings.append(f"超长句偏多（>{profile['long_cap']}字占比 {long_ratio:.1%} > {profile['long_ratio_max']:.0%}）。")
            suggestions.append(f"把超过 {profile['long_cap']} 字的复合长句在自然意群处切开。")

        lo_mean, hi_mean = profile["mean_len_range"]
        if mean_len > hi_mean + 4:
            rhythm_score -= 4
            warnings.append(f"平均句长偏长（{mean_len:.1f}字）。")

        if choppy_max >= 4:
            rhythm_score -= 8
            warnings.append(f"出现连续 {choppy_max} 个极短碎句（<=8字），有结巴电报感。")
            suggestions.append("合并连续 4 句以上的极短碎片。")
    rhythm_score = max(0, rhythm_score)

    # 3. Naturalness score (20 pts): Chinese function-word density & rhetorical budget
    natural_score = 20
    if chinese_count >= 80 and func_density < profile["func_density_min"]:
        natural_score -= 8
        warnings.append(f"中文日常虚词密度偏低（{func_density:.1%} < {profile['func_density_min']:.0%}），略显书面/电报腔。")
        suggestions.append("自然融入“把/就/得/了/要是/先…再…”等汉语虚词，减少名词硬堆。")

    scale = max(1.0, total_chars / 600.0)
    em_budget = int(math.ceil(profile["em_dash_per_600_max"] * scale))
    contrast_budget = int(math.ceil(profile["contrast_per_600_max"] * scale))

    if em_dash_count > em_budget:
        natural_score -= min(8, (em_dash_count - em_budget) * 4)
        warnings.append(f"破折号（——）偏多（{em_dash_count} 处，当前模式建议 <= {em_budget} 处）。")
        suggestions.append("把多余的破折号改回冒号、逗号或直接断句。")

    if contrast_count > contrast_budget:
        natural_score -= min(8, (contrast_count - contrast_budget) * 4)
        warnings.append(f"“不是…而是…”反转句偏密（{contrast_count} 处，建议 <= {contrast_budget} 处）。")
        suggestions.append("删掉不必要的戏剧化反转，只保留真正纠偏的对比。")
    natural_score = max(0, natural_score)

    # 4. Anti-cringe guardrail score (15 pts)
    guardrail_score = max(0, 15 - cringe_total * 8)
    if cringe_total > 0:
        warnings.append(f"命中 {cringe_total} 处防翻车红线（油腻口水词或伪深度格言）。")
        suggestions.append("删去“说白了/懂的都懂/真正的高手……”类油腻表达，回到具体判断。")

    if source_total > 0:
        fams = sorted({h["family"] for h in source_hits})
        warnings.append(f"检出 {source_total} 处源模型残留痕迹（来源特征：{', '.join(fams)}）。")
        suggestions.append("对照 references/source_detox.md 清理套话、客套词和机械过渡。")

    total_score = detox_score + rhythm_score + natural_score + guardrail_score

    return AuditReport(
        mode=mode,
        modeLabel=profile["label"],
        totalChars=total_chars,
        chineseChars=chinese_count,
        sentenceCount=sent_count,
        meanSentenceLen=round(mean_len, 2),
        sentenceLengthStd=round(std_len, 2),
        sentenceLengthCV=round(cv, 3),
        shortSentenceCount=short_count,
        shortSentenceRatio=round(short_ratio, 4),
        longSentenceCount=long_count,
        longSentenceRatio=round(long_ratio, 4),
        maxSentenceLen=max_len,
        choppyRunMax=choppy_max,
        functionWordDensity=round(func_density, 4),
        emDashCount=em_dash_count,
        contrastCount=contrast_count,
        boldBulletStackCount=bold_bullet_count,
        sourceFlavorHits=source_hits,
        sourceFlavorTotal=source_total,
        cringeHits=cringe_hits,
        cringeTotal=cringe_total,
        styleFitScore=total_score,
        scoreBreakdown={
            "detox": detox_score,
            "rhythm": rhythm_score,
            "naturalness": natural_score,
            "guardrails": guardrail_score,
        },
        warnings=warnings,
        suggestions=suggestions,
    )


def extract_fact_tokens(text: str) -> dict[str, list[str]]:
    """Extract invariant tokens that style rewriting must never silently drop."""
    fenced_blocks = FENCED_CODE_RE.findall(text)
    without_fenced = FENCED_CODE_RE.sub(" ", text)
    inline_codes = INLINE_CODE_RE.findall(without_fenced)
    urls = URL_RE.findall(without_fenced)
    # Remove URLs and inline code before extracting standalone prose numbers
    prose_only = URL_RE.sub(" ", INLINE_CODE_RE.sub(" ", without_fenced))
    # Ignore leading Markdown ordered-list markers like "1. " at line start
    prose_only = re.sub(r"(?m)^\s*\d+\.\s+", "", prose_only)
    numbers = NUMBER_RE.findall(prose_only)
    return {
        "fencedBlocks": fenced_blocks,
        "inlineCodes": inline_codes,
        "urls": urls,
        "numbers": numbers,
    }


def _missing_multiset(before_items: list[str], after_items: list[str]) -> list[str]:
    counts: dict[str, int] = {}
    for item in after_items:
        counts[item] = counts.get(item, 0) + 1
    missing: list[str] = []
    for item in before_items:
        if counts.get(item, 0) > 0:
            counts[item] -= 1
        else:
            missing.append(item)
    return missing


def compare_texts(original: str, revised: str, mode: str = "v3-tech") -> dict[str, Any]:
    before = audit_text(original, mode=mode)
    after = audit_text(revised, mode=mode)

    tok_before = extract_fact_tokens(original)
    tok_after = extract_fact_tokens(revised)

    missing_numbers = _missing_multiset(tok_before["numbers"], tok_after["numbers"])
    missing_codes = _missing_multiset(tok_before["inlineCodes"], tok_after["inlineCodes"])
    missing_urls = _missing_multiset(tok_before["urls"], tok_after["urls"])
    fenced_mismatch = len(tok_before["fencedBlocks"]) != len(tok_after["fencedBlocks"])

    fact_ok = not (missing_numbers or missing_codes or missing_urls or fenced_mismatch)
    length_ratio = round(after.totalChars / before.totalChars, 3) if before.totalChars else 1.0

    compare_warnings = list(after.warnings)
    if missing_numbers:
        compare_warnings.append(f"事实保护告警：改写后丢失数字 {missing_numbers[:8]}。")
    if missing_codes:
        compare_warnings.append(f"事实保护告警：改写后丢失行内代码 {missing_codes[:8]}。")
    if missing_urls:
        compare_warnings.append(f"事实保护告警：改写后丢失链接 {missing_urls[:5]}。")
    if fenced_mismatch:
        compare_warnings.append(
            f"事实保护告警：代码块数量变化（{len(tok_before['fencedBlocks'])} -> {len(tok_after['fencedBlocks'])}）。"
        )
    min_len_ratio = 0.35 if mode == "direct" else 0.55
    if before.totalChars >= 100 and (length_ratio < min_len_ratio or length_ratio > 1.45):
        compare_warnings.append(f"篇幅波动较大（长度比 {length_ratio:.2f}），请确认未过度删减或注水。")

    return {
        "mode": mode,
        "modeLabel": MODE_PROFILES[mode]["label"],
        "before": asdict(before),
        "after": asdict(after),
        "deltas": {
            "styleFitDelta": after.styleFitScore - before.styleFitScore,
            "sourceFlavorDelta": after.sourceFlavorTotal - before.sourceFlavorTotal,
            "cringeDelta": after.cringeTotal - before.cringeTotal,
            "cvDelta": round(after.sentenceLengthCV - before.sentenceLengthCV, 3),
            "shortRatioDelta": round(after.shortSentenceRatio - before.shortSentenceRatio, 4),
            "funcDensityDelta": round(after.functionWordDensity - before.functionWordDensity, 4),
            "lengthRatio": length_ratio,
        },
        "factGuard": {
            "ok": fact_ok,
            "missingNumbers": missing_numbers,
            "missingCodeSpans": missing_codes,
            "missingUrls": missing_urls,
            "fencedBlockCountBefore": len(tok_before["fencedBlocks"]),
            "fencedBlockCountAfter": len(tok_after["fencedBlocks"]),
        },
        "warnings": compare_warnings,
    }


def format_audit_markdown(rep: AuditReport) -> str:
    lines = [
        f"## DeepSeek Style Audit — `{rep.mode}` ({rep.modeLabel})",
        "",
        f"- **Style-Fit Score**: **{rep.styleFitScore} / 100** "
        f"(detox={rep.scoreBreakdown['detox']}/35, rhythm={rep.scoreBreakdown['rhythm']}/30, "
        f"naturalness={rep.scoreBreakdown['naturalness']}/20, guardrails={rep.scoreBreakdown['guardrails']}/15)",
        f"- **Prose**: {rep.totalChars} chars ({rep.chineseChars} CJK), {rep.sentenceCount} sentences",
        f"- **Rhythm**: mean={rep.meanSentenceLen} chars, CV={rep.sentenceLengthCV}, "
        f"short(<=14)={rep.shortSentenceRatio:.1%}, long={rep.longSentenceRatio:.1%}, max={rep.maxSentenceLen}",
        f"- **Naturalness**: function-word density={rep.functionWordDensity:.1%}, "
        f"`——`={rep.emDashCount}, `不是…而是…`={rep.contrastCount}",
        f"- **Source-Flavor Residue**: {rep.sourceFlavorTotal} hit(s) | **Anti-Cringe Hits**: {rep.cringeTotal}",
    ]
    if rep.sourceFlavorHits:
        lines.append("\n### Source-Flavor Hits")
        for hit in rep.sourceFlavorHits:
            lines.append(f"- `[{hit['family']}]` {hit['signal']} ×{hit['count']}: {', '.join(hit['samples'])}")
    if rep.cringeHits:
        lines.append("\n### Anti-Cringe Hits")
        for hit in rep.cringeHits:
            lines.append(f"- {hit['signal']} ×{hit['count']}: {', '.join(hit['samples'])}")
    if rep.warnings:
        lines.append("\n### Warnings")
        for w in rep.warnings:
            lines.append(f"- {w}")
    if rep.suggestions:
        lines.append("\n### Suggestions")
        for s in rep.suggestions:
            lines.append(f"- {s}")
    return "\n".join(lines)


def format_compare_markdown(res: dict[str, Any]) -> str:
    b = res["before"]
    a = res["after"]
    d = res["deltas"]
    fg = res["factGuard"]
    lines = [
        f"## DeepSeek Style Compare — `{res['mode']}` ({res['modeLabel']})",
        "",
        "| Metric | Before | After | Delta |",
        "| :--- | :---: | :---: | :---: |",
        f"| **Style-Fit Score** | {b['styleFitScore']} | **{a['styleFitScore']}** | {d['styleFitDelta']:+d} |",
        f"| **Source-Flavor Hits** | {b['sourceFlavorTotal']} | **{a['sourceFlavorTotal']}** | {d['sourceFlavorDelta']:+d} |",
        f"| **Anti-Cringe Hits** | {b['cringeTotal']} | **{a['cringeTotal']}** | {d['cringeDelta']:+d} |",
        f"| **Burstiness (CV)** | {b['sentenceLengthCV']} | **{a['sentenceLengthCV']}** | {d['cvDelta']:+.3f} |",
        f"| **Short Sentences (<=14)** | {b['shortSentenceRatio']:.1%} | **{a['shortSentenceRatio']:.1%}** | {d['shortRatioDelta']:+.1%} |",
        f"| **Function-Word Density** | {b['functionWordDensity']:.1%} | **{a['functionWordDensity']:.1%}** | {d['funcDensityDelta']:+.1%} |",
        f"| **Prose Length (chars)** | {b['totalChars']} | **{a['totalChars']}** | ×{d['lengthRatio']:.2f} |",
        "",
        f"- **Fact Guard**: {'PASS' if fg['ok'] else 'FAIL'} "
        f"(missingNumbers={len(fg['missingNumbers'])}, missingCodeSpans={len(fg['missingCodeSpans'])}, missingUrls={len(fg['missingUrls'])})",
    ]
    if res["warnings"]:
        lines.append("\n### Warnings")
        for w in res["warnings"]:
            lines.append(f"- {w}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="style_audit.py",
        description="Deterministic DeepSeek-style fingerprint auditor and before/after verifier (stdlib only).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Audit a single text/Markdown file (or '-' for stdin).")
    p_audit.add_argument("input", help="Path to text/Markdown file, or '-' to read from stdin.")
    p_audit.add_argument("--mode", choices=list(MODE_PROFILES.keys()), default="v3-tech")
    p_audit.add_argument("--format", choices=["json", "markdown"], default="json")

    p_cmp = sub.add_parser("compare", help="Compare original and rewritten files with Fact Guard.")
    p_cmp.add_argument("original", help="Path to original file.")
    p_cmp.add_argument("revised", help="Path to rewritten file.")
    p_cmp.add_argument("--mode", choices=list(MODE_PROFILES.keys()), default="v3-tech")
    p_cmp.add_argument("--format", choices=["json", "markdown"], default="json")

    p_diff = sub.add_parser("diff", help="Generate unified diff between original and revised files.")
    p_diff.add_argument("original", help="Path to original file.")
    p_diff.add_argument("revised", help="Path to rewritten file.")
    p_diff.add_argument("--out", help="Optional output .diff file path.")

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")

    args = build_parser().parse_args(argv)

    if args.command == "audit":
        text = read_input_text(args.input)
        rep = audit_text(text, mode=args.mode)
        if args.format == "markdown":
            print(format_audit_markdown(rep))
        else:
            print(json.dumps(asdict(rep), ensure_ascii=False, indent=2))
        return 0

    if args.command == "compare":
        orig = read_input_text(args.original)
        rev = read_input_text(args.revised)
        res = compare_texts(orig, rev, mode=args.mode)
        if args.format == "markdown":
            print(format_compare_markdown(res))
        else:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["factGuard"]["ok"] else 2

    if args.command == "diff":
        orig_lines = read_input_text(args.original).splitlines(keepends=True)
        rev_lines = read_input_text(args.revised).splitlines(keepends=True)
        diff_txt = "".join(
            difflib.unified_diff(orig_lines, rev_lines, fromfile=args.original, tofile=args.revised)
        )
        if args.out:
            Path(args.out).write_text(diff_txt, encoding="utf-8")
            print(f"Wrote diff to {args.out}")
        else:
            print(diff_txt)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
