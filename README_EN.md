# DeepSeek Style Skill

**Give GPT, Claude, or Gemini an authentic, sharp DeepSeek Chinese voice — no extra API calls required.**

A cross-platform Agent Skill (`SKILL.md`) for Antigravity, Claude Code, Codex, Cursor, and OpenCode featuring:
- **3 calibrated Chinese modes**: `v3-tech` (grounded engineering manual), `r1-essay` (incisive analytical prose), and `direct` (zero-fluff answers)
- **Source-model detox guides** targeting GPT bureaucracy, Claude politeness/translationese, and Gemini uniform list templates
- **Zero-dependency Python auditor** (`style_audit.py`, Python 3.10+ stdlib only) measuring source-flavor residue, burstiness (CV), short/long sentence balance, Chinese function-word density, anti-cringe guardrails, and **Fact Guard** (zero dropped numbers, code spans, or URLs)

> **Positioning**: This is a **Chinese style-transfer skill**, not an AI-detector evasion tool.

See [README.md](README.md) for full Chinese examples and usage.

## Install

```bash
npx skills add NO00/deepseek-style-skill
```

Or clone directly:

```bash
git clone https://github.com/NO00/deepseek-style-skill.git
```

## Quick Verification

```bash
python deepseek-style/scripts/style_audit.py compare \
  examples/source_gpt_claude.md examples/out_v3_tech.md \
  --mode v3-tech --format markdown

python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
