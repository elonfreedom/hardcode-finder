"""字符串硬编码检测器"""

import re
from typing import Optional

from hardcode_finder.detectors.base import BaseDetector
from hardcode_finder.models import Finding, FindingType, Severity


class StringDetector(BaseDetector):
    """检测字符串硬编码"""

    # 排除的模式
    EXCLUDE_PATTERNS = [
        r"^['\"]?[%sdf]['\"]?$",  # 单字符格式化占位符
        r"^['\"]?[0-9]+['\"]?$",  # 纯数字字符串
        r"^['\"]{2}$",  # 空字符串
        r"^['\"]\\[nrt]['\"]?$",  # 转义字符
    ]

    # 字符串字面量正则 (支持单引号、双引号、反引号)
    STRING_PATTERN = re.compile(
        r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`'
    )

    # 包含CJK字符
    CJK_PATTERN = re.compile(r"[一-鿿぀-ゟ゠-ヿ]")

    def __init__(self, min_length: int = 3, check_cjk: bool = True, ignore_logs: bool = False):
        super().__init__(ignore_logs=ignore_logs)
        self.min_length = min_length
        self.check_cjk = check_cjk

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

        # 跳过 import/require 语句
        if any(keyword in stripped for keyword in ["import ", "require(", "from "]):
            return findings

        # 跳过常量定义行
        if self._is_constant_definition(line):
            return findings

        # 跳过日志语句（如果启用）
        if self.ignore_logs and self._is_log_statement(line):
            return findings

        for match in self.STRING_PATTERN.finditer(line):
            value = match.group()
            # 去掉引号
            inner = value[1:-1] if len(value) > 1 else value

            # 过滤条件
            if len(inner) < self.min_length:
                continue

            if self._should_exclude(inner):
                continue

            # 检查是否包含 CJK 字符（提高严重级别）
            has_cjk = bool(self.CJK_PATTERN.search(inner))
            severity = Severity.HIGH if has_cjk else Severity.MEDIUM

            # 生成建议
            suggestion = self._generate_suggestion(inner, has_cjk)

            findings.append(
                self._make_finding(
                    file_path=file_path,
                    line_number=line_number,
                    column=match.start(),
                    code_snippet=line,
                    finding_type=FindingType.STRING,
                    value=value,
                    severity=severity,
                    suggestion=suggestion,
                )
            )

        return findings

    def _should_exclude(self, value: str) -> bool:
        """判断是否应该排除"""
        for pattern in self.EXCLUDE_PATTERNS:
            if re.match(pattern, value):
                return True
        return False

    def _generate_suggestion(self, value: str, has_cjk: bool) -> str:
        """生成修改建议"""
        if has_cjk:
            return (
                "建议提取到国际化资源文件：\n"
                "  - Android: res/values/strings.xml\n"
                "  - iOS: Localizable.strings\n"
                "  - Web: i18n/locale/*.json"
            )
        else:
            return (
                "建议提取为常量：\n"
                "  - 在文件顶部定义常量\n"
                "  - 或提取到配置文件/常量文件中"
            )
