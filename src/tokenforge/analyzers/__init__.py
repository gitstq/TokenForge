"""
TokenForge Analyzers - Content analysis modules
内容分析模块
"""

import re
from typing import Dict, List, Optional, Tuple
from collections import Counter


class ContentAnalyzer:
    """
    Analyze text content for token optimization opportunities.
    Provides detailed insights about content structure and optimization potential.
    """

    # Patterns for content classification
    PATTERNS = {
        "code_block": re.compile(r"```[\s\S]*?```", re.MULTILINE),
        "inline_code": re.compile(r"`[^`]+`"),
        "url": re.compile(r"https?://[^\s<>\"']+"),
        "file_path": re.compile(r"(?:^|[\s\"'(])(?:/[^\s\"')]+|\.{0,2}/[^\s\"')]+|\w[\w./\\-]*\.\w{1,10})(?:$|[\s\"')])"),
        "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
        "number": re.compile(r"\b\d+[\d,.]*\b"),
        "hex_color": re.compile(r"#[0-9a-fA-F]{3,8}\b"),
        "uuid": re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"),
        "ip_address": re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
        "json": re.compile(r"\{[\s\S]*?\}|\[[\s\S]*?\]"),
        "xml_tag": re.compile(r"</?[a-zA-Z][\w.-]*(?:\s[^>]*)?/?>"),
        "ansi_escape": re.compile(r"\x1b\[[0-9;]*[a-zA-Z]"),
        "markdown_header": re.compile(r"^#{1,6}\s+.+$", re.MULTILINE),
        "markdown_list": re.compile(r"^\s*[-*+]\s+.+$", re.MULTILINE),
        "markdown_table": re.compile(r"^\|.+\|$", re.MULTILINE),
        "log_level": re.compile(r"\b(?:DEBUG|INFO|WARN(?:ING)?|ERROR|FATAL|CRITICAL|TRACE)\b"),
        "timestamp": re.compile(r"\b\d{4}[-/]\d{2}[-/]\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?\b"),
        "error_message": re.compile(r"(?:Error|Exception|Failed|Failure|Traceback|panic|fatal):?\s*.+", re.IGNORECASE),
        "warning_message": re.compile(r"(?:Warning|Warn|Caution):?\s*.+", re.IGNORECASE),
        "todo_comment": re.compile(r"(?:TODO|FIXME|HACK|XXX|NOTE|BUG):?\s*.+", re.IGNORECASE),
        "blank_line": re.compile(r"^\s*$", re.MULTILINE),
        "long_line": None,  # Set dynamically
        "repeated_line": None,  # Computed dynamically
    }

    def __init__(self):
        pass

    def analyze(self, text: str) -> Dict:
        """
        Perform comprehensive content analysis.

        Returns a detailed analysis report including:
        - Content statistics
        - Pattern detection results
        - Optimization recommendations
        - Content classification
        """
        if not text or not text.strip():
            return self._empty_analysis()

        lines = text.split("\n")
        total_chars = len(text)
        total_words = len(text.split())

        # Basic statistics
        stats = {
            "total_chars": total_chars,
            "total_lines": len(lines),
            "total_words": total_words,
            "non_blank_lines": sum(1 for l in lines if l.strip()),
            "blank_lines": sum(1 for l in lines if not l.strip()),
            "max_line_length": max(len(l) for l in lines),
            "avg_line_length": round(total_chars / max(len(lines), 1), 1),
        }

        # Pattern detection
        patterns = self._detect_patterns(text, lines)

        # Content classification
        classification = self._classify_content(text, lines, patterns)

        # Optimization recommendations
        recommendations = self._generate_recommendations(stats, patterns, classification)

        # Redundancy analysis
        redundancy = self._analyze_redundancy(lines)

        # Structure analysis
        structure = self._analyze_structure(lines)

        return {
            "statistics": stats,
            "patterns": patterns,
            "classification": classification,
            "recommendations": recommendations,
            "redundancy": redundancy,
            "structure": structure,
        }

    def _empty_analysis(self) -> Dict:
        """Return empty analysis result."""
        return {
            "statistics": {"total_chars": 0, "total_lines": 0, "total_words": 0,
                           "non_blank_lines": 0, "blank_lines": 0,
                           "max_line_length": 0, "avg_line_length": 0},
            "patterns": {},
            "classification": {"type": "empty", "confidence": 1.0},
            "recommendations": [],
            "redundancy": {"duplicate_lines": 0, "duplicate_pct": 0},
            "structure": {"sections": 0, "has_code_blocks": False},
        }

    def _detect_patterns(self, text: str, lines: List[str]) -> Dict:
        """Detect various patterns in the text."""
        patterns = {}

        for name, pattern in self.PATTERNS.items():
            if pattern is None:
                continue
            matches = pattern.findall(text)
            if isinstance(matches, list) and matches:
                patterns[name] = {
                    "count": len(matches),
                    "total_chars": sum(len(str(m)) for m in matches),
                    "pct_of_total": round(sum(len(str(m)) for m in matches) / max(len(text), 1) * 100, 1),
                }

        # Dynamic patterns
        # Long lines (>200 chars)
        long_lines = [l for l in lines if len(l) > 200]
        if long_lines:
            patterns["long_line"] = {
                "count": len(long_lines),
                "total_chars": sum(len(l) for l in long_lines),
                "pct_of_total": round(sum(len(l) for l in long_lines) / max(len(text), 1) * 100, 1),
            }

        # Repeated lines
        seen = {}
        duplicates = 0
        for line in lines:
            stripped = line.strip()
            if stripped:
                seen[stripped] = seen.get(stripped, 0) + 1
                if seen[stripped] > 1:
                    duplicates += 1
        if duplicates > 0:
            patterns["repeated_line"] = {
                "count": duplicates,
                "total_chars": 0,
                "pct_of_total": round(duplicates / max(len(lines), 1) * 100, 1),
            }

        return patterns

    def _classify_content(self, text: str, lines: List[str], patterns: Dict) -> Dict:
        """Classify the content type."""
        scores = {
            "code": 0,
            "log": 0,
            "documentation": 0,
            "data": 0,
            "conversation": 0,
            "config": 0,
        }

        # Code indicators
        code_indicators = sum([
            patterns.get("code_block", {}).get("count", 0) * 3,
            patterns.get("inline_code", {}).get("count", 0),
            text.count("{") + text.count("}"),
            text.count("(") + text.count(")"),
            text.count(";") * 2,
            text.count("def ") + text.count("class ") + text.count("function "),
            text.count("import ") + text.count("from ") + text.count("require("),
            text.count("return ") + text.count("if ") + text.count("for "),
        ])
        scores["code"] = min(code_indicators, 100)

        # Log indicators
        log_indicators = sum([
            patterns.get("log_level", {}).get("count", 0) * 5,
            patterns.get("timestamp", {}).get("count", 0) * 3,
            patterns.get("error_message", {}).get("count", 0) * 4,
            patterns.get("warning_message", {}).get("count", 0) * 3,
            patterns.get("ansi_escape", {}).get("count", 0) * 2,
        ])
        scores["log"] = min(log_indicators, 100)

        # Documentation indicators
        doc_indicators = sum([
            patterns.get("markdown_header", {}).get("count", 0) * 3,
            patterns.get("markdown_list", {}).get("count", 0) * 2,
            patterns.get("markdown_table", {}).get("count", 0) * 3,
            patterns.get("url", {}).get("count", 0) * 2,
            text.count("**") + text.count("__"),
            text.count("## ") + text.count("### "),
        ])
        scores["documentation"] = min(doc_indicators, 100)

        # Data indicators
        data_indicators = sum([
            patterns.get("json", {}).get("count", 0) * 4,
            patterns.get("xml_tag", {}).get("count", 0) * 2,
            patterns.get("number", {}).get("count", 0),
            patterns.get("uuid", {}).get("count", 0) * 3,
            patterns.get("ip_address", {}).get("count", 0) * 2,
        ])
        scores["data"] = min(data_indicators, 100)

        # Conversation indicators
        conv_indicators = sum([
            text.count("user:") + text.count("User:"),
            text.count("assistant:") + text.count("Assistant:"),
            text.count("Human:") + text.count("AI:"),
            text.count("system:") + text.count("System:"),
        ])
        scores["conversation"] = min(conv_indicators * 5, 100)

        # Config indicators
        config_indicators = sum([
            text.count("=") if re.search(r"^[A-Z_]+=", text, re.MULTILINE) else 0,
            text.count("true") + text.count("false") + text.count("null"),
            patterns.get("xml_tag", {}).get("count", 0),
        ])
        scores["config"] = min(config_indicators, 100)

        # Determine primary type
        total = sum(scores.values())
        if total == 0:
            return {"type": "unknown", "confidence": 0.0, "scores": scores}

        best_type = max(scores, key=scores.get)
        confidence = round(scores[best_type] / total, 2)

        return {
            "type": best_type,
            "confidence": confidence,
            "scores": {k: v for k, v in sorted(scores.items(), key=lambda x: -x[1]) if v > 0},
        }

    def _generate_recommendations(self, stats: Dict, patterns: Dict, classification: Dict) -> List[Dict]:
        """Generate optimization recommendations."""
        recommendations = []

        # Blank lines
        blank_pct = stats["blank_lines"] / max(stats["total_lines"], 1) * 100
        if blank_pct > 30:
            savings = round(blank_pct * 0.6)
            recommendations.append({
                "type": "high",
                "category": "whitespace",
                "message": f"High blank line ratio ({blank_pct:.0f}%)",
                "detail": f"Consider removing excessive blank lines. Estimated savings: ~{savings}% tokens.",
                "strategy": "balanced",
            })

        # Long lines
        if "long_line" in patterns:
            count = patterns["long_line"]["count"]
            recommendations.append({
                "type": "medium",
                "category": "truncation",
                "message": f"{count} lines exceed 200 characters",
                "detail": "Consider truncating long lines or splitting them.",
                "strategy": "aggressive",
            })

        # Duplicates
        if "repeated_line" in patterns:
            count = patterns["repeated_line"]["count"]
            recommendations.append({
                "type": "high",
                "category": "deduplication",
                "message": f"{count} duplicate lines detected",
                "detail": "Remove duplicate lines to save tokens.",
                "strategy": "balanced",
            })

        # ANSI codes
        if "ansi_escape" in patterns:
            count = patterns["ansi_escape"]["count"]
            recommendations.append({
                "type": "high",
                "category": "cleanup",
                "message": f"{count} ANSI escape sequences detected",
                "detail": "Remove terminal formatting codes that waste tokens.",
                "strategy": "conservative",
            })

        # Comments
        comment_count = patterns.get("markdown_header", {}).get("count", 0)
        if classification["type"] == "code" and comment_count > 5:
            recommendations.append({
                "type": "medium",
                "category": "comments",
                "message": f"{comment_count} comment/header lines in code content",
                "detail": "Consider removing non-essential comments for LLM context.",
                "strategy": "aggressive",
            })

        # URLs
        if "url" in patterns and patterns["url"]["count"] > 3:
            count = patterns["url"]["count"]
            recommendations.append({
                "type": "low",
                "category": "urls",
                "message": f"{count} URLs detected",
                "detail": "URLs consume many tokens. Consider shortening or extracting to references.",
                "strategy": "aggressive",
            })

        # Large content
        if stats["total_chars"] > 50000:
            recommendations.append({
                "type": "high",
                "category": "size",
                "message": f"Large content ({stats['total_chars']:,} chars)",
                "detail": "Consider splitting into smaller chunks or using aggressive compression.",
                "strategy": "aggressive",
            })

        # Log content
        if classification["type"] == "log":
            recommendations.append({
                "type": "high",
                "category": "log_optimization",
                "message": "Log output detected",
                "detail": "Logs often contain redundant timestamps, levels, and repeated patterns. Use aggressive compression.",
                "strategy": "aggressive",
            })

        if not recommendations:
            recommendations.append({
                "type": "info",
                "category": "general",
                "message": "Content looks well-optimized",
                "detail": "No major optimization opportunities detected. Consider conservative compression for minor savings.",
                "strategy": "conservative",
            })

        return recommendations

    def _analyze_redundancy(self, lines: List[str]) -> Dict:
        """Analyze content redundancy."""
        if not lines:
            return {"duplicate_lines": 0, "duplicate_pct": 0, "unique_lines": 0}

        seen = {}
        duplicates = 0
        for line in lines:
            stripped = line.strip()
            if stripped:
                seen[stripped] = seen.get(stripped, 0) + 1
                if seen[stripped] > 1:
                    duplicates += 1

        unique = sum(1 for v in seen.values() if v == 1)
        total = len(lines)

        return {
            "duplicate_lines": duplicates,
            "duplicate_pct": round(duplicates / max(total, 1) * 100, 1),
            "unique_lines": unique,
            "total_content_lines": sum(1 for l in lines if l.strip()),
        }

    def _analyze_structure(self, lines: List[str]) -> Dict:
        """Analyze content structure."""
        sections = 0
        has_code_blocks = False
        has_headers = False
        code_block_depth = 0

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                code_block_depth += 1
                has_code_blocks = True
            elif stripped.startswith("#"):
                sections += 1
                has_headers = True

        return {
            "sections": sections,
            "has_code_blocks": has_code_blocks,
            "has_headers": has_headers,
            "code_block_count": code_block_depth // 2,
        }
