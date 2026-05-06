"""
TokenForge Core - Real-time Watcher
实时监控模块
"""

import sys
import time
from typing import Optional


class TokenWatcher:
    """
    Watch input source (stdin/clipboard) and auto-optimize token usage.
    """

    def __init__(self, engine, source: str = "stdin",
                 strategy: str = "balanced", interval: float = 1.0):
        self.engine = engine
        self.source = source
        self.strategy = strategy
        self.interval = interval
        self._running = False
        self._last_content = ""

    def start(self) -> None:
        """Start watching for new content."""
        self._running = True
        print("👁️  TokenForge Watcher started")
        print(f"   Source: {self.source}")
        print(f"   Strategy: {self.strategy}")
        print(f"   Interval: {self.interval}s")
        print("   Press Ctrl+C to stop")
        print()

        if self.source == "stdin":
            self._watch_stdin()
        elif self.source == "clipboard":
            self._watch_clipboard()

    def stop(self) -> None:
        """Stop watching."""
        self._running = False

    def _watch_stdin(self) -> None:
        """Watch stdin for new content."""
        try:
            while self._running:
                try:
                    line = sys.stdin.readline()
                    if not line:
                        break
                    self._last_content += line
                    # Process when we have substantial content
                    if len(self._last_content) > 100:
                        self._process_content(self._last_content)
                        self._last_content = ""
                except EOFError:
                    break
                except Exception:
                    time.sleep(self.interval)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()

    def _watch_clipboard(self) -> None:
        """Watch clipboard for changes (platform-dependent)."""
        print("⚠️  Clipboard watching requires pyperclip or xclip/xsel.")
        print("   Falling back to stdin mode.")
        self._watch_stdin()

    def _process_content(self, content: str) -> None:
        """Process content through compression pipeline."""
        if not content or not content.strip():
            return

        result = self.engine.compress(content, strategy=self.strategy)

        print(f"\n{'='*60}")
        print(f"📊 Compression Result ({self.strategy})")
        print(f"   Original:   {result['original_tokens']:,} tokens")
        print(f"   Compressed: {result['compressed_tokens']:,} tokens")
        print(f"   Saved:      {result['tokens_saved']:,} tokens ({result['reduction_pct']}%)")
        print(f"{'='*60}\n")
