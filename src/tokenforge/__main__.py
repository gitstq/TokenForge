#!/usr/bin/env python3
"""
TokenForge CLI - Main entry point
轻量级LLM Token智能优化引擎CLI工具入口
"""

import sys
import os
import argparse
import json
import signal
from pathlib import Path

# Add src to path for development
sys.path.insert(0, str(Path(__file__).parent.parent))

from tokenforge import __version__
from tokenforge.core.engine import TokenForgeEngine
from tokenforge.core.config import ConfigManager
from tokenforge.reporters.console import ConsoleReporter
from tokenforge.reporters.json_reporter import JSONReporter
from tokenforge.reporters.markdown_reporter import MarkdownReporter


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="tokenforge",
        description="⚡ TokenForge - Lightweight LLM Token Intelligent Optimization Engine CLI\n"
                    "轻量级LLM Token智能优化引擎CLI工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze token usage of a command output
  tokenforge analyze -f output.txt

  # Compress command output for LLM context
  tokenforge compress -f output.txt -o compressed.txt

  # Analyze with custom rules
  tokenforge analyze -f output.txt --rules ./rules/custom.yaml

  # Show token usage dashboard
  tokenforge dashboard

  # Estimate token cost for text
  tokenforge estimate -f code.py --model gpt-4

  # Compare compression strategies
  tokenforge benchmark -f large_output.txt

  # Export report in JSON format
  tokenforge analyze -f output.txt --format json -o report.json
        """
    )

    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="🔍 Analyze token usage and optimization opportunities",
        description="Analyze text content for token usage patterns and optimization opportunities."
    )
    analyze_parser.add_argument("-f", "--file", type=str, help="Input file path")
    analyze_parser.add_argument("-t", "--text", type=str, help="Input text string")
    analyze_parser.add_argument("--rules", type=str, help="Custom rules YAML file path")
    analyze_parser.add_argument("--format", type=str, choices=["console", "json", "markdown"],
                                default="console", help="Output format (default: console)")
    analyze_parser.add_argument("-o", "--output", type=str, help="Output file path")
    analyze_parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    analyze_parser.add_argument("--model", type=str, default="gpt-4",
                                help="Target LLM model for token estimation")

    # Compress command
    compress_parser = subparsers.add_parser(
        "compress",
        help="🗜️ Compress text for LLM context optimization",
        description="Compress text content to reduce token usage while preserving key information."
    )
    compress_parser.add_argument("-f", "--file", type=str, help="Input file path")
    compress_parser.add_argument("-t", "--text", type=str, help="Input text string")
    compress_parser.add_argument("-o", "--output", type=str, help="Output file path")
    compress_parser.add_argument("--strategy", type=str,
                                 choices=["aggressive", "balanced", "conservative"],
                                 default="balanced", help="Compression strategy")
    compress_parser.add_argument("--rules", type=str, help="Custom rules YAML file path")
    compress_parser.add_argument("--preserve-patterns", type=str, nargs="*",
                                 help="Regex patterns to preserve during compression")
    compress_parser.add_argument("--max-tokens", type=int, help="Maximum target token count")
    compress_parser.add_argument("--model", type=str, default="gpt-4",
                                 help="Target LLM model for token estimation")

    # Estimate command
    estimate_parser = subparsers.add_parser(
        "estimate",
        help="💰 Estimate token cost for text content",
        description="Estimate token count and cost for given text across different LLM models."
    )
    estimate_parser.add_argument("-f", "--file", type=str, help="Input file path")
    estimate_parser.add_argument("-t", "--text", type=str, help="Input text string")
    estimate_parser.add_argument("--model", type=str, default="gpt-4",
                                 help="Target LLM model")
    estimate_parser.add_argument("--all-models", action="store_true",
                                 help="Show estimates for all supported models")
    estimate_parser.add_argument("--format", type=str, choices=["console", "json"],
                                 default="console", help="Output format")

    # Dashboard command
    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="📊 Show token usage statistics dashboard",
        description="Display token usage statistics and trends from historical data."
    )
    dashboard_parser.add_argument("--days", type=int, default=7,
                                  help="Number of days to show (default: 7)")
    dashboard_parser.add_argument("--format", type=str, choices=["console", "json"],
                                  default="console", help="Output format")

    # Benchmark command
    benchmark_parser = subparsers.add_parser(
        "benchmark",
        help="🏁 Benchmark compression strategies",
        description="Compare different compression strategies on given input."
    )
    benchmark_parser.add_argument("-f", "--file", type=str, help="Input file path")
    benchmark_parser.add_argument("-t", "--text", type=str, help="Input text string")
    benchmark_parser.add_argument("--format", type=str, choices=["console", "json"],
                                  default="console", help="Output format")

    # Config command
    config_parser = subparsers.add_parser(
        "config",
        help="⚙️ Manage TokenForge configuration",
        description="View and manage TokenForge configuration."
    )
    config_parser.add_argument("action", choices=["show", "reset", "path"],
                               help="Configuration action")
    config_parser.add_argument("--set", type=str, nargs=2, metavar=("KEY", "VALUE"),
                               help="Set configuration value")

    # Watch command
    watch_parser = subparsers.add_parser(
        "watch",
        help="👁️ Watch and optimize token usage in real-time",
        description="Monitor clipboard or stdin for text and auto-optimize token usage."
    )
    watch_parser.add_argument("--source", type=str, choices=["clipboard", "stdin"],
                              default="stdin", help="Input source to watch")
    watch_parser.add_argument("--strategy", type=str,
                              choices=["aggressive", "balanced", "conservative"],
                              default="balanced", help="Compression strategy")
    watch_parser.add_argument("--interval", type=float, default=1.0,
                              help="Check interval in seconds")

    return parser


def get_input_content(args) -> str:
    """Get input content from file, text argument, or stdin."""
    if hasattr(args, "file") and args.file:
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    elif hasattr(args, "text") and args.text:
        return args.text
    else:
        # Read from stdin
        if not sys.stdin.isatty():
            return sys.stdin.read()
        else:
            print("Error: No input provided. Use -f/--file, -t/--text, or pipe input.", file=sys.stderr)
            sys.exit(1)


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Handle SIGINT gracefully
    def signal_handler(sig, frame):
        print("\n\n👋 TokenForge interrupted. Goodbye!")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    # Initialize engine
    config = ConfigManager()
    engine = TokenForgeEngine(config)

    try:
        if args.command == "analyze":
            content = get_input_content(args)
            rules = args.rules if hasattr(args, "rules") else None
            result = engine.analyze(content, rules_path=rules, model=args.model)

            if args.format == "console":
                reporter = ConsoleReporter(verbose=args.verbose)
                reporter.report_analysis(result)
            elif args.format == "json":
                reporter = JSONReporter()
                output = reporter.report_analysis(result)
                if args.output:
                    with open(args.output, "w", encoding="utf-8") as f:
                        f.write(output)
                else:
                    print(output)
            elif args.format == "markdown":
                reporter = MarkdownReporter()
                output = reporter.report_analysis(result)
                if args.output:
                    with open(args.output, "w", encoding="utf-8") as f:
                        f.write(output)
                else:
                    print(output)

        elif args.command == "compress":
            content = get_input_content(args)
            rules = args.rules if hasattr(args, "rules") else None
            result = engine.compress(
                content,
                strategy=args.strategy,
                rules_path=rules,
                preserve_patterns=args.preserve_patterns,
                max_tokens=args.max_tokens,
                model=args.model
            )

            if args.output:
                with open(args.output, "w", encoding="utf-8") as f:
                    f.write(result["compressed"])
                print(f"✅ Compressed output saved to: {args.output}")
            else:
                print(result["compressed"])

            # Print stats to stderr
            print(f"\n📊 Compression Stats:", file=sys.stderr)
            print(f"   Original tokens:  {result['original_tokens']:,}", file=sys.stderr)
            print(f"   Compressed tokens: {result['compressed_tokens']:,}", file=sys.stderr)
            print(f"   Reduction: {result['reduction_pct']:.1f}%", file=sys.stderr)
            print(f"   Strategy: {result['strategy']}", file=sys.stderr)

        elif args.command == "estimate":
            content = get_input_content(args)
            if args.all_models:
                result = engine.estimate_all_models(content)
            else:
                result = engine.estimate(content, model=args.model)

            if args.format == "json":
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                reporter = ConsoleReporter()
                reporter.report_estimate(result)

        elif args.command == "dashboard":
            result = engine.get_dashboard(args.days)
            if args.format == "json":
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                reporter = ConsoleReporter()
                reporter.report_dashboard(result)

        elif args.command == "benchmark":
            content = get_input_content(args)
            result = engine.benchmark(content)
            if args.format == "json":
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                reporter = ConsoleReporter()
                reporter.report_benchmark(result)

        elif args.command == "config":
            if args.action == "show":
                config_data = config.show()
                print(json.dumps(config_data, indent=2, ensure_ascii=False))
            elif args.action == "path":
                print(f"Config path: {config.config_path}")
            elif args.action == "reset":
                config.reset()
                print("✅ Configuration reset to defaults.")

        elif args.command == "watch":
            from tokenforge.core.watcher import TokenWatcher
            watcher = TokenWatcher(
                engine=engine,
                source=args.source,
                strategy=args.strategy,
                interval=args.interval
            )
            watcher.start()

    except FileNotFoundError as e:
        print(f"❌ File not found: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n👋 TokenForge interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        if os.environ.get("TOKENFORGE_DEBUG"):
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
