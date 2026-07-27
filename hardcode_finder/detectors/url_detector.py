"""URL/端点硬编码检测器"""

import re
from typing import Optional

from hardcode_finder.detectors.base import BaseDetector
from hardcode_finder.models import Finding, FindingType, Severity


class UrlDetector(BaseDetector):
    """检测 URL 和 API 端点硬编码"""

    # URL 正则模式
    URL_PATTERN = re.compile(
        r'"(?:https?|ftp)://[^\s"\'`<>]+|\'(?:https?|ftp)://[^\s"\'`<>]+|`(?:https?|ftp)://[^\s"\'`<>]+'
    )

    # API 路径模式
    API_PATH_PATTERN = re.compile(
        r'"/api/[^\s"\'`<>]*|\'/api/[^\s"\'`<>]*|`/api/[^\s"\'`<>]*'
    )

    # IP 地址模式
    IP_PATTERN = re.compile(
        r'"(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?|\'(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?|`(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?'
    )

    # 排除的 URL（常见的合法 URL）
    EXCLUDE_URLS = [
        "http://localhost",
        "http://127.0.0.1",
        "https://example.com",
        "http://example.com",
        "https://schemas.",
        "http://schemas.",
        "https://www.w3.org",
        "http://www.w3.org",
    ]

    def detect(
        self,
        line: str,
        line_number: int,
        file_path: str,
        context: Optional[dict] = None,
    ) -> list[Finding]:
        findings = []

        # 跳过注释行
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("#") or stripped.startswith("*"):
            return findings

        # 跳过常量定义行
        if self._is_constant_definition(line):
            return findings

        # 跳过日志语句（如果启用）
        if self.ignore_logs and self._is_log_statement(line):
            return findings

        # 检测完整 URL
        findings.extend(self._detect_pattern(
            self.URL_PATTERN, line, line_number, file_path, "URL"
        ))

        # 检测 API 路径
        findings.extend(self._detect_pattern(
            self.API_PATH_PATTERN, line, line_number, file_path, "API Path"
        ))

        # 检测 IP 地址
        findings.extend(self._detect_pattern(
            self.IP_PATTERN, line, line_number, file_path, "IP Address"
        ))

        return findings

    def _detect_pattern(
        self,
        pattern: re.Pattern,
        line: str,
        line_number: int,
        file_path: str,
        url_type: str,
    ) -> list[Finding]:
        findings = []

        for match in pattern.finditer(line):
            value = match.group()

            # 去掉前导引号
            if value and value[0] in "\"'`":
                inner_value = value[1:]
            else:
                inner_value = value

            # 排除常见合法 URL
            if self._should_exclude(inner_value):
                continue

            # 生成建议
            suggestion = self._generate_suggestion(inner_value, url_type)

            findings.append(
                self._make_finding(
                    file_path=file_path,
                    line_number=line_number,
                    column=match.start(),
                    code_snippet=line,
                    finding_type=FindingType.URL,
                    value=inner_value,
                    severity=Severity.HIGH,
                    suggestion=suggestion,
                )
            )

        return findings

    def _should_exclude(self, url: str) -> bool:
        """判断是否应该排除"""
        return any(exclude in url for exclude in self.EXCLUDE_URLS)

    def _generate_suggestion(self, url: str, url_type: str) -> str:
        """生成修改建议"""
        if url_type == "IP Address":
            return (
                "建议提取到配置文件：\n"
                "  - 环境变量：SERVER_HOST=192.168.1.100\n"
                "  - 配置文件：config.yaml 中的 host 字段"
            )
        elif "/api/" in url:
            return (
                "建议提取 API 端点：\n"
                "  - 定义 API 常量：API_USERS = '/api/v1/users'\n"
                "  - 或使用 API 客户端类统一管理"
            )
        else:
            return (
                "建议提取到环境变量或配置文件：\n"
                "  - 环境变量：API_BASE_URL=https://api.example.com\n"
                "  - 配置文件：config.yaml 中的 baseUrl 字段"
            )
