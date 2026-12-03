---
name: deepseek-style
description: Reshape Chinese output from GPT, Claude, or Gemini into authentic DeepSeek prose across three modes (`v3-tech` grounded engineering manual/guide, `r1-essay` sharp analytical prose, and `direct` zero-fluff answers) with controllable intensity (`light` / `medium` / `heavy`) and a zero-dependency Python style-fingerprint auditor (`style_audit.py`). Use when the user asks to write or rewrite Chinese text, Markdown, or TXT documents in DeepSeek style (DeepSeek 味 / DeepSeek 文风), remove foreign-LLM translationese from GPT/Claude/Gemini drafts, or audit and compare stylistic fingerprints before and after rewriting.
license: MIT
compatibility: Python 3.10+ standard library only. No third-party packages or network access required.
---

# DeepSeek Style

Give GPT, Claude, or Gemini a natural, sharp Chinese voice modeled after DeepSeek's strongest writing registers—without extra API calls, while strictly preserving facts, code, numbers, and document structure.

> **Positioning**: This is a **Chinese style-transfer skill**, not an AI-detector bypass tool. High-intensity rewrites deliberately shift prose from GPT/Claude/Gemini patterns into recognizable DeepSeek cadence.

## Modes & Intensity

Choose one **mode** (infer from document type if the user did not specify) and one **intensity** (default: `medium`):

| Mode | Chinese Register | Best For | Signature Feel |
| :--- | :--- | :--- | :--- |
| `v3-tech` | **V3 工程老司机体** | 技术文档、用户手册、教程、排错指南、Code Review | 术语精准 + 动词接地气 + 边界前置 + 短断言避坑收尾 |
| `r1-essay` | **R1 锐评散文体** | 科技评论、深度长文、产品分析、公众号文章 | 破题凌厉 + 精准对比 + 克制隐喻 + 长短句呼吸感 |
| `direct` | **极简直给体** | 日常技术问答、架构选型、方案汇报、评审意见 | 零寒暄 + 结论顶格 + 按权重切分 + 不讲车轱辘话 |

**Intensity levels**:
- `light`: Remove foreign-LLM translationese, filler transitions, and robotic symmetry; keep formal register intact.
- `medium` *(default)*: Clear DeepSeek rhythm and grounded Chinese diction; natural and durable for real publications or docs.
- `heavy`: Maximum stylistic transfer—strong short/long sentence contrast, vivid verbs, and unmistakable DeepSeek cadence.

### Auto-Routing Rules (When the User Does Not Specify a Mode)

Evaluate in this exact priority order so different models choose consistently:
1. **Direct Q&A / decision request** (short question, tradeoff comparison, architecture pick, review verdict, or reply under ~300 chars) → `direct`.
2. **Operational / technical artifact** (contains CLI commands, parameters, UI steps, code snippets, config/architecture specs, or troubleshooting steps) → `v3-tech`.
3. **Opinion / analysis / long-form commentary** (essay, blog post, industry critique, product review, WeChat article without step-by-step instructions) → `r1-essay`.
4. **Tie-breaker**: If a piece mixes technical facts with commentary, choose `v3-tech` when operational accuracy/steps dominate, or `r1-essay` when viewpoint/argument dominates. Never leave `--mode` unspecified when calling `style_audit.py`.

**Mode transparency**: Briefly note the selected mode and intensity once (e.g., `模式：v3-tech · medium`) in the delivery summary—or as a single muted line outside the rewritten body—so the user can easily switch (`换 r1-essay 重来`) without polluting copy-pasteable output.

## Core Rules (Non-Negotiable)

1. **Fact & certainty preservation**: Never invent facts, data, experiences, benchmarks, or citations. Keep every number, unit, date, version, identifier, filename, URL, code block, inline code span, and certainty qualifier (`可能`, `仅`, `超过`, `尚未`) intact.
2. **Structure protection**: When editing Markdown/TXT files, keep headings, fenced code blocks, tables, frontmatter, and link targets untouched unless the user explicitly asks to restructure them.
3. **Detox first, then inject**: Do not just sprinkle buzzwords on top of a GPT/Claude/Gemini skeleton. Strip the source model's structural habits first (see `references/source_detox.md`), then rebuild with DeepSeek's positive rhythm (see `references/style_dna.md`).
4. **Anti-cringe guardrail**: Never force greasy internet slang (`说白了`, `你品，你细品`, `懂的都懂`, `家人们`), empty rhyming aphorisms, or choppy 5-char telegraphic fragments.
5. **Safe file output**: Never overwrite a source file in place unless explicitly instructed. Write rewritten files to `<stem>.deepseek.<ext>` (or user-specified `--out`) alongside an optional unified `.diff`.

## Workflow

### A. Writing New Text Directly in DeepSeek Style
1. Pick `mode` (`v3-tech` / `r1-essay` / `direct`) and `intensity` (`light` / `medium` / `heavy`).
2. Load `references/style_dna.md` (and `references/examples_before_after.md` if you want tight calibration).
3. Draft directly in the target mode—skip warm-up openers (`好的，我们来探讨一下…`) and wrap-up clichés (`综上所述…`).
4. For outputs longer than ~300 Chinese characters, optionally run `scripts/style_audit.py audit --mode <mode>` to verify rhythm and guardrails before returning.

### B. Rewriting Existing Text or Markdown/TXT Files
1. Read the source text or file. Identify which source-model habits are present (GPT bureaucracy, Claude politeness/translationese, Gemini uniform bullet lists).
2. Read `references/style_dna.md` and `references/source_detox.md`.
3. For files or long passages (>= 200 Chinese chars), run baseline audit:
   ```bash
   python scripts/style_audit.py audit <input.md> --mode <mode>
   ```
4. Rewrite passage by passage:
   - Break uniform sentence length; mix practical 18–34 char sentences with crisp `<= 14 char` assertions/reminders.
   - Replace stiff noun-heavy translationese and empty connectors (`此外`, `与此同时`, `值得注意的是`) with grounded verbs and everyday Chinese function words (`的`, `了`, `把`, `就`, `得`, `要是`, `先…再…`).
   - Match the mode's rhetorical budget (e.g. `r1-essay` allows restrained `不是…而是…` and `——`; `v3-tech` keeps them minimal and focuses on operational boundaries).
5. Run before/after verification:
   ```bash
   python scripts/style_audit.py compare <original.md> <revised.md> --mode <mode>
   ```
   Check three outputs:
   - `factGuard.ok` must be `true` (zero lost numbers, inline code tokens, or URLs).
   - `after.sourceFlavorHits` should drop sharply (`0` ideal).
   - `after.cringeHits` must be `0`, and rhythm metrics (`sentenceLengthCV`, `shortSentenceRatio`, `longSentenceRatio`) should sit inside the target band for `<mode>`.
6. If any warning or `factGuard` issue appears, fix it and re-run `compare` once before delivering.
7. When returning pasted text, deliver the clean rewritten text directly, preceded or followed by a single concise mode tag (`模式：<mode> · <intensity>`) outside the text body (add a brief audit summary only if the user asks or for file rewrites).

## References

- Read [references/style_dna.md](./references/style_dna.md) for the positive linguistic fingerprint of `v3-tech`, `r1-essay`, and `direct`, plus anti-cringe guardrails.
- Read [references/source_detox.md](./references/source_detox.md) when rewriting GPT, Claude, or Gemini drafts to strip each model's signature habits.
- Read [references/examples_before_after.md](./references/examples_before_after.md) for calibrated before/after rewrites and anti-examples.
