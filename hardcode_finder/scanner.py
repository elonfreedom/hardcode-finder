"""文件扫描器"""

import os
from pathlib import Path
from typing import Optional

from hardcode_finder.analyzers import GenericAnalyzer
from hardcode_finder.models import Finding, ScanResult


class Scanner:
    """文件扫描器"""

    # 默认忽略的目录
    DEFAULT_IGNORE_DIRS = {
        ".git",
        ".svn",
        ".hg",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        "venv",
        "env",
        ".env",
        "dist",
        "build",
        ".idea",
        ".vscode",
        "vendor",
        "Pods",
        ".gradle",
        ".cxx",
    }

    # 默认忽略的文件模式
    DEFAULT_IGNORE_FILES = {
        "*.min.js",
        "*.min.css",
        "*.map",
        "*.lock",
        "package-lock.json",
        "yarn.lock",
        "Podfile.lock",
        "Gemfile.lock",
    }

    def __init__(
        self,
        analyzer: Optional[GenericAnalyzer] = None,
        ignore_dirs: Optional[set[str]] = None,
        ignore_files: Optional[set[str]] = None,
        extensions: Optional[list[str]] = None,
    ):
        self.analyzer = analyzer or GenericAnalyzer()
        self.ignore_dirs = ignore_dirs or self.DEFAULT_IGNORE_DIRS
        self.ignore_files = ignore_files or self.DEFAULT_IGNORE_FILES
        self.extensions = extensions

    def scan(self, path: str) -> ScanResult:
        """扫描指定路径"""
        result = ScanResult()
        path_obj = Path(path).resolve()

        if not path_obj.exists():
            result.errors.append(f"路径不存在: {path}")
            return result

        if path_obj.is_file():
            # 扫描单个文件
            self._scan_file(path_obj, result)
        elif path_obj.is_dir():
            # 扫描目录
            self._scan_directory(path_obj, result)
        else:
            result.errors.append(f"不支持的路径类型: {path}")

        return result

    def _scan_directory(self, directory: Path, result: ScanResult) -> None:
        """递归扫描目录"""
        for root, dirs, files in os.walk(directory):
            # 过滤忽略的目录
            dirs[:] = [d for d in dirs if d not in self.ignore_dirs]

            for file in files:
                file_path = Path(root) / file

                # 检查文件扩展名
                if self.extensions and file_path.suffix not in self.extensions:
                    continue

                # 检查是否应该忽略
                if self._should_ignore_file(file):
                    continue

                # 扫描文件
                self._scan_file(file_path, result)

    def _scan_file(self, file_path: Path, result: ScanResult) -> None:
        """扫描单个文件"""
        # 检查扩展名是否支持
        ext = file_path.suffix.lower()
        supported_extensions = self.analyzer.get_supported_extensions()

        if ext not in supported_extensions:
            return

        try:
            # 读取文件内容
            content = file_path.read_text(encoding="utf-8", errors="ignore")

            # 分析文件
            findings = self.analyzer.analyze(content, str(file_path))
            result.findings.extend(findings)
            result.files_scanned += 1

        except Exception as e:
            result.errors.append(f"读取文件失败 {file_path}: {str(e)}")

    def _should_ignore_file(self, filename: str) -> bool:
        """检查文件是否应该被忽略"""
        for pattern in self.ignore_files:
            if pattern.startswith("*"):
                if filename.endswith(pattern[1:]):
                    return True
            elif filename == pattern:
                return True
        return False
