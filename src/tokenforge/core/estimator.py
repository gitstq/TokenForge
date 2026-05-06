"""
TokenForge Core - Token Estimator
Token估算模块 - 支持多种LLM模型的精确Token估算
"""

import re
import math
from typing import Dict, List, Optional, Tuple


class TokenEstimator:
    """
    Estimate token count for different LLM models.

    Uses a hybrid approach:
    1. Model-specific character-to-token ratios
    2. BPE-like word boundary detection
    3. Special token handling (code, URLs, etc.)
    """

    # Special patterns that affect tokenization
    PATTERNS = {
        "code_block": re.compile(r"```[\s\S]*?```", re.MULTILINE),
        "inline_code": re.compile(r"`[^`]+`"),
        "url": re.compile(r"https?://[^\s<>\"']+"),
        "file_path": re.compile(r"[\w./\\~-]+\.\w{1,10}"),
        "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
        "number": re.compile(r"\b\d+[\d,.]*\b"),
        "long_word": re.compile(r"\b\w{20,}\b"),
        "non_ascii": re.compile(r"[^\x00-\x7F]"),
        "whitespace_seq": re.compile(r"\s{2,}"),
        "repeated_chars": re.compile(r"(.)\1{4,}"),
    }

    # Language-specific token ratios (chars per token, lower = more tokens)
    LANGUAGE_RATIOS = {
        "en": 4.0,       # English
        "zh": 1.5,       # Chinese
        "ja": 1.5,       # Japanese
        "ko": 2.0,       # Korean
        "code": 3.0,     # Programming code
        "mixed": 2.5,    # Mixed content
    }

    def __init__(self, model: str = "gpt-4", chars_per_token: float = 3.5):
        self.model = model
        self.chars_per_token = chars_per_token

    def estimate(self, text: str) -> int:
        """
        Estimate token count for text.

        Uses a multi-factor estimation approach:
        - Base estimation from character count
        - Adjustments for special content (code, URLs, etc.)
        - Language detection adjustments
        """
        if not text or not text.strip():
            return 0

        text_length = len(text)

        # Detect dominant language
        lang_ratio = self._detect_language_ratio(text)

        # Base token estimate
        base_tokens = text_length / lang_ratio

        # Apply special content adjustments
        adjustment = self._calculate_adjustments(text, text_length)

        # Final estimate with adjustment
        estimated = int(base_tokens * (1 + adjustment))

        return max(1, estimated)

    def estimate_detailed(self, text: str) -> Dict:
        """
        Provide detailed token estimation breakdown.
        """
        if not text or not text.strip():
            return {
                "total_tokens": 0,
                "total_chars": 0,
                "chars_per_token": 0,
                "breakdown": {},
                "language": "unknown",
            }

        text_length = len(text)
        lang_ratio = self._detect_language_ratio(text)
        base_tokens = text_length / lang_ratio
        adjustment = self._calculate_adjustments(text, text_length)
        total_tokens = int(base_tokens * (1 + adjustment))

        # Detailed breakdown
        breakdown = {
            "plain_text_chars": text_length,
            "code_blocks": len(self.PATTERNS["code_block"].findall(text)),
            "inline_code": len(self.PATTERNS["inline_code"].findall(text)),
            "urls": len(self.PATTERNS["url"].findall(text)),
            "file_paths": len(self.PATTERNS["file_path"].findall(text)),
            "numbers": len(self.PATTERNS["number"].findall(text)),
            "long_words": len(self.PATTERNS["long_word"].findall(text)),
            "non_ascii_chars": len(self.PATTERNS["non_ascii"].findall(text)),
            "lines": text.count("\n") + 1,
            "words": len(text.split()),
        }

        return {
            "total_tokens": total_tokens,
            "total_chars": text_length,
            "chars_per_token": round(text_length / total_tokens, 2) if total_tokens > 0 else 0,
            "breakdown": breakdown,
            "language_ratio": lang_ratio,
            "adjustment_factor": round(adjustment, 4),
            "model": self.model,
        }

    def estimate_cost(self, text: str, model_config: Dict) -> Dict:
        """
        Estimate cost for text given model pricing.

        Args:
            text: Input text
            model_config: Model configuration with pricing info
        """
        tokens = self.estimate(text)
        input_cost = (tokens / 1000) * model_config.get("cost_per_1k_input", 0.03)
        # Assume output is roughly 30% of input for estimation
        estimated_output_tokens = int(tokens * 0.3)
        output_cost = (estimated_output_tokens / 1000) * model_config.get("cost_per_1k_output", 0.06)

        return {
            "input_tokens": tokens,
            "estimated_output_tokens": estimated_output_tokens,
            "input_cost": round(input_cost, 6),
            "output_cost": round(output_cost, 6),
            "total_cost": round(input_cost + output_cost, 6),
            "model": model_config.get("name", "Unknown"),
        }

    def _detect_language_ratio(self, text: str) -> float:
        """
        Detect dominant language and return appropriate chars-per-token ratio.
        """
        # Check for code-like content
        code_indicators = sum([
            len(self.PATTERNS["code_block"].findall(text)),
            len(self.PATTERNS["inline_code"].findall(text)),
            text.count("{") + text.count("}"),
            text.count("(") + text.count(")"),
            text.count(";"),
            text.count("def ") + text.count("class ") + text.count("function "),
            text.count("import ") + text.count("from ") + text.count("require("),
        ])

        if code_indicators > 10:
            return self.LANGUAGE_RATIOS["code"]

        # Count non-ASCII characters for CJK detection
        non_ascii = len(self.PATTERNS["non_ascii"].findall(text))
        total_chars = len(text) if text else 1
        non_ascii_ratio = non_ascii / total_chars

        if non_ascii_ratio > 0.3:
            # Likely CJK content
            return self.LANGUAGE_RATIOS["zh"]
        elif non_ascii_ratio > 0.1:
            # Mixed content
            return self.LANGUAGE_RATIOS["mixed"]
        else:
            return self.LANGUAGE_RATIOS["en"]

    def _calculate_adjustments(self, text: str, text_length: int) -> float:
        """
        Calculate token adjustment factor based on special content.

        Special content (code, URLs, numbers) typically uses more tokens
        per character than plain text.
        """
        if text_length == 0:
            return 0.0

        adjustment = 0.0

        # Code blocks: each block adds ~5% more tokens
        code_blocks = self.PATTERNS["code_block"].findall(text)
        code_ratio = sum(len(cb) for cb in code_blocks) / text_length
        adjustment += code_ratio * 0.15

        # Inline code: adds ~10% more tokens per occurrence
        inline_code = self.PATTERNS["inline_code"].findall(text)
        adjustment += len(inline_code) * 0.005

        # URLs: typically 2-3 tokens per URL
        urls = self.PATTERNS["url"].findall(text)
        url_chars = sum(len(u) for u in urls)
        url_ratio = url_chars / text_length
        adjustment += url_ratio * 0.2

        # File paths: similar to URLs
        file_paths = self.PATTERNS["file_path"].findall(text)
        fp_chars = sum(len(fp) for fp in file_paths)
        fp_ratio = fp_chars / text_length
        adjustment += fp_ratio * 0.1

        # Long words: more tokens per word
        long_words = self.PATTERNS["long_word"].findall(text)
        adjustment += len(long_words) * 0.003

        # Repeated characters: typically 1 token
        repeated = self.PATTERNS["repeated_chars"].findall(text)
        for match in repeated:
            saved_chars = len(match) - 1
            adjustment -= (saved_chars / text_length) * 0.3

        # Whitespace sequences: collapsed to 1 token
        whitespace = self.PATTERNS["whitespace_seq"].findall(text)
        for ws in whitespace:
            saved_chars = len(ws) - 1
            adjustment -= (saved_chars / text_length) * 0.2

        return adjustment

    def estimate_lines(self, text: str) -> Dict:
        """Estimate token usage per line."""
        lines = text.split("\n")
        line_estimates = []
        total = 0

        for i, line in enumerate(lines, 1):
            tokens = self.estimate(line)
            total += tokens
            line_estimates.append({
                "line": i,
                "chars": len(line),
                "tokens": tokens,
                "type": self._classify_line(line),
            })

        return {
            "total_tokens": total,
            "total_lines": len(lines),
            "average_tokens_per_line": round(total / max(len(lines), 1), 1),
            "lines": line_estimates,
        }

    def _classify_line(self, line: str) -> str:
        """Classify line type for analysis."""
        stripped = line.strip()
        if not stripped:
            return "blank"
        if stripped.startswith("#") or stripped.startswith("//"):
            return "comment"
        if stripped.startswith("import ") or stripped.startswith("from "):
            return "import"
        if self.PATTERNS["url"].search(stripped):
            return "url"
        if self.PATTERNS["file_path"].search(stripped) and len(stripped) < 200:
            return "file_path"
        if any(kw in stripped for kw in ["error", "Error", "ERROR", "exception", "Exception"]):
            return "error"
        if stripped.startswith("def ") or stripped.startswith("class ") or stripped.startswith("function "):
            return "definition"
        return "code"
