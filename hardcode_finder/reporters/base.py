"""报告器基类"""

from abc import ABC, abstractmethod

from hardcode_finder.models import ScanResult


class BaseReporter(ABC):
    """报告器基类"""

    @abstractmethod
    def report(self, result: ScanResult) -> str:
        """生成报告内容"""
        pass
