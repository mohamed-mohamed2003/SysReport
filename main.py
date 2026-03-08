#!/usr/bin/env python3
"""
main.py - SysReport CLI entry point

Usage:
    python main.py                  # Run report, print to terminal
    python main.py --save text      # Save as .txt file
    python main.py --save json      # Save as .json file
    python main.py --save both      # Save both formats
    python main.py --quiet          # Skip terminal output, just save
"""

import argparse
import sys

from collector import collect_all
from checks import run_checks, overall_status
from reporter import print_report, save_text_report, save_json_report


BANNER = """
  ____            ____                       _
 / ___|  _   _  |  _ \\  ___ _ __   ___  _ __| |_
 \\___ \\ | | | | | |_) |/ _ \\ '_ \\ / _ \\| '__| __|
  ___) || |_| | |  _ <|  __/ |_) | (_) | |  | |_
 |____/  \\__, | |_| \\_\\___|_.__/ \\___/|_|   \\__|
          |___/
  System Information & Health Reporter  |  v1.0.0
"""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="sysreport",
        description="SysReport — gather system info and flag health issues",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py
  python main.py --save text
  python main.py --save json
  python main.py --save both --output-dir my_reports
  python main.py --quiet --save json
        """,
    )
    parser.add_argument(
        "--save",
        choices=["text", "json", "both"],
        metavar="FORMAT",
        help="Save report to file: text, json, or both",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        metavar="DIR",
        help="Directory to save reports (default: ./reports)",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress terminal output (useful when saving to file)",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.quiet:
        print(BANNER)
        print("  Collecting system information...\n")

    # Collect
    report = collect_all()

    # Analyze
    flags = run_checks(report)
    status = overall_status(flags)

    # Output
    if not args.quiet:
        print_report(report, flags, status)

    if args.save in ("text", "both"):
        path = save_text_report(report, flags, status, output_dir=args.output_dir)
        print(f"  [✓] Text report saved: {path}")

    if args.save in ("json", "both"):
        path = save_json_report(report, flags, status, output_dir=args.output_dir)
        print(f"  [✓] JSON report saved: {path}")

    # Exit with code 1 if warnings exist (useful for monitoring scripts)
    if any(f.severity == "WARNING" for f in flags):
        sys.exit(1)


if __name__ == "__main__":
    main()
