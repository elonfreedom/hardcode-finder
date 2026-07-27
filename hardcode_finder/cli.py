"""CLI 命令行入口"""

import argparse
import sys
from pathlib import Path

from hardcode_finder import __version__
from hardcode_finder.analyzers import GenericAnalyzer
from hardcode_finder.reporters import TextReporter, JsonReporter, CsvReporter
from hardcode_finder.scanner import Scanner


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="hardcode-finder",
        description="检测代码中的硬编码值",
        epilog="示例:\n"
               "  hardcode-finder /path/to/project\n"
               "  hardcode-finder --format json /path/to/project > report.json\n"
               "  hardcode-finder --ext py,js /path/to/project\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="要扫描的文件或目录路径 (默认: 当前目录)",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-e", "--ext",
        type=str,
        help="指定要扫描的文件扩展名，用逗号分隔 (例如: py,js,swift)",
    )

    parser.add_argument(
        "-t", "--type",
        type=str,
        choices=["string", "number", "url", "config", "layout"],
        nargs="+",
        help="指定要检测的硬编码类型",
    )

    parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["text", "json", "csv"],
        default="text",
        help="输出格式 (默认: text)",
    )

    parser.add_argument(
        "-i", "--ignore",
        type=str,
        help="额外要忽略的目录，用逗号分隔",
    )

    parser.add_argument(
        "--min-severity",
        type=str,
        choices=["low", "medium", "high"],
        default="low",
        help="最低严重级别过滤 (默认: low)",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出",
    )

    parser.add_argument(
        "--no-suggestions",
        action="store_true",
        help="不显示修改建议",
    )

    parser.add_argument(
        "--ignore-logs",
        action="store_true",
        help="忽略日志语句中的硬编码 (print, console.log, logger 等)",
    )

    return parser


def main(args: list[str] = None) -> int:
    """主函数"""
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    # 解析扩展名
    extensions = None
    if parsed_args.ext:
        extensions = [
            f".{ext.strip()}" if not ext.startswith(".") else ext.strip()
            for ext in parsed_args.ext.split(",")
        ]

    # 解析忽略目录
    ignore_dirs = None
    if parsed_args.ignore:
        ignore_dirs = set(parsed_args.ignore.split(","))

    # 确定要启用的检测器
    detect_strings = True
    detect_numbers = True
    detect_urls = True
    detect_configs = True
    detect_layouts = True

    if parsed_args.type:
        detect_strings = "string" in parsed_args.type
        detect_numbers = "number" in parsed_args.type
        detect_urls = "url" in parsed_args.type
        detect_configs = "config" in parsed_args.type
        detect_layouts = "layout" in parsed_args.type

    # 创建分析器
    analyzer = GenericAnalyzer(
        detect_strings=detect_strings,
        detect_numbers=detect_numbers,
        detect_urls=detect_urls,
        detect_configs=detect_configs,
        detect_layouts=detect_layouts,
        ignore_logs=parsed_args.ignore_logs,
    )

    # 创建扫描器
    scanner = Scanner(
        analyzer=analyzer,
        ignore_dirs=ignore_dirs,
        extensions=extensions,
    )

    # 执行扫描
    result = scanner.scan(parsed_args.path)

    # 过滤严重级别
    severity_order = {"low": 0, "medium": 1, "high": 2}
    min_severity = severity_order[parsed_args.min_severity]
    result.findings = [
        f for f in result.findings
        if severity_order[f.severity.value] >= min_severity
    ]

    # 创建报告器
    if parsed_args.format == "json":
        reporter = JsonReporter()
    elif parsed_args.format == "csv":
        reporter = CsvReporter()
    else:
        reporter = TextReporter(
            use_colors=not parsed_args.no_color,
            show_suggestions=not parsed_args.no_suggestions,
        )

    # 输出报告
    report = reporter.report(result)
    print(report)

    # 返回码：有高严重级别问题时返回 1
    if any(f.severity.value == "high" for f in result.findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
