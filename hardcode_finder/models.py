"""数据模型定义"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class FindingType(str, Enum):
    """硬编码类型"""
    STRING = "string"
    NUMBER = "number"
    URL = "url"
    CONFIG = "config"
    LAYOUT = "layout"


class Severity(str, Enum):
    """严重级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class Finding:
    """检测结果"""
    file_path: str
    line_number: int
    column: int
    code_snippet: str
    finding_type: FindingType
    value: str
    severity: Severity
    suggestion: str

    def to_dict(self) -> dict:
        return {
            "file_path": self.file_path,
            "line_number": self.line_number,
            "column": self.column,
            "code_snippet": self.code_snippet,
            "finding_type": self.finding_type.value,
            "value": self.value,
            "severity": self.severity.value,
            "suggestion": self.suggestion,
        }


@dataclass
class ScanResult:
    """扫描结果"""
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def summary(self) -> dict:
        severity_counts = {s.value: 0 for s in Severity}
        type_counts = {t.value: 0 for t in FindingType}

        for f in self.findings:
            severity_counts[f.severity.value] += 1
            type_counts[f.finding_type.value] += 1

        return {
            "total": len(self.findings),
            "files_scanned": self.files_scanned,
            "by_severity": severity_counts,
            "by_type": type_counts,
        }
