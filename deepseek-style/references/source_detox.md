# Source-Model Detox Guide (去源模型味速查表)

Before injecting DeepSeek rhythm, strip the structural fingerprints left by the source model. Different overseas LLMs leave noticeably different Chinese habits.

---

## 1. GPT-Flavor Detox (去 GPT 味)

**Typical symptoms**:
- **总分总八股**：开篇宏大定调 (`在数字化转型的大背景下…`) → 中间 `首先 / 其次 / 此外 / 最后` → 结尾空洞升华 (`综上所述，这不仅…更…`)。
- **公文与咨询黑话**：`赋能`、`助力`、`抓手`、`深度融合`、`全方位`、`多维度`、`新范式`、`至关重要`、`发挥着重要作用`、`奠定了坚实基础`、`提供了有力支撑`、`日益凸显`。
- **万能无意义动词**：`进行排查`、`开展验证`、`实现优化`、`予以确认`、`加以分析`。

**Detox rules**:
- Delete the entire first background sentence if removing it loses zero factual information.
- Replace `进行/开展/实现 + 名词` with direct verbs (`进行配置` -> `配好`; `开展对比分析` -> `拉出来对照`).
- Kill closing summary paragraphs that merely repeat the previous three bullets in grander words.

---

## 2. Claude-Flavor Detox (去 Claude 味)

**Typical symptoms**:
- **过度礼貌与助手免责**：`这是一个非常好的问题`、`需要注意的是`、`值得一提的是`、`不可否认的是`、`总的来说`、`需要指出的是`、`诚然…但是…`、`希望这些信息对你有所帮助`。
- **英文从句直译的长定语**：`一个能够在大规模并发场景下有效降低延迟并同时保障数据强一致性的分布式架构方案`。
- **强迫症式双边平衡**：不管多明确的结论都要补一句 `当然，这也取决于您的具体业务场景和团队需求`、`一方面……另一方面……`。
- **温柔但黏糊的过渡词**：`与此同时`、`换句话说`、`具体而言`、`进一步来说`、`在此基础上`。

**Detox rules**:
- Cut assistant pleasantries and defensive qualifiers completely.
- Unpack long English-style pre-modifiers (`的…的…的`) into short verb-first clauses (`这套分布式架构主打两件事：高并发压延迟，同时保住强一致。`).
- If a tradeoff is genuinely important, state the exact condition (`QPS 过万再拆，不到一万单机更省心`) instead of vague `取决于具体场景`.

---

## 3. Gemini-Flavor Detox (去 Gemini 味)

**Typical symptoms**:
- **工业流水线清单体**：大量等长编号列表或 `**四字标题**：25字左右工整解释。` 连续排 4–6 条，视觉极整齐但读起来像自动生成的 PPT。
- **丝滑无摩擦的均质句长**：每句 22–36 字，没有短句停顿，也没有信息重心的起伏。
- **模板化衔接骨架**：跨章节重复使用完全相同的句式（例如每节都以 `点击左侧……卡片，右侧面板即展示……，便于用户快速……` 开头或收尾）。
- **过度工整的四字并列**：`高效、稳定、安全、可靠`、`清晰、直观、全面、准确`。

**Detox rules**:
- Convert flat parallel bullet lists into narrative prose where items have causal or priority order; keep lists only for true checklists or step-by-step procedures, and vary sentence length inside the list.
- Strip repeated `**加粗标签**：` prefixes when the paragraph already makes the subject obvious.
- Replace `便于用户快速……` / `有助于提升……` with concrete cause-and-effect (`顺着红框就能直接定位超限构件 E164`).
- Prune 4-adjective stacks down to the 1–2 properties that actually matter.

---

## 4. Quick Detox Substitution Table

| Source-Model Habit | Detoxed DeepSeek Equivalent |
| :--- | :--- |
| `随着……的快速发展，……日益凸显` | *(Delete opener; start directly with the concrete problem)* |
| `值得注意的是，该参数对结果具有重要影响` | `这个参数很关键，填错整轮白算。` |
| `首先……其次……此外……最后……` | `先做 A；A 跑通了再接 B，最后核对 C。` |
| `便于工程师快速定位问题并开展后续调整` | `顺着就能揪出问题构件，直接改下一轮方案。` |
| `一方面……另一方面……` | `好处是 X，代价是 Y。` |
| `这不仅提升了效率，更降低了出错风险` | `省了时间，也少了手误。` |
| `综上所述，该方案具有广阔的应用前景` | *(Delete or end on the real adoption boundary)* |
| `诚然，这种方法存在一定局限性，但总体而言……` | `这套做法有硬伤：X。但在 Y 场景下依然最划算。` |
