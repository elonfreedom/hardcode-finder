"""JSON 报告器"""

import json
from typing import Any

from hardcode_finder.models import ScanResult
from hardcode_finder.reporters.base import BaseReporter


class JsonReporter(BaseReporter):
    """JSON 格式报告器"""

    def __init__(self, indent: int = 2, ensure_ascii: bool = False):
        self.indent = indent
        self.ensure_ascii = ensure_ascii

    def report(self, result: ScanResult) -> str:
        """生成 JSON 报告"""
        data = {
            "summary": result.summary,
            "findings": [f.to_dict() for f in result.findings],
            "errors": result.errors,
        }

        return json.dumps(
            data,
            indent=self.indent,
            ensure_ascii=self.ensure_ascii,
            default=str,
        )
