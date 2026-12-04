<div align="center">

<img src="docs/logo.png" alt="DeepSeek Style Skill" width="96" height="96" />

# DeepSeek Style Skill

**Give GPT, Claude, or Gemini an authentic, sharp DeepSeek Chinese voice — no extra DeepSeek API key required.**

Cross-platform Agent Skill for Antigravity · Claude Code · Codex · Cursor · OpenCode<br/>
3 Auto-Routed Chinese Modes · Source-Model Detox · Zero-Dependency Python Style Auditor

[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B%20stdlib%20only-3776AB?style=flat-square)](deepseek-style/scripts/style_audit.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-4D6BFE?style=flat-square)](deepseek-style/SKILL.md)
[![Agensi Marketplace](https://img.shields.io/badge/Agensi-One--Click%20Install-111827?style=flat-square)](https://www.agensi.io/r/WICKMENG?to=/skills/deepseek-style&utm_source=github)

**English** · [简体中文](README_ZH.md)

</div>

---

## Why This Skill?

Frontier overseas models (GPT, Claude, Gemini) are strong at reasoning and coding, yet their Chinese prose often carries unmistakable "source-model flavor":
- **GPT flavor**: grand trend openers (`随着……的快速发展`), rigid `首先/其次/最后`, bureaucratic buzzwords (`赋能`/`抓手`), and hollow wrap-ups (`综上所述，奠定了坚实基础`).
- **Claude flavor**: polite assistant disclaimers (`这是一个非常好的问题`, `值得注意的是`), obsessive `一方面…另一方面…` hedging, and English-clause translationese.
- **Gemini flavor**: conveyor-belt uniform bullet lists, repetitive bold-label prefixes, and overly smooth, flat sentence rhythm.

Instead of calling a separate DeepSeek API, this skill uses a **Source Detox → DeepSeek Positive Style DNA → Zero-Dependency Audit & Fact Guard** workflow to reshape Chinese text directly inside the agent you already run.

> **Positioning**: This is a **Chinese style-transfer skill**, not an AI-detector evasion tool. Higher intensity deliberately shifts drafts from GPT/Claude/Gemini habits into recognizable DeepSeek cadence.

---

## 3 Auto-Routed Modes + 3 Intensity Levels

If you don't specify a mode, the skill automatically routes based on document type and displays a single concise mode tag (`模式：<mode> · <intensity>`) outside the rewritten text:

| Mode | Chinese Register | Best For | Signature Feel |
| :--- | :--- | :--- | :--- |
| `v3-tech` | **V3 工程老司机体** | Technical manuals, tutorials, troubleshooting guides, code reviews | Exact terminology + grounded verbs + upfront boundaries + crisp pitfall warnings |
| `r1-essay` | **R1 锐评散文体** | Tech commentary, deep essays, product analyses, WeChat/blog articles | Incisive openings + sharp contrasts + restrained metaphors + varied sentence breathing |
| `direct` | **极简直给体** | Q&A, architecture choices, review verdicts, concise proposals | Zero pleasantries + conclusion first + impact-ordered bullets |

Intensity levels: `light` (subtle detox) · `medium` *(default, balanced and durable)* · `heavy` (full DeepSeek edge).

---

## Before & After Benchmark

Starting from a single GPT/Claude-flavored Chinese engineering draft ([examples/source_gpt_claude.md](examples/source_gpt_claude.md), 442 chars, **8** source-flavor clichés detected, baseline score **45 / 100**), verified by `style_audit.py compare`:

| Mode | Output Sample | Style-Fit Score | Source Clichés | Anti-Cringe | Burstiness (CV) | Fact Guard |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`v3-tech`** | [examples/out_v3_tech.md](examples/out_v3_tech.md) | 45 → **92** (+47) | 8 → **0** | **0** | 0.636 | **PASS** |
| **`r1-essay`** | [examples/out_r1_essay.md](examples/out_r1_essay.md) | 53 → **84** (+31) | 8 → **0** | **0** | 0.616 | **PASS** |
| **`direct`** | [examples/out_direct.md](examples/out_direct.md) | 45 → **100** (+55) | 8 → **0** | **0** | 0.586 | **PASS** |

**Sample (`v3-tech`, `medium`)**:
> 面对 20 万行历史代码、单测覆盖率只有 35% 的老系统，别一上来就放开让 AI Coding Agent 全仓改代码。
>
> AI 写样板代码、补单元测试确实快。但老项目最缺的是显式架构约束，模型看不到隐性耦合，跨模块一动就容易埋下回归 Bug。先圈一块非核心边缘模块试水。把工具链跑稳再说。
>
> 真正兜底的是硬门禁：拿 `pytest` 自动化测试和现有 `CI/CD` 流水线卡死提交入口，每次改动必须过检。这一步别省。

**Fact Guard** verifies **zero dropped numbers** (`20`, `35`), **inline code spans** (`` `pytest` ``, `` `CI/CD` ``), fenced code blocks, or URLs.

---

## Installation

### Option 1: One-Click CLI Install (Free, Open Source)

```bash
npx skills add NO00/deepseek-style-skill
```

### Option 2: Agensi Marketplace (Instant Managed Install & Support the Author)

Want instant cross-agent loading on Agensi — or just want to buy the author a coffee to support new modes and corpus updates? Get the official listing here:

👉 **[Get DeepSeek Style on Agensi](https://www.agensi.io/r/WICKMENG?to=/skills/deepseek-style&utm_source=github)**

### Option 3: Manual Clone

```bash
git clone https://github.com/NO00/deepseek-style-skill.git
```

Copy `deepseek-style/` into your agent's skills folder:
- **Antigravity**: `~/.gemini/config/skills/deepseek-style` (global) or `<workspace>/.agents/skills/deepseek-style` (project)
- **Claude Code**: `~/.claude/skills/deepseek-style`
- **Codex**: `~/.codex/skills/deepseek-style`
- **Cursor / OpenCode**: `.skills/` or `.agents/skills/`

---

## Zero-Dependency Style Auditor CLI

No third-party Python packages needed (Python 3.10+ standard library only):

```bash
# Audit a single Markdown/TXT file (or '-' for stdin)
python deepseek-style/scripts/style_audit.py audit examples/out_v3_tech.md --mode v3-tech --format markdown

# Compare original vs. rewritten with Fact Guard
python deepseek-style/scripts/style_audit.py compare examples/source_gpt_claude.md examples/out_v3_tech.md --mode v3-tech --format markdown

# Generate unified diff
python deepseek-style/scripts/style_audit.py diff examples/source_gpt_claude.md examples/out_v3_tech.md
```

Run the unit test suite:

```bash
python -m unittest discover -s tests -v
```

---

## Example Prompts

- `Rewrite this Chinese technical manual with deepseek-style (v3-tech, medium). Keep every command, parameter, and number verbatim.`
- `Use deepseek-style in r1-essay mode to draft an 800-character Chinese commentary on why enterprise AI agents stall at permissions and evals.`
- `Answer this architecture question in Chinese using deepseek-style direct mode — conclusion first, no pleasantries.`

---

## Repository Layout

```text
deepseek-style-skill/
├── deepseek-style/
│   ├── SKILL.md                         # Core workflow, auto-routing, 3 modes, anti-cringe guardrails
│   ├── agents/openai.yaml               # Codex / Agent UI metadata
│   ├── references/
│   │   ├── style_dna.md                 # Positive DeepSeek linguistic DNA & guardrails
│   │   ├── source_detox.md              # Targeted detox guide for GPT / Claude / Gemini habits
│   │   └── examples_before_after.md     # Calibrated before/after pairs & anti-examples
│   └── scripts/
│       └── style_audit.py               # Zero-dependency Python auditor, comparator & Fact Guard
├── docs/logo.png                        # 512×512 skill icon
├── examples/                            # Sample source + verified 3-mode rewrites
└── tests/
    └── test_style_audit.py              # Zero-dependency unittest suite
```

---

## License

[MIT](LICENSE)
