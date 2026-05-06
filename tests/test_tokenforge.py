"""
TokenForge - Test Suite
TokenForge 测试套件
"""

import sys
import os
import json
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tokenforge.core.config import ConfigManager, DEFAULT_CONFIG
from tokenforge.core.estimator import TokenEstimator
from tokenforge.core.engine import TokenForgeEngine
from tokenforge.compressors import (
    CompressionPipeline,
    WhitespaceCompressor,
    CommentCompressor,
    DuplicateCompressor,
    ANSICompressor,
    LineTruncator,
    SemanticCompressor,
    ImportDedupCompressor,
)
from tokenforge.analyzers import ContentAnalyzer


class TestTokenEstimator(unittest.TestCase):
    """Test token estimation."""

    def setUp(self):
        self.estimator = TokenEstimator(model="gpt-4")

    def test_empty_text(self):
        self.assertEqual(self.estimator.estimate(""), 0)
        self.assertEqual(self.estimator.estimate("   "), 0)

    def test_simple_text(self):
        tokens = self.estimator.estimate("Hello, world!")
        self.assertGreater(tokens, 0)
        self.assertLess(tokens, 10)

    def test_code_content(self):
        code = "def hello():\n    print('Hello, world!')\n    return True"
        tokens = self.estimator.estimate(code)
        self.assertGreater(tokens, 5)

    def test_chinese_text(self):
        tokens = self.estimator.estimate("这是一个测试文本")
        self.assertGreater(tokens, 0)

    def test_detailed_estimation(self):
        text = "Hello world\nprint('test')\n# comment\nhttps://example.com"
        detail = self.estimator.estimate_detailed(text)
        self.assertIn("total_tokens", detail)
        self.assertIn("breakdown", detail)
        self.assertGreater(detail["total_tokens"], 0)

    def test_cost_estimation(self):
        model_config = {
            "name": "GPT-4",
            "cost_per_1k_input": 0.03,
            "cost_per_1k_output": 0.06,
        }
        cost = self.estimator.estimate_cost("Hello world", model_config)
        self.assertGreater(cost["total_cost"], 0)
        self.assertIn("input_cost", cost)
        self.assertIn("output_cost", cost)

    def test_line_estimation(self):
        text = "line one\nline two\nline three\n"
        result = self.estimator.estimate_lines(text)
        self.assertEqual(result["total_lines"], 4)
        self.assertGreater(result["total_tokens"], 0)


class TestCompressors(unittest.TestCase):
    """Test compression modules."""

    def test_whitespace_compressor(self):
        compressor = WhitespaceCompressor()
        text = "hello\n\n\n\nworld\n   trailing   "
        result, stats = compressor.compress(text)
        self.assertIn("hello", result)
        self.assertIn("world", result)
        self.assertLess(len(result), len(text))
        self.assertIn("reduction_pct", stats)

    def test_comment_compressor(self):
        compressor = CommentCompressor()
        text = "# This is a comment\ncode line\n# Another comment\nmore code"
        result, stats = compressor.compress(text)
        self.assertIn("code line", result)
        self.assertIn("more code", result)
        self.assertGreater(stats.get("comments_removed", 0), 0)

    def test_duplicate_compressor(self):
        compressor = DuplicateCompressor()
        text = "line one\nline two\nline one\nline three\nline two"
        result, stats = compressor.compress(text)
        self.assertGreater(stats.get("duplicates_removed", 0), 0)

    def test_ansi_compressor(self):
        compressor = ANSICompressor()
        text = "\x1b[32mgreen text\x1b[0m normal text"
        result, stats = compressor.compress(text)
        self.assertNotIn("\x1b", result)
        self.assertIn("green text", result)
        self.assertIn("normal text", result)

    def test_line_truncator(self):
        compressor = LineTruncator()
        text = "short\n" + "a" * 300 + "\nmedium line"
        result, stats = compressor.compress(text, max_length=100)
        self.assertGreater(stats.get("lines_truncated", 0), 0)

    def test_import_dedup(self):
        compressor = ImportDedupCompressor()
        text = "import os\nimport sys\nimport os\nfrom json import loads\nfrom json import dumps\nfrom json import loads\ncode"
        result, stats = compressor.compress(text)
        self.assertGreater(stats.get("imports_consolidated", 0), 0)

    def test_pipeline(self):
        pipeline = CompressionPipeline()
        pipeline.add(ANSICompressor())
        pipeline.add(WhitespaceCompressor())
        text = "\x1b[32mhello\x1b[0m\n\n\nworld"
        result, stats = pipeline.run(text)
        self.assertLess(len(result), len(text))
        self.assertEqual(len(stats), 2)

    def test_pipeline_strategies(self):
        for strategy in ["aggressive", "balanced", "conservative"]:
            pipeline = CompressionPipeline().build_strategy(strategy)
            self.assertGreater(len(pipeline._compressors), 0)


class TestContentAnalyzer(unittest.TestCase):
    """Test content analysis."""

    def setUp(self):
        self.analyzer = ContentAnalyzer()

    def test_empty_content(self):
        result = self.analyzer.analyze("")
        self.assertEqual(result["statistics"]["total_chars"], 0)

    def test_code_detection(self):
        code = "def hello():\n    print('test')\n    return True\nimport os\nfrom sys import path"
        result = self.analyzer.analyze(code)
        self.assertIn(result["classification"]["type"], ["code", "unknown"])

    def test_log_detection(self):
        log = "2024-01-01 12:00:00 INFO Starting service\n2024-01-01 12:00:01 ERROR Connection failed\n2024-01-01 12:00:02 WARN Retry"
        result = self.analyzer.analyze(log)
        self.assertEqual(result["classification"]["type"], "log")

    def test_documentation_detection(self):
        doc = "# Title\n\n## Section 1\n\nSome text here\n\n- Item 1\n- Item 2\n\n[Link](https://example.com)"
        result = self.analyzer.analyze(doc)
        self.assertIn(result["classification"]["type"], ["documentation", "unknown"])

    def test_recommendations(self):
        text = "\x1b[32mcolored\x1b[0m\n\n\n\nline1\nline1\nline2\nline2\nline2"
        result = self.analyzer.analyze(text)
        self.assertGreater(len(result["recommendations"]), 0)


class TestConfigManager(unittest.TestCase):
    """Test configuration management."""

    def test_default_config(self):
        config = ConfigManager()
        self.assertIsNotNone(config.get("general"))
        self.assertIsNotNone(config.get("models"))
        self.assertIsNotNone(config.get("compression"))

    def test_get_model_config(self):
        config = ConfigManager()
        model = config.get_model_config("gpt-4")
        self.assertEqual(model["name"], "GPT-4")
        self.assertIn("cost_per_1k_input", model)

    def test_get_all_models(self):
        config = ConfigManager()
        models = config.get_all_models()
        self.assertGreater(len(models), 5)

    def test_get_strategy_config(self):
        config = ConfigManager()
        strategy = config.get_strategy_config("balanced")
        self.assertIn("remove_comments", strategy)

    def test_unknown_key(self):
        config = ConfigManager()
        self.assertIsNone(config.get("nonexistent.key"))


class TestEngine(unittest.TestCase):
    """Test main engine."""

    def setUp(self):
        self.engine = TokenForgeEngine()

    def test_analyze(self):
        content = "# Test\n\ndef hello():\n    print('hello')\n\nimport os\nimport os"
        result = self.engine.analyze(content)
        self.assertIn("summary", result)
        self.assertIn("token_analysis", result)
        self.assertIn("recommendations", result)
        self.assertGreater(result["summary"]["estimated_tokens"], 0)

    def test_compress(self):
        content = "# Comment\n\ncode line\n\n\n# Another comment\nmore code\n\n\n\n"
        result = self.engine.compress(content, strategy="balanced")
        self.assertIn("compressed", result)
        self.assertIn("original_tokens", result)
        self.assertIn("compressed_tokens", result)
        self.assertGreater(result["reduction_pct"], 0)

    def test_estimate(self):
        result = self.engine.estimate("Hello world", model="gpt-4")
        self.assertGreater(result["tokens"], 0)
        self.assertGreater(result["cost_usd"], 0)

    def test_estimate_all_models(self):
        result = self.engine.estimate_all_models("Hello world test content")
        self.assertIn("models", result)
        self.assertGreater(len(result["models"]), 5)

    def test_benchmark(self):
        content = "# Header\n\nSome text here\n\n" * 50
        result = self.engine.benchmark(content)
        self.assertIn("strategies", result)
        self.assertIn("conservative", result["strategies"])
        self.assertIn("balanced", result["strategies"])
        self.assertIn("aggressive", result["strategies"])

    def test_dashboard(self):
        result = self.engine.get_dashboard(days=7)
        self.assertIn("period_days", result)
        self.assertIn("total_operations", result)


class TestIntegration(unittest.TestCase):
    """Integration tests."""

    def test_full_workflow(self):
        """Test complete analyze -> compress workflow."""
        engine = TokenForgeEngine()

        # Sample content with various patterns
        content = """
# Project README

## Installation

```bash
pip install tokenforge
npm install -g tokenforge
```

## Usage

```python
import os
import sys
import os
from json import loads

def main():
    print("Hello, world!")
    # This is a comment
    return True
```

## Links

- [GitHub](https://github.com/example/project)
- [Docs](https://docs.example.com)

\x1b[32mColored output\x1b[0m
\x1b[1mBold text\x1b[0m

Some repeated line
Some repeated line
Some repeated line

Another repeated line
Another repeated line

        """.strip()

        # Analyze
        analysis = engine.analyze(content)
        self.assertGreater(analysis["summary"]["estimated_tokens"], 0)

        # Compress with different strategies
        for strategy in ["conservative", "balanced", "aggressive"]:
            result = engine.compress(content, strategy=strategy)
            self.assertGreater(result["compressed_tokens"], 0)
            self.assertGreaterEqual(result["reduction_pct"], 0)

        # Benchmark
        bench = engine.benchmark(content)
        self.assertIn("recommendation", bench)


if __name__ == "__main__":
    unittest.main(verbosity=2)
