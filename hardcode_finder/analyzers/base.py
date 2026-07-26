"""分析器基类"""

from abc import ABC, abstractmethod
from typing import Optional

from hardcode_finder.models import Finding


class BaseAnalyzer(ABC):
    """语言分析器基类"""

    @abstractmethod
    def analyze(self, content: str, file_path: str) -> list[Finding]:
        """分析文件内容，返回检测结果"""
        pass

    @abstractmethod
    def get_supported_extensions(self) -> list[str]:
        """返回支持的文件扩展名列表"""
        pass
