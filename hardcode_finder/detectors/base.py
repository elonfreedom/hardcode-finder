"""检测器基类"""

from abc import ABC, abstractmethod
from typing import Optional

from hardcode_finder.models import Finding, FindingType, Severity


class BaseDetector(ABC):
    """检测器基类"""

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
