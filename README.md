<div align="center">

# DeepSeek Style Skill

**给 GPT / Claude / Gemini 装上一张 DeepSeek 的中文嘴**

跨平台 Agent Skill（支持 Antigravity · Claude Code · Codex · Cursor · OpenCode）<br/>
三模式中文风格迁移 · 源模型去味对照 · 零依赖 Python 风格指纹校验

[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B%20stdlib%20only-3776AB?style=flat-square)](deepseek-style/scripts/style_audit.py)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-4D6BFE?style=flat-square)](deepseek-style/SKILL.md)

**中文** · [English](README_EN.md)

</div>

---

## 为什么做这个 Skill？

海外顶尖大模型（GPT / Claude / Gemini）的推理和代码能力很强，但写中文时往往自带鲜明的“源模型腔”：
- **GPT 味**：`随着……的快速发展`、`首先/其次/最后`、`赋能/抓手`、`综上所述，奠定了坚实基础`；
- **Claude 味**：`这是一个非常好的问题`、`值得注意的是`、`一方面…另一方面…`、英文从句直译的长定语；
- **Gemini 味**：等长流水线清单、机械加粗标签堆叠、丝滑但没有重心的均质节奏。

这个 Skill 不需要额外调用 DeepSeek API，而是通过 **「去源模型味（Detox）+ 注入 DeepSeek 正向语言指纹（Style DNA）+ 零依赖 Python 量化自检（Audit & Fact Guard）」** 闭环，让任何主流模型直接输出地道、犀利、有呼吸感的 DeepSeek 中文文风。

> **定位说明**：这是一个**中文风格迁移 Skill**，不是“降 AI 率 / 过查重工具”。高浓度模式下，文本会刻意呈现鲜明的 DeepSeek 表达节律。

---

## 三种内置模式

| 模式 | 风格定位 | 适用场景 | 核心特征 |
| :--- | :--- | :--- | :--- |
| `v3-tech` | **V3 工程老司机体** | 技术文档、用户手册、教程、排错指南、Code Review | 术语精准 + 动词接地气 + 边界前置 + 短断言避坑 |
| `r1-essay` | **R1 锐评散文体** | 科技评论、深度长文、产品分析、公众号文章 | 破题凌厉 + 精准对比 + 克制隐喻 + 长短句呼吸感 |
| `direct` | **极简直给体** | 日常问答、架构选型、方案评审、汇报结论 | 零寒暄 + 结论顶格 + 按权重切分 + 拒绝车轱辘话 |

支持三档浓度：`light`（去翻译腔微调）/ `medium`（默认，自然耐读）/ `heavy`（高浓度 DeepSeek 味）。

---

## 实测对比（同一段 GPT/Claude 味原文 → 三种模式）

原文见 [examples/source_gpt_claude.md](examples/source_gpt_claude.md)（442 字，检出 **8 处** GPT/Claude 味残留，`v3-tech` 基线分 **45 / 100**）：

### 1. `v3-tech`（V3 工程老司机体 — 45 → **92 / 100**，源味残留 8 → **0**）
> 面对 20 万行历史代码、单测覆盖率只有 35% 的老系统，别一上来就放开让 AI Coding Agent 全仓改代码。
>
> AI 写样板代码、补单元测试确实快。但老项目最缺的是显式架构约束，模型看不到隐性耦合，跨模块一动就容易埋下回归 Bug。先圈一块非核心边缘模块试水。把工具链跑稳再说。
>
> 真正兜底的是硬门禁：拿 `pytest` 自动化测试和现有 `CI/CD` 流水线卡死提交入口，每次改动必须过检。这一步别省。

### 2. `r1-essay`（R1 锐评散文体 — 53 → **84 / 100**，源味残留 8 → **0**）
> 把 AI Coding Agent 直接丢进一套 20 万行、测试覆盖率只有 35% 的老代码里，往往不是提效，而是给技术债踩油门。
>
> AI 最擅长顺着清晰路标狂奔：写样板、补单测，手脚极快。但存量系统的坑从来不在语法层。它们藏在没写进文档的跨模块暗礁里——模型看不见历史包袱，改得越顺手，回归 Bug 埋得越深。

### 3. `direct`（极简直给体 — 45 → **100 / 100**，源味残留 8 → **0**）
> 20 万行老代码、单测覆盖率只有 35%，现在绝不能全仓放开 AI Coding Agent。
>
> AI 写样板和补单测很快，但在缺约束的老系统里跨模块改代码，很容易带出隐蔽回归 Bug。按这个顺序落地：
> 1. 先在非核心边缘模块小范围试跑，确认工具链稳定再扩围。
> 2. 用 `pytest` 和现有 `CI/CD` 流水线把提交门禁卡死，不过检不合入。
> 3. 保留人工 Code Review，专门核对跨模块影响。
>
> 先补门禁，再放权限。顺序别反。

所有改写均通过 `Fact Guard` 硬校验：数字（`20`、`35`）、行内代码（`` `pytest` ``、`` `CI/CD` ``）、URL 与代码块 **0 丢失**。

---

## 快速安装

### 方式一：一键安装（支持 Claude Code / Codex / Cursor / Antigravity 等）

```bash
npx skills add NO00/deepseek-style-skill
```

### 方式二：克隆并复制到 Agent Skills 目录

```bash
git clone https://github.com/NO00/deepseek-style-skill.git
```

将仓库中的 `deepseek-style/` 目录复制到对应工具的 skills 目录即可：
- **Antigravity**: `~/.gemini/config/skills/deepseek-style`（全局）或 `<workspace>/.agents/skills/deepseek-style`（项目）
- **Claude Code**: `~/.claude/skills/deepseek-style`
- **Codex**: `~/.codex/skills/deepseek-style`
- **Cursor / OpenCode**: 放入对应 `.skills` 或 `.agents/skills/` 目录

### 方式三：直接运行零依赖风格指纹脚本（无需安装任何第三方库）

```bash
# 单文件审计（支持 Markdown / TXT / stdin `-`）
python deepseek-style/scripts/style_audit.py audit examples/out_v3_tech.md --mode v3-tech --format markdown

# 改写前后对比 + 事实保护校验（Fact Guard）
python deepseek-style/scripts/style_audit.py compare examples/source_gpt_claude.md examples/out_v3_tech.md --mode v3-tech --format markdown

# 生成统一 diff
python deepseek-style/scripts/style_audit.py diff examples/source_gpt_claude.md examples/out_v3_tech.md
```

---

## 示例提示词

- `用 deepseek-style 的 v3-tech 模式帮我重写这份操作手册，保留所有命令、参数和数值。`
- `用 deepseek-style（r1-essay，medium 浓度）写一篇 800 字分析，聊聊为什么很多团队的 Agent 落地卡在权限和评估上。`
- `用 deepseek-style 的 direct 模式回答这个问题，别客套，先给结论再给边界条件。`

---

## 目录结构

```text
deepseek-style-skill/
├── deepseek-style/
│   ├── SKILL.md                         # 核心工作流、三模式与浓度规范、防翻车护栏
│   ├── agents/openai.yaml               # Codex / Agent 元数据
│   ├── references/
│   │   ├── style_dna.md                 # DeepSeek 正向语言指纹 + 防翻车红线
│   │   ├── source_detox.md              # 去 GPT / Claude / Gemini 源模型味速查表
│   │   └── examples_before_after.md     # 三模式改写前后对照库与翻车反例
│   └── scripts/
│       └── style_audit.py               # 零依赖 Python 风格指纹审计、对比与 Fact Guard
├── examples/                            # 同一原文 + 三模式改写实测样本
└── tests/
    └── test_style_audit.py              # 零依赖 unittest 测试套件
```

运行单元测试：

```bash
python -m unittest discover -s tests -v
```

---

## License

[MIT](LICENSE)
