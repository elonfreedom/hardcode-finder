"""检测器单元测试"""

import pytest
from hardcode_finder.detectors import StringDetector, NumberDetector, UrlDetector, ConfigDetector


class TestStringDetector:
    """字符串检测器测试"""

    def setup_method(self):
        self.detector = StringDetector()

    def test_detect_simple_string(self):
        line = 'message = "Hello World"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1
        assert findings[0].value == '"Hello World"'

    def test_detect_chinese_string(self):
        line = 'msg = "操作成功"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1
        assert findings[0].severity.value == "high"

    def test_skip_short_string(self):
        line = 'x = "ab"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 0

    def test_skip_import(self):
        line = 'import os from "path"'
        findings = self.detector.detect(line, 1, "test.js")
        assert len(findings) == 0

    def test_skip_comment(self):
        line = '# This is a comment'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 0


class TestNumberDetector:
    """数字检测器测试"""

    def setup_method(self):
        self.detector = NumberDetector()

    def test_detect_magic_number(self):
        line = "result = value * 3600"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1
        assert findings[0].value == "3600"

    def test_skip_common_numbers(self):
        line = "x = 1; y = 0; z = -1"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 0

    def test_skip_constant_definition(self):
        line = "MAX_SIZE = 100"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 0

    def test_detect_config_number(self):
        line = "timeout = 30"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1
        assert findings[0].finding_type.value == "config"


class TestUrlDetector:
    """URL 检测器测试"""

    def setup_method(self):
        self.detector = UrlDetector()

    def test_detect_url(self):
        line = 'API_URL = "https://api.example.com/v1/users"'
        findings = self.detector.detect(line, 1, "test.js")
        assert len(findings) == 1
        assert findings[0].severity.value == "high"

    def test_detect_api_path(self):
        line = 'endpoint = "/api/v1/users"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_detect_ip_address(self):
        line = 'host = "192.168.1.100"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_skip_localhost(self):
        line = 'url = "http://localhost:3000"'
        findings = self.detector.detect(line, 1, "test.js")
        assert len(findings) == 0


class TestConfigDetector:
    """配置检测器测试"""

    def setup_method(self):
        self.detector = ConfigDetector()

    def test_detect_timeout(self):
        line = "request_timeout = 30"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_detect_retry(self):
        line = "max_retries = 3"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_detect_page_size(self):
        line = "page_size = 20"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_detect_secret(self):
        line = 'secret_key = "my_secret_key_123"'
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 1
        assert findings[0].severity.value == "high"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
