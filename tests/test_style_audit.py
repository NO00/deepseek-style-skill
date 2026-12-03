import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "deepseek-style" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import style_audit as sa  # noqa: E402


GPT_CLAUDE_SAMPLE = """\
随着大语言模型技术的快速发展，越来越多团队开始关注企业级知识库检索系统的构建与优化。
值得注意的是，这是一个非常好的工程方向。首先，我们需要在 1000 万条文档规模下对索引延迟进行深入分析；其次，一方面向量召回具备语义泛化能力，另一方面关键词检索在精确匹配场景下依然发挥着重要作用；最后，我们还需关注缓存命中率与 `BM25` 权重的调优。
综上所述，采用混合检索架构不仅显著提升了回答准确率，更为后续智能体应用的发展奠定了坚实基础。希望这些信息对你有所帮助！
更多参考资料见 https://example.com/rag-guide 。
"""

DEEPSEEK_V3_TECH_REWRITE = """\
搭 1000 万条文档的企业知识库，别一上来就只堆向量库。
纯向量召回的语义泛化强，但碰到精确编号、型号或接口名经常漏招，关键词检索这时候反而稳得多。线上真正扛打的是混合检索。先把 `BM25` 和向量两路结果拉平，再去盯索引延迟和缓存命中率调权重。顺序别搞反。
实测细节看 https://example.com/rag-guide 。
"""

CRINGE_SAMPLE = """\
说白了，搞架构这事儿，你品，你细品。别整虚的！直接起飞！懂的都懂！
真正的高手，从不被工具绑架。真正的系统，从来不是画出来的。
"""


class TestStyleAudit(unittest.TestCase):
    def test_detects_gpt_and_claude_residue(self):
        rep = sa.audit_text(GPT_CLAUDE_SAMPLE, mode="v3-tech")
        self.assertGreaterEqual(rep.sourceFlavorTotal, 4)
        families = {h["family"] for h in rep.sourceFlavorHits}
        self.assertIn("gpt", families)
        self.assertIn("claude", families)
        self.assertLess(rep.styleFitScore, 70)

    def test_deepseek_rewrite_scores_higher_and_passes_fact_guard(self):
        cmp_res = sa.compare_texts(GPT_CLAUDE_SAMPLE, DEEPSEEK_V3_TECH_REWRITE, mode="v3-tech")
        self.assertTrue(cmp_res["factGuard"]["ok"], msg=f"Fact guard failed: {cmp_res['factGuard']}")
        self.assertEqual(cmp_res["after"]["sourceFlavorTotal"], 0)
        self.assertEqual(cmp_res["after"]["cringeTotal"], 0)
        self.assertGreater(cmp_res["deltas"]["styleFitDelta"], 20)
        self.assertGreaterEqual(cmp_res["after"]["styleFitScore"], 85)

    def test_fact_guard_catches_dropped_number_code_and_url(self):
        broken = "搭企业知识库别只堆向量库，混合检索更稳。顺序别搞反。"
        cmp_res = sa.compare_texts(GPT_CLAUDE_SAMPLE, broken, mode="v3-tech")
        fg = cmp_res["factGuard"]
        self.assertFalse(fg["ok"])
        self.assertIn("1000", fg["missingNumbers"])
        self.assertIn("BM25", fg["missingCodeSpans"])
        self.assertTrue(any("example.com/rag-guide" in u for u in fg["missingUrls"]))

    def test_cringe_guardrail_flags_greasy_slang_and_aphorism_spam(self):
        rep = sa.audit_text(CRINGE_SAMPLE, mode="r1-essay")
        self.assertGreaterEqual(rep.cringeTotal, 2)
        self.assertEqual(rep.scoreBreakdown["guardrails"], 0)

    def test_markdown_code_blocks_and_tables_excluded_from_prose(self):
        md = """\
---
title: Demo
---
# 标题

| 列A | 列B |
| --- | --- |
| 1 | 2 |

```python
# 随着人工智能的快速发展，综上所述，说白了
x = 42
```

部署服务前先核对端口 `8080`，确认没被占用再拉起进程。这一步别省。
"""
        rep = sa.audit_text(md, mode="v3-tech")
        self.assertEqual(rep.sourceFlavorTotal, 0)
        self.assertEqual(rep.cringeTotal, 0)

    def test_cli_audit_and_compare_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p_orig = Path(tmp) / "orig.md"
            p_rev = Path(tmp) / "rev.md"
            p_orig.write_text(GPT_CLAUDE_SAMPLE, encoding="utf-8")
            p_rev.write_text(DEEPSEEK_V3_TECH_REWRITE, encoding="utf-8")

            r_audit = subprocess.run(
                [sys.executable, str(SCRIPT_DIR / "style_audit.py"), "audit", str(p_rev), "--mode", "v3-tech"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            payload = json.loads(r_audit.stdout)
            self.assertEqual(payload["mode"], "v3-tech")
            self.assertGreaterEqual(payload["styleFitScore"], 85)

            r_cmp = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_DIR / "style_audit.py"),
                    "compare",
                    str(p_orig),
                    str(p_rev),
                    "--mode",
                    "v3-tech",
                    "--format",
                    "markdown",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertIn("Fact Guard", r_cmp.stdout)
            self.assertIn("PASS", r_cmp.stdout)


if __name__ == "__main__":
    unittest.main()
