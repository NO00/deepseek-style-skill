# Before & After Calibration Examples

Use these side-by-side pairs to calibrate tone, rhythm, and fact preservation across all three modes.

---

## Example 1 — `v3-tech` (工程文档 / 操作手册)

### Before (Gemini/GPT typical technical manual)
> 在发起结构分析之前，用户应当首先确认项目已经正确配置了可用的 MIDAS 分析服务以及文件交换环境。值得注意的是，原模型中通常同时包含结构自重与附加恒载，这两种不同的计重口径会对最终的配车规模产生显著影响。因此，建议用户在提交任务前仔细核对本次计算所包含的重量范围，并避免将两种不同口径的计算结论混用，从而确保工程方案的安全性与可靠性。

### After (`v3-tech`, `medium`)
> 跑结构分析前，先把 MIDAS 服务和文件交换环境接通。原模型里往往同时挂着结构自重和附加恒载，两种口径算出来的配车规模差一大截。提任务前把计重范围敲定清楚。两套结论各算各的，绝不能串着用。

**Why it works**:
- Deleted `首先`、`值得注意的是`、`因此`、`建议用户`、`从而确保……的安全性与可靠性`.
- Preserved every fact (`MIDAS 分析服务`, `文件交换环境`, `结构自重`, `附加恒载`, `配车规模`).
- Clear burstiness: 22 chars -> 36 chars -> 14 chars -> 17 chars.

---

## Example 2 — `r1-essay` (科技评论 / 深度分析)

### Before (GPT/Claude typical commentary)
> 随着人工智能技术的快速发展，越来越多的人开始关注不同大模型之间的写作风格差异。不可否认，GPT 和 Claude 在逻辑推理和代码生成方面表现出色，但在中文表达上有时会显得较为生硬，带有明显的翻译腔。相比之下，DeepSeek 在中文语境下展现出了更强的表达张力和自然度。这不仅为用户提供了更好的阅读体验，更为跨模型工具的生态发展带来了新的思路与启示。

### After (`r1-essay`, `medium`)
> 海外大模型写中文，最出戏的从来不是语法错误，而是那种端着架子的“外企翻译腔”。GPT 爱打官腔，Claude 习惯先鞠躬再免责——逻辑都对，读起来却隔着一层毛玻璃。DeepSeek 之所以让人眼前一亮，在于它敢落笔、有呼吸感，句子该长的时候铺得开，该断的时候利落收刀。大家想借它的，未必是更高的智力上限，只是想给顶尖模型换上一张地道点的中文嘴。

**Why it works**:
- Killed `随着……的快速发展`、`不可否认`、`这不仅……更为……带来了新的思路与启示`.
- Uses one justified `不是…而是…` and one restrained `——`—sharp without overdoing either.
- Concrete physical image (`隔着一层毛玻璃`, `利落收刀`) instead of abstract praise (`更强的表达张力`).

---

## Example 3 — `direct` (技术问答 / 架构选型)

### Before (Claude typical polite answer)
> 这是一个非常好的架构问题！在选择单体架构还是微服务架构时，并没有绝对的标准答案，这主要取决于您团队的规模、业务复杂度以及运维能力。一方面，微服务可以带来更好的独立部署能力和技术栈灵活性；另一方面，它也会显著增加分布式事务、链路追踪和运维监控的复杂度。总的来说，如果您的团队目前规模较小，建议可以先从模块化单体开始，待业务发展到一定阶段后再逐步拆分。希望对您有所帮助！

### After (`direct`, `medium`)
> 团队不到 15 人，直接上模块化单体，别碰微服务。
>
> 微服务能换来独立发布和技术栈隔离，但代价来得比收益快：分布式事务、链路追踪、跨服务联调和 CI/CD 维护，每一项都在吃研发人力。先把模块边界和数据库表归属在单仓库里划清。等真出现单模块流量瓶颈或团队拆成多个独立小组，再把那一块拎出来。

**Why it works**:
- Conclusion in sentence 1 (`18 chars`); zero pleasantries or closing fluff.
- Keeps the core tradeoff intact without `一方面…另一方面…` or `总的来说`.
- Ends on an explicit trigger condition rather than vague `待业务发展到一定阶段`.

---

## Anti-Example: What NOT to Write (防翻车反例)

### Bad fake-DeepSeek (Too greasy / aphorism-spam / choppy)
> 说白了，选架构这事儿，你品，你细品。别整那些虚头巴脑的。微服务？听着高大上。其实坑死人。真正的高手，从不被概念绑架，而是回归本质。真正的架构，不是拆出来的，而是长出来的。懂的都懂！

**What went wrong**:
- Greasy filler (`说白了`, `你品，你细品`, `懂的都懂`).
- Choppy telegraphic fragments (`微服务？听着高大上。其实坑死人。`).
- Empty rhyming aphorism spam (`真正的高手……真正的架构……`) with zero concrete engineering criteria.
