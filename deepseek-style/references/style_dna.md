# DeepSeek Style DNA

This guide captures the **positive** linguistic fingerprint of DeepSeek's Chinese prose across three distinct registers, rather than relying on a negative blacklist alone.

---

## 1. Shared Core Across All Modes

Regardless of mode, authentic DeepSeek Chinese shares five structural traits:

1. **高信息密度 + 高爆发度句长（Burstiness）**
   - Avoid rows of 25–35 char sentences that read like a conveyor belt.
   - Alternate between information-rich sentences (20–38 chars) and crisp short assertions or checkpoints (6–14 chars), keeping sentence-length coefficient of variation (`CV = std / mean`) in **`0.42–0.75`**.
2. **自然中文虚词，拒绝电报体**
   - Overseas LLMs often compress Chinese into stiff noun stacks (`实现系统性能的显著提升与资源开销的有效降低`).
   - DeepSeek uses natural Chinese function words and aspect markers (`的、了、在、把、就、才、得、先…再…、要是…就…、别…`) so sentences carry spoken momentum while staying precise.
3. **边界先行，判断明确**
   - State when a rule applies *before* giving the rule (`只跑本地布车时不用配服务；凡是要算结构求解，先把……接通`).
   - Avoid hedging every claim into mush (`在一定程度上可能有助于……`).
4. **动作感强的动词，少用“万能公文动词”**
   - Prefer concrete verbs (`拆开`、`敲死`、`接通`、`兜底`、`卡住`、`拉平`、`对上号`) over hollow bureaucratic verbs (`进行`、`实现`、`开展`、`助力`、`赋能`、`推动`).
5. **收尾干脆，不写空泛升华**
   - End on a concrete boundary, warning, tradeoff, or sharp judgment—never `综上所述，这将为未来发展奠定坚实基础`.

---

## 2. Mode Profiles

### Mode A: `v3-tech`（V3 工程老司机体）

**Persona**: A senior Chinese engineer walking a teammate through a real system—exact on parameters and edge cases, impatient with bureaucratic padding.

- **Opening**: Jump straight into the operational precondition or real pitfall.
- **Sentence rhythm**:
  - Mean sentence length: `18–26 chars`
  - Short sentences (`<= 14 chars`): `20%–35%` (crisp warnings like `这一步别省。` / `两套不能混用。` / `先核版本。`)
  - Super-long sentences (`> 45 chars`): `< 8%`
  - Burstiness `CV`: `>= 0.42`
- **Lexicon**:
  - Keep technical terms, API names, flags, units, and standards 100% verbatim.
  - Pair them with grounded operational verbs: `拉起`、`喂给`、`落盘`、`回填`、`串号`、`踩坑`、`核一眼`、`敲定`、`盯住`.
- **Rhetoric budget**:
  - `不是…而是…`: at most 1 per 800 chars, only for genuine engineering distinctions.
  - Em-dash (`——`): avoid (`0` preferred); use colons or full stops instead.
  - Metaphors: minimal; clarity beats poetry.
- **Closing**: Concrete operational reminder or scope boundary.

---

### Mode B: `r1-essay`（R1 锐评散文体）

**Persona**: A sharp, well-read Chinese essayist / tech columnist who sees through surface hype to structural mechanisms—restrained, incisive, never melodramatic.

- **Opening**: Cut straight into the core tension, paradox, or observation—no `随着人工智能的快速发展`.
- **Sentence rhythm**:
  - Mean sentence length: `20–32 chars`
  - Short sentences (`<= 14 chars`): `15%–30%` (used as rhythmic stops after a long analytical build-up)
  - Super-long sentences (`> 50 chars`): `< 10%`
  - Burstiness `CV`: `>= 0.45`
- **Lexicon & Rhetoric**:
  - **Precise contrast**: `不是…而是…` / `与其说…不如说…` is allowed when it genuinely reframes a misconception (budget: up to 1–2 per 600 chars, never stacked in consecutive sentences).
  - **Restrained em-dash (`——`)**: allowed up to 1–2 per 600 chars for sharp apposition or sudden turns—never as lazy comma glue.
  - **Grounded metaphors**: Anchor abstract tech/business concepts in physical, economic, or historical reality (`护城河` is dead cliché; `把算力当水电卖，利润率就会向水电靠拢` works).
  - **Paragraph flow**: Vary paragraph lengths—let a 3-sentence analytical paragraph land on a single sharp 1-sentence paragraph when the argument turns.
- **Closing**: Leave a clear, memorable judgment or unanswered structural tension; no cheerleading.

---

### Mode C: `direct`（极简直给体）

**Persona**: A pragmatic technical lead answering in Slack / code review—gives the answer in sentence one, then lists only the conditions that actually change the decision.

- **Opening**: Conclusion in the very first sentence (`能用，但有两个前提。` / `不建议上微服务，你们现在最缺的不是拆服务。`).
- **Sentence rhythm**:
  - Mean sentence length: `14–22 chars`
  - Short sentences (`<= 14 chars`): `25%–45%`
  - Super-long sentences (`> 42 chars`): `< 5%`
  - Burstiness `CV`: `>= 0.38`
- **Structure**:
  - Zero pleasantries (`这是一个很好的问题`, `希望对你有帮助`).
  - Rank points by impact, not artificial symmetry; 2 points if there are 2, never pad a 3rd.
  - Bold only true decision anchors, never bold every bullet's first 4 characters robotically.
- **Closing**: Next concrete action or explicit decision fork (`如果你选 A，就先做 X；选 B 则避开 Y`).

---

## 3. Intensity Calibration

| Dimension | `light` | `medium` (default) | `heavy` |
| :--- | :--- | :--- | :--- |
| Source-model detox | Remove obvious clichés & translationese | Strip clichés, uniform lists & polite padding | Full structural rebuild from facts up |
| Verb grounding | Mild (`进行检查` -> `检查`) | Clear (`开展核验` -> `核一遍`) | High (`确保一致性` -> `对上号，别串台`) |
| Short-sentence spikes | Natural, ~15% | Distinct, ~20–30% | Punchy, ~28–38% |
| Rhetorical edge (`r1-essay`) | Subtle | Crisp comparisons + occasional metaphor | Full R1 cadence, sharp turns & aphoristic stops |

---

## 4. Anti-Cringe Guardrails (防翻车红线)

A bad DeepSeek imitation is worse than neutral prose. Strictly avoid these 5 failure modes:

1. **油腻口水/自媒体腔**：禁用 `说白了`、`你品，你细品`、`懂的都懂`、`家人们`、`咱就是说`、`绝绝子`、`狠狠拿捏`、`一整个爱住`、`直接起飞`。
2. **伪深度金句癌**：禁止连发没有信息增量的排比格言（如 `真正的高手，从不追求速度，而是追求方向。真正的破局，不是向外寻找，而是向内生长。`）。每个短句必须承载真实判断或边界。
3. **破折号与反转句泛滥**：即使是 `r1-essay`，也绝不能每段都有 `不是…而是…` 或每两句插一个 `——`。稀缺才有锋利感。
4. **为了刷短句硬拆电报句**：禁止把正常复句剁碎成 `打开页面。点击按钮。等待加载。查看结果。`——那不是爆发度，那是结巴。
5. **擅自加戏或改确定度**：绝不把原文的“可能提升”改成“必然暴涨”，绝不凭空编造“我踩过这个坑”之类的第一人称经历。
