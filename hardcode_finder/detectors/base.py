"""检测器基类"""

import re
from abc import ABC, abstractmethod
from typing import Optional

from hardcode_finder.models import Finding, FindingType, Severity


class BaseDetector(ABC):
    """检测器基类"""

    # 常量定义模式（大写变量名 = 值 或 const/var/let/val 大写变量名 = 值）
    CONSTANT_PATTERNS = [
        re.compile(r"^[A-Z_][A-Z0-9_]*\s*[:=]"),  # Python/JS: CONSTANT = value
        re.compile(r"^const\s+[A-Z_][A-Z0-9_]*\s*="),  # JS/TS: const CONSTANT = value
        re.compile(r"^var\s+[A-Z_][A-Z0-9_]*\s*="),  # Go/JS: var CONSTANT = value
        re.compile(r"^let\s+[A-Z_][A-Z0-9_]*\s*="),  # Rust/Swift: let CONSTANT = value
        re.compile(r"^val\s+[A-Z_][A-Z0-9_]*\s*="),  # Kotlin: val CONSTANT = value
        re.compile(r"^static\s+(?:final\s+)?[A-Z_][A-Z0-9_]*\s*="),  # Java: static final CONSTANT = value
    ]

    # 日志语句关键字
    LOG_KEYWORDS = [
        # Python
        r"\bprint\s*\(",
        r"\blogging\.",
        r"\blogger\.",
        r"\blog\.",
        # JavaScript/TypeScript
        r"\bconsole\.\s*(log|warn|error|info|debug)\s*\(",
        # Java/Kotlin
        r"\bLog\.\s*[diwev]\s*\(",
        r"\bprintln\s*\(",
        r"\bSystem\.out\.print",
        # Swift
        r"\bNSLog\s*\(",
        r"\bos_log\s*\(",
        # Go
        r"\blog\.\s*(Printf|Println|Print)\s*\(",
        r"\bfmt\.\s*(Printf|Println|Print)\s*\(",
        # 通用日志方法
        r"\.(debug|info|warn|error|warning|trace)\s*\(",
        r"\b(LOG|LOGGER|log|logger)\s*\.",
    ]

    def __init__(self, ignore_logs: bool = False):
        self.ignore_logs = ignore_logs

    @abstractmethod
    def detect(
        self,
        line: str,
        line_number: int,
        file_path: str,
        context: Optional[dict] = None,
    ) -> list[Finding]:
        """检测一行代码中的硬编码"""
        pass

    def _is_constant_definition(self, line: str) -> bool:
        """检查是否为常量定义行"""
        stripped = line.strip()
        for pattern in self.CONSTANT_PATTERNS:
            if pattern.match(stripped):
                return True
        return False

    def _is_log_statement(self, line: str) -> bool:
        """检查是否为日志语句"""
        stripped = line.strip()
        for keyword in self.LOG_KEYWORDS:
            if re.search(keyword, stripped, re.IGNORECASE):
                return True
        return False

    @staticmethod
    def _make_finding(
        file_path: str,
        line_number: int,
        column: int,
        code_snippet: str,
        finding_type: FindingType,
        value: str,
        severity: Severity,
        suggestion: str,
    ) -> Finding:
        """创建 Finding 对象"""
        return Finding(
            file_path=file_path,
            line_number=line_number,
            column=column,
            code_snippet=code_snippet.strip(),
            finding_type=finding_type,
            value=value,
            severity=severity,
            suggestion=suggestion,
        )
