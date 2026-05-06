"""
TokenForge Compressors - Text compression strategies
文本压缩策略模块
"""

import re
import hashlib
from typing import Dict, List, Optional, Tuple
from abc import ABC, abstractmethod


class BaseCompressor(ABC):
    """Base class for all compressors."""

    @abstractmethod
    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        """
        Compress text and return (compressed_text, stats).

        Args:
            text: Input text to compress
            **kwargs: Additional options

        Returns:
            Tuple of (compressed_text, compression_stats)
        """
        pass

    @staticmethod
    def _count_tokens_approx(text: str, chars_per_token: float = 3.5) -> int:
        """Approximate token count."""
        return max(1, int(len(text) / chars_per_token))


class WhitespaceCompressor(BaseCompressor):
    """Compress whitespace while preserving structure."""

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        # Collapse multiple blank lines to single
        result = re.sub(r"\n{3,}", "\n\n", text)

        # Collapse trailing whitespace per line
        result = re.sub(r"[ \t]+$", "", result, flags=re.MULTILINE)

        # Collapse multiple spaces to single (outside code blocks)
        result = self._collapse_spaces_outside_code(result)

        # Remove leading/trailing whitespace
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "whitespace",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats

    def _collapse_spaces_outside_code(self, text: str) -> str:
        """Collapse multiple spaces outside of code blocks."""
        result = []
        in_code_block = False
        for line in text.split("\n"):
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                result.append(line)
            elif in_code_block:
                result.append(line)
            else:
                # Collapse multiple spaces to single
                result.append(re.sub(r" {2,}", " ", line))
        return "\n".join(result)


class CommentCompressor(BaseCompressor):
    """Remove or minimize comments from text/code."""

    # Comment patterns for various languages
    COMMENT_PATTERNS = [
        # Single-line comments
        (re.compile(r"#[^\n]*"), "#"),
        (re.compile(r"//[^\n]*"), "//"),
        (re.compile(r"--[^\n]*"), "--"),
        # HTML/XML comments
        (re.compile(r"<!--[\s\S]*?-->", re.DOTALL), "<!--"),
        # SQL comments
        (re.compile(r"/\*[\s\S]*?\*/", re.DOTALL), "/*"),
    ]

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        result = text
        removed_count = 0

        for pattern, marker in self.COMMENT_PATTERNS:
            matches = pattern.findall(result)
            removed_count += len(matches)
            # Remove full-line comments only (line starts with comment marker)
            result = re.sub(
                rf"^[ \t]*{re.escape(marker)}[^\n]*\n?",
                "",
                result,
                flags=re.MULTILINE
            )

        # Clean up trailing blank lines from removed comments
        result = re.sub(r"\n{3,}", "\n\n", result)
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "comment",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "comments_removed": removed_count,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats


class DuplicateCompressor(BaseCompressor):
    """Remove duplicate lines and blocks."""

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        lines = text.split("\n")
        seen = set()
        unique_lines = []
        duplicate_count = 0

        for line in lines:
            line_hash = hashlib.md5(line.strip().encode()).hexdigest() if line.strip() else ""
            if line_hash and line_hash in seen:
                duplicate_count += 1
                continue
            if line_hash:
                seen.add(line_hash)
            unique_lines.append(line)

        result = "\n".join(unique_lines)
        result = re.sub(r"\n{3,}", "\n\n", result)
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "duplicate",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "duplicates_removed": duplicate_count,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats


class ANSICompressor(BaseCompressor):
    """Remove ANSI escape codes and terminal formatting."""

    ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]|\x1b\].*?\x07|\x1b\[.*?m")
    PROGRESS_PATTERN = re.compile(r"\r[^\n]*")

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        # Remove ANSI escape codes
        result = self.ANSI_PATTERN.sub("", text)

        # Remove carriage returns with content (progress bars)
        result = self.PROGRESS_PATTERN.sub("", result)

        # Remove other control characters (except newline and tab)
        result = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", result)

        # Clean up
        result = re.sub(r"\n{3,}", "\n\n", result)
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "ansi",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats


class LineTruncator(BaseCompressor):
    """Truncate long lines while preserving code structure."""

    def compress(self, text: str, max_length: int = 200, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        lines = text.split("\n")
        truncated_lines = []
        truncated_count = 0
        in_code_block = False

        for line in lines:
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                truncated_lines.append(line)
                continue

            if in_code_block:
                # Don't truncate inside code blocks
                truncated_lines.append(line)
            elif len(line) > max_length:
                # Smart truncation: try to break at word boundary
                truncated = self._smart_truncate(line, max_length)
                truncated_lines.append(truncated)
                truncated_count += 1
            else:
                truncated_lines.append(line)

        result = "\n".join(truncated_lines)
        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "line_truncator",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "lines_truncated": truncated_count,
            "max_length": max_length,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats

    def _smart_truncate(self, line: str, max_length: int) -> str:
        """Truncate line at a word boundary near max_length."""
        if len(line) <= max_length:
            return line

        # Try to find a good break point
        truncated = line[:max_length]
        # Look for last space or punctuation
        last_break = max(
            truncated.rfind(" "),
            truncated.rfind(","),
            truncated.rfind(";"),
            truncated.rfind("("),
        )
        if last_break > max_length * 0.7:
            return truncated[:last_break] + "..."
        return truncated + "..."


class SemanticCompressor(BaseCompressor):
    """
    Semantic grouping compressor - groups related content
    and removes redundant context.
    """

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        lines = text.split("\n")
        grouped = self._group_semantically(lines)
        result = "\n".join(grouped)
        result = re.sub(r"\n{3,}", "\n\n", result)
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "semantic",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats

    def _group_semantically(self, lines: List[str]) -> List[str]:
        """Group lines by semantic similarity."""
        if not lines:
            return lines

        result = []
        current_group = []
        current_type = None

        for line in lines:
            line_type = self._classify_line_type(line)

            if line_type == current_type and line_type != "blank":
                current_group.append(line)
            else:
                if current_group:
                    # Add group separator
                    if current_type not in ("blank", "separator"):
                        result.extend(current_group)
                    current_group = []

                if line_type == "blank":
                    # Only add single blank line
                    if not result or result[-1].strip() != "":
                        result.append("")
                elif line_type == "separator":
                    result.append(line)
                else:
                    current_group = [line]
                    current_type = line_type

        # Don't forget the last group
        if current_group:
            result.extend(current_group)

        return result

    def _classify_line_type(self, line: str) -> str:
        """Classify line type for semantic grouping."""
        stripped = line.strip()
        if not stripped:
            return "blank"
        if re.match(r"^[=\-]{3,}$", stripped):
            return "separator"
        if stripped.startswith("#") or stripped.startswith("//"):
            return "comment"
        if stripped.startswith("import ") or stripped.startswith("from "):
            return "import"
        if re.match(r"^(def|class|function|async def|pub fn|func)\s", stripped):
            return "definition"
        return "content"


class ImportDedupCompressor(BaseCompressor):
    """Deduplicate and consolidate import statements."""

    IMPORT_PATTERN = re.compile(
        r"^(import\s+.+|from\s+[\w.]+\s+import\s+.+)$",
        re.MULTILINE
    )

    def compress(self, text: str, **kwargs) -> Tuple[str, Dict]:
        original_len = len(text)
        original_tokens = self._count_tokens_approx(text)

        lines = text.split("\n")
        imports = []
        non_import_lines = []
        seen_imports = set()

        for line in lines:
            stripped = line.strip()
            if self.IMPORT_PATTERN.match(stripped):
                normalized = stripped.lower().replace(" ", "")
                if normalized not in seen_imports:
                    seen_imports.add(normalized)
                    imports.append(stripped)
            else:
                non_import_lines.append(line)

        # Consolidate imports from same module
        consolidated = self._consolidate_imports(imports)

        # Find the first import position and insert consolidated imports
        result_lines = []
        imports_inserted = False
        first_import_idx = None

        for i, line in enumerate(lines):
            stripped = line.strip()
            if self.IMPORT_PATTERN.match(stripped) and first_import_idx is None:
                first_import_idx = i
                if not imports_inserted:
                    result_lines.extend(consolidated)
                    imports_inserted = True
            elif not self.IMPORT_PATTERN.match(stripped):
                result_lines.append(line)

        if not imports_inserted and consolidated:
            result_lines = consolidated + [""] + result_lines

        result = "\n".join(result_lines)
        result = re.sub(r"\n{3,}", "\n\n", result)
        result = result.strip()

        compressed_tokens = self._count_tokens_approx(result)
        stats = {
            "compressor": "import_dedup",
            "original_length": original_len,
            "compressed_length": len(result),
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "imports_consolidated": len(imports) - len(consolidated),
            "reduction_pct": round((1 - len(result) / max(original_len, 1)) * 100, 1),
        }
        return result, stats

    def _consolidate_imports(self, imports: List[str]) -> List[str]:
        """Consolidate imports from the same module."""
        from_imports = {}  # module -> list of names
        direct_imports = []

        for imp in imports:
            stripped = imp.strip()
            if stripped.startswith("from "):
                # Parse: from module import name1, name2
                match = re.match(r"from\s+([\w.]+)\s+import\s+(.+)", stripped)
                if match:
                    module = match.group(1)
                    names = [n.strip() for n in match.group(2).split(",")]
                    if module not in from_imports:
                        from_imports[module] = []
                    from_imports[module].extend(names)
            else:
                direct_imports.append(stripped)

        result = []
        for module, names in sorted(from_imports.items()):
            unique_names = list(dict.fromkeys(names))  # Preserve order, remove dups
            if len(unique_names) <= 4:
                result.append(f"from {module} import {', '.join(unique_names)}")
            else:
                # Split into multiple lines for readability
                result.append(f"from {module} import (")
                for name in unique_names:
                    result.append(f"    {name},")
                result.append(")")

        result.extend(direct_imports)
        return result


class CompressionPipeline:
    """
    Pipeline for applying multiple compressors in sequence.
    """

    def __init__(self):
        self._compressors: List[BaseCompressor] = []

    def add(self, compressor: BaseCompressor) -> "CompressionPipeline":
        """Add a compressor to the pipeline."""
        self._compressors.append(compressor)
        return self

    def run(self, text: str, **kwargs) -> Tuple[str, List[Dict]]:
        """
        Run all compressors in sequence.

        Returns:
            Tuple of (final_text, list_of_stats)
        """
        result = text
        all_stats = []

        for compressor in self._compressors:
            result, stats = compressor.compress(result, **kwargs)
            all_stats.append(stats)

        return result, all_stats

    def build_strategy(self, strategy: str) -> "CompressionPipeline":
        """
        Build a compression pipeline from a named strategy.

        Args:
            strategy: One of "aggressive", "balanced", "conservative"
        """
        self._compressors = []

        if strategy == "aggressive":
            self.add(ANSICompressor())
            self.add(CommentCompressor())
            self.add(WhitespaceCompressor())
            self.add(DuplicateCompressor())
            self.add(LineTruncator())
            self.add(ImportDedupCompressor())
            self.add(SemanticCompressor())

        elif strategy == "balanced":
            self.add(ANSICompressor())
            self.add(CommentCompressor())
            self.add(DuplicateCompressor())
            self.add(ImportDedupCompressor())
            self.add(SemanticCompressor())

        elif strategy == "conservative":
            self.add(ANSICompressor())
            self.add(DuplicateCompressor())
            self.add(ImportDedupCompressor())

        return self
