"""数字硬编码检测器"""

import re
from typing import Optional

from hardcode_finder.detectors.base import BaseDetector
from hardcode_finder.models import Finding, FindingType, Severity


class NumberDetector(BaseDetector):
    """检测数字硬编码（魔法数字）"""

    # 常见的可以接受的数字
    ACCEPTABLE_NUMBERS = {
        0, 1, 2, -1, 10, 100, 1000,
        0.0, 1.0, 0.5, 1.5, 2.0,
    }

    # 排除的上下文（这些关键字附近的数字通常是合法的）
    EXCLUDE_CONTEXTS = [
        r"index", r"offset", r"case\s+", r"return\s+-?[0-9]",
        r"\[[\d]+\]",  # 数组索引
        r"0x[0-9a-fA-F]+",  # 十六进制
        r"0b[01]+",  # 二进制
    ]

    # 数字字面量正则
    NUMBER_PATTERN = re.compile(
        r"\b(\d+\.?\d*(?:[eE][+-]?\d+)?[fFlLdD]?)\b"
    )

    # 配置相关的关键词
    CONFIG_KEYWORDS = [
        "timeout", "limit", "size", "max", "min", "interval",
        "delay", "retry", "count", "threshold", "capacity",
        "width", "height", "duration", "period", "rate",
    ]

    def __init__(self, check_config_context: bool = True, ignore_logs: bool = False):
        super().__init__(ignore_logs=ignore_logs)
        self.check_config_context = check_config_context

    def detect(
        self,
        line: str,
        line_number: int,
        file_path: str,
        context: Optional[dict] = None,
    ) -> list[Finding]:
        findings = []

        # 跳过注释行
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("#") or stripped.startswith("*"):
            return findings

        # 跳过常量定义行
        if self._is_constant_definition(line):
            return findings

        # 跳过日志语句（如果启用）
        if self.ignore_logs and self._is_log_statement(line):
            return findings

        # 跳过枚举值
        if re.match(r"^case\s+\d+:", stripped) or re.match(r"^case\s+\.", stripped):
            return findings

        # 跳过字符串内的数字（避免重复检测）
        if re.search(r"""['"`].*\d.*['"`]""", stripped):
            return findings

        for match in self.NUMBER_PATTERN.finditer(line):
            value_str = match.group()
            try:
                value = float(value_str.rstrip("fFlLdD"))
            except ValueError:
                continue

            # 排除常见可接受数字
            if value in self.ACCEPTABLE_NUMBERS:
                continue

            # 排除数组索引
            if f"[{value_str}]" in line:
                continue

            # 检查是否在配置上下文中
            is_config = self._is_config_context(line, match.start())
            if is_config:
                severity = Severity.MEDIUM
                finding_type = FindingType.CONFIG
                suggestion = self._config_suggestion(value_str)
            else:
                severity = Severity.LOW
                finding_type = FindingType.NUMBER
                suggestion = self._number_suggestion(value_str)

            findings.append(
                self._make_finding(
                    file_path=file_path,
                    line_number=line_number,
                    column=match.start(),
                    code_snippet=line,
                    finding_type=finding_type,
                    value=value_str,
                    severity=severity,
                    suggestion=suggestion,
                )
            )

        return findings

    def _is_config_context(self, line: str, position: int) -> bool:
        """检查数字是否在配置相关的上下文中"""
        if not self.check_config_context:
            return False

        # 获取数字前面的文本
        prefix = line[:position].lower()
        return any(keyword in prefix for keyword in self.CONFIG_KEYWORDS)

    def _config_suggestion(self, value: str) -> str:
        return (
            "建议提取为配置常量：\n"
            "  - 定义在配置文件中（.env, config.yaml 等）\n"
            "  - 或定义为命名常量，如：\n"
            f"    TIMEOUT_MS = {value}"
        )

    def _number_suggestion(self, value: str) -> str:
        return (
            "建议提取为命名常量：\n"
            f"  - 在文件顶部定义：MY_CONSTANT = {value}\n"
            "  - 常量名应说明数字的含义"
        )
