"""配置值硬编码检测器"""

import re
from typing import Optional

from hardcode_finder.detectors.base import BaseDetector
from hardcode_finder.models import Finding, FindingType, Severity


class ConfigDetector(BaseDetector):
    """检测配置相关的硬编码值"""

    # 配置关键词及其期望的变量名模式
    CONFIG_PATTERNS = {
        # 超时相关
        r"timeout|超时": {
            "pattern": re.compile(r"(?:timeout|超时)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取超时配置：\n  - 环境变量：REQUEST_TIMEOUT=30\n  - 常量：TIMEOUT_SECONDS = {value}",
        },
        # 重试相关
        r"retry|retries|重试": {
            "pattern": re.compile(r"(?:retry|retries|重试)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取重试配置：\n  - 常量：MAX_RETRIES = {value}",
        },
        # 分页相关
        r"page.?size|per.?page|limit|分页": {
            "pattern": re.compile(r"(?:page.?size|per.?page|limit|分页)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取分页配置：\n  - 常量：PAGE_SIZE = {value}",
        },
        # 缓存相关
        r"cache|ttl|缓存": {
            "pattern": re.compile(r"(?:cache|ttl|缓存)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取缓存配置：\n  - 环境变量：CACHE_TTL=3600\n  - 常量：CACHE_TTL_SECONDS = {value}",
        },
        # 尺寸相关
        r"width|height|size|尺寸|大小": {
            "pattern": re.compile(r"(?:width|height|size|尺寸|大小)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取尺寸配置：\n  - 常量：MAX_WIDTH = {value}",
        },
        # 长度相关
        r"length|max.?len|长度": {
            "pattern": re.compile(r"(?:length|max.?len|长度)\s*[=:]\s*(\d+)", re.IGNORECASE),
            "suggestion": "建议提取长度配置：\n  - 常量：MAX_LENGTH = {value}",
        },
        # 密码/密钥长度
        r"password|secret|key|密码|密钥": {
            "pattern": re.compile(r"(?:password|secret|key|密码|密钥)\s*[=:]\s*['\"](.+?)['\"]", re.IGNORECASE),
            "suggestion": "⚠️ 安全警告：密码/密钥不应硬编码！\n  - 使用环境变量：SECRET_KEY=xxx\n  - 使用密钥管理服务",
        },
        # 邮箱
        r"email|邮箱": {
            "pattern": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
            "suggestion": "建议提取邮箱配置：\n  - 环境变量：ADMIN_EMAIL=admin@example.com\n  - 配置文件",
        },
    }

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

        # 已检测过的位置去重（避免同一值被多个模式重复匹配）
        seen_positions: set[int] = set()

        for keywords, config in self.CONFIG_PATTERNS.items():
            pattern = config["pattern"]
            suggestion_template = config["suggestion"]

            for match in pattern.finditer(line):
                # 获取匹配的值
                if match.groups():
                    value = match.group(1)
                    value_pos = match.start(1)
                else:
                    value = match.group()
                    value_pos = match.start()

                # 跳过已检测过的位置
                if value_pos in seen_positions:
                    continue
                seen_positions.add(value_pos)

                # 确定严重级别
                if "password" in keywords or "secret" in keywords or "密码" in keywords or "密钥" in keywords:
                    severity = Severity.HIGH
                else:
                    severity = Severity.MEDIUM

                # 格式化建议
                suggestion = suggestion_template.format(value=value)

                findings.append(
                    self._make_finding(
                        file_path=file_path,
                        line_number=line_number,
                        column=match.start(),
                        code_snippet=line,
                        finding_type=FindingType.CONFIG,
                        value=value,
                        severity=severity,
                        suggestion=suggestion,
                    )
                )

        return findings
