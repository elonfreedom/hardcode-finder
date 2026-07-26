"""文本报告器 - 带颜色输出"""

from hardcode_finder.models import ScanResult, Severity
from hardcode_finder.reporters.base import BaseReporter


class TextReporter(BaseReporter):
    """文本格式报告器"""

    # ANSI 颜色代码
    COLORS = {
        "reset": "\033[0m",
        "red": "\033[91m",
        "yellow": "\033[93m",
        "green": "\033[92m",
        "cyan": "\033[96m",
        "bold": "\033[1m",
        "dim": "\033[2m",
    }

    SEVERITY_COLORS = {
        Severity.HIGH: "red",
        Severity.MEDIUM: "yellow",
        Severity.LOW: "green",
    }

    def __init__(self, use_colors: bool = True, show_suggestions: bool = True):
        self.use_colors = use_colors
        self.show_suggestions = show_suggestions

    def report(self, result: ScanResult) -> str:
        """生成文本报告"""
        lines = []

        # 标题
        lines.append(self._header("Hardcode Finder 扫描报告"))
        lines.append("")

        # 摘要
        summary = result.summary
        lines.append(self._section("扫描摘要"))
        lines.append(f"  扫描文件数: {summary['files_scanned']}")
        lines.append(f"  发现问题数: {summary['total']}")
        lines.append(f"    {self._severity_label(Severity.HIGH)}: {summary['by_severity']['high']}")
        lines.append(f"    {self._severity_label(Severity.MEDIUM)}: {summary['by_severity']['medium']}")
        lines.append(f"    {self._severity_label(Severity.LOW)}: {summary['by_severity']['low']}")
        lines.append("")

        # 按类型统计
        lines.append(self._section("按类型统计"))
        for type_name, count in summary["by_type"].items():
            if count > 0:
                lines.append(f"  {type_name}: {count}")
        lines.append("")

        # 详细发现
        if result.findings:
            lines.append(self._section("详细发现"))
            lines.append("")

            # 按文件分组
            findings_by_file = {}
            for finding in result.findings:
                if finding.file_path not in findings_by_file:
                    findings_by_file[finding.file_path] = []
                findings_by_file[finding.file_path].append(finding)

            for file_path, findings in findings_by_file.items():
                lines.append(self._file_header(file_path))
                for finding in sorted(findings, key=lambda f: f.line_number):
                    lines.append(self._format_finding(finding))
                    lines.append("")

        # 错误信息
        if result.errors:
            lines.append(self._section("错误"))
            for error in result.errors:
                lines.append(f"  {self._colorize('✗', 'red')} {error}")

        return "\n".join(lines)

    def _header(self, text: str) -> str:
        """格式化标题"""
        if self.use_colors:
            return f"{self.COLORS['bold']}{text}{self.COLORS['reset']}"
        return text

    def _section(self, text: str) -> str:
        """格式化章节标题"""
        if self.use_colors:
            return f"{self.COLORS['cyan']}━━ {text} ━━{self.COLORS['reset']}"
        return f"━━ {text} ━━"

    def _file_header(self, file_path: str) -> str:
        """格式化文件路径"""
        if self.use_colors:
            return f"  {self.COLORS['bold']}{file_path}{self.COLORS['reset']}"
        return f"  {file_path}"

    def _severity_label(self, severity: Severity) -> str:
        """格式化严重级别标签"""
        labels = {
            Severity.HIGH: "HIGH",
            Severity.MEDIUM: "MEDIUM",
            Severity.LOW: "LOW",
        }
        label = labels[severity]
        if self.use_colors:
            color = self.SEVERITY_COLORS[severity]
            return f"{self.COLORS[color]}{label}{self.COLORS['reset']}"
        return label

    def _format_finding(self, finding) -> str:
        """格式化单个发现"""
        lines = []

        # 行号和严重级别
        severity_label = self._severity_label(finding.severity)
        line_info = f"    Line {finding.line_number}: [{severity_label}] {finding.finding_type.value}"
        lines.append(line_info)

        # 代码片段
        if self.use_colors:
            lines.append(f"      {self.COLORS['dim']}{finding.code_snippet}{self.COLORS['reset']}")
        else:
            lines.append(f"      {finding.code_snippet}")

        # 硬编码值
        lines.append(f"      Value: {finding.value}")

        # 修改建议
        if self.show_suggestions and finding.suggestion:
            if self.use_colors:
                lines.append(f"      {self.COLORS['green']}Suggestion:{self.COLORS['reset']}")
            else:
                lines.append("      Suggestion:")
            for suggestion_line in finding.suggestion.split("\n"):
                lines.append(f"        {suggestion_line}")

        return "\n".join(lines)

    def _colorize(self, text: str, color: str) -> str:
        """给文本添加颜色"""
        if self.use_colors and color in self.COLORS:
            return f"{self.COLORS[color]}{text}{self.COLORS['reset']}"
        return text
