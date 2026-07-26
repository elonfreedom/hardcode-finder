"""CSV 报告器"""

import csv
import io

from hardcode_finder.models import ScanResult
from hardcode_finder.reporters.base import BaseReporter


class CsvReporter(BaseReporter):
    """CSV 格式报告器"""

    HEADERS = [
        "file_path",
        "line_number",
        "finding_type",
        "severity",
        "value",
        "suggestion",
    ]

    def report(self, result: ScanResult) -> str:
        """生成 CSV 报告"""
        output = io.StringIO()
        writer = csv.writer(output)

        # 写入表头
        writer.writerow(self.HEADERS)

        # 写入数据行
        for finding in result.findings:
            writer.writerow([
                finding.file_path,
                finding.line_number,
                finding.finding_type.value,
                finding.severity.value,
                finding.value,
                finding.suggestion.replace("\n", " | "),
            ])

        return output.getvalue()
