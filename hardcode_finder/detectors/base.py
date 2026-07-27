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
