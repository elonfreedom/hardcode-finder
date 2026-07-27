"""通用分析器 - 使用正则表达式进行基础检测"""

from typing import Optional

from hardcode_finder.analyzers.base import BaseAnalyzer
from hardcode_finder.detectors import (
    StringDetector,
    NumberDetector,
    UrlDetector,
    ConfigDetector,
    LayoutDetector,
)
from hardcode_finder.models import Finding


class GenericAnalyzer(BaseAnalyzer):
    """通用分析器，支持多种编程语言"""

    # 支持的文件扩展名
    SUPPORTED_EXTENSIONS = [
        # Web
        ".js", ".jsx", ".ts", ".tsx", ".vue", ".html", ".css",
        # Python
        ".py",
        # Android
        ".java", ".kt", ".kts",
        # iOS
        ".swift", ".m", ".mm", ".h",
        # 其他
        ".go", ".rs", ".rb", ".php", ".c", ".cpp", ".cs",
    ]

    # 语言特定的注释前缀
    COMMENT_PREFIXES = {
        ".py": ["#", '"""', "'''"],
        ".js": ["//", "/*"],
        ".jsx": ["//", "/*"],
        ".ts": ["//", "/*"],
        ".tsx": ["//", "/*"],
        ".vue": ["//", "/*", "<!--"],
        ".html": ["<!--"],
        ".css": ["/*"],
        ".java": ["//", "/*"],
        ".kt": ["//", "/*"],
        ".kts": ["//", "/*"],
        ".swift": ["//", "/*"],
        ".m": ["//", "/*"],
        ".mm": ["//", "/*"],
        ".h": ["//", "/*"],
        ".go": ["//", "/*"],
        ".rs": ["//", "/*"],
        ".rb": ["#"],
        ".php": ["//", "#", "/*"],
        ".c": ["//", "/*"],
        ".cpp": ["//", "/*"],
        ".cs": ["//", "/*"],
    }

    def __init__(
        self,
        detect_strings: bool = True,
        detect_numbers: bool = True,
        detect_urls: bool = True,
        detect_configs: bool = True,
        detect_layouts: bool = True,
        ignore_logs: bool = False,
    ):
        self.detectors = []

        if detect_strings:
            self.detectors.append(StringDetector(ignore_logs=ignore_logs))
        if detect_numbers:
            self.detectors.append(NumberDetector(ignore_logs=ignore_logs))
        if detect_urls:
            self.detectors.append(UrlDetector(ignore_logs=ignore_logs))
        if detect_configs:
            self.detectors.append(ConfigDetector(ignore_logs=ignore_logs))
        if detect_layouts:
            self.detectors.append(LayoutDetector(ignore_logs=ignore_logs))

    def analyze(self, content: str, file_path: str) -> list[Finding]:
        """分析文件内容"""
        findings = []
        lines = content.split("\n")
        ext = self._get_extension(file_path)
        comment_prefixes = self.COMMENT_PREFIXES.get(ext, ["//", "#", "/*"])

        in_block_comment = False

        for line_num, line in enumerate(lines, start=1):
            stripped = line.strip()

            # 处理块注释
            if in_block_comment:
                if "*/" in stripped:
                    in_block_comment = False
                continue

            if "/*" in stripped and "*/" not in stripped:
                in_block_comment = True
                continue

            # 跳过空行和纯注释行
            if not stripped:
                continue

            if any(stripped.startswith(prefix) for prefix in comment_prefixes):
                continue

            # 运行所有检测器
            for detector in self.detectors:
                try:
                    detector_findings = detector.detect(
                        line=content.split("\n")[line_num - 1],
                        line_number=line_num,
                        file_path=file_path,
                    )
                    findings.extend(detector_findings)
                except Exception as e:
                    # 忽略单行解析错误，继续处理
                    pass

        return findings

    def get_supported_extensions(self) -> list[str]:
        """返回支持的文件扩展名"""
        return self.SUPPORTED_EXTENSIONS

    @staticmethod
    def _get_extension(file_path: str) -> str:
        """获取文件扩展名"""
        if "." in file_path:
            return "." + file_path.rsplit(".", 1)[-1].lower()
        return ""
