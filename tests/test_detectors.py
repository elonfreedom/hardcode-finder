"""检测器单元测试"""

import pytest
from hardcode_finder.detectors import StringDetector, NumberDetector, UrlDetector, ConfigDetector, LayoutDetector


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
        # 常量定义应该被跳过
        line = 'API_URL = "https://api.example.com/v1/users"'
        findings = self.detector.detect(line, 1, "test.js")
        assert len(findings) == 0

        # 非常量使用应该被检测
        line = 'url = "https://api.example.com/v1/users"'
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


class TestLayoutDetector:
    """布局检测器测试"""

    def setup_method(self):
        self.detector = LayoutDetector()

    # ── CSS ────────────────────────────────────────────────────

    def test_detect_css_margin(self):
        line = "  margin: 16px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "16"
        assert findings[0].finding_type.value == "layout"

    def test_detect_css_padding(self):
        line = "  padding: 12px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "12"

    def test_detect_css_border_radius(self):
        line = "  border-radius: 8px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "8"

    def test_detect_css_height(self):
        line = "  height: 48px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "48"

    def test_detect_css_width(self):
        line = "  width: 200px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "200"

    def test_detect_css_rem_unit(self):
        line = "  padding: 1.5rem;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "1.5"

    def test_detect_css_multiple_props(self):
        line = "  margin: 16px; padding: 8px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 2

    def test_skip_css_zero(self):
        line = "  margin: 0px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 0

    def test_skip_css_one(self):
        line = "  border-width: 1px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 0

    def test_detect_css_font_size(self):
        line = "  font-size: 14px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1

    def test_detect_css_gap(self):
        line = "  gap: 24px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1
        assert findings[0].value == "24"

    # ── SwiftUI ────────────────────────────────────────────────

    def test_detect_swiftui_padding(self):
        line = "    .padding(16)"
        findings = self.detector.detect(line, 1, "test.swift")
        assert len(findings) == 1
        assert findings[0].value == "16"

    def test_detect_swiftui_cornerRadius(self):
        line = "    .cornerRadius(12)"
        findings = self.detector.detect(line, 1, "test.swift")
        assert len(findings) == 1
        assert findings[0].value == "12"

    def test_detect_swiftui_frame(self):
        line = "    .frame(width: 200, height: 48)"
        findings = self.detector.detect(line, 1, "test.swift")
        assert len(findings) == 2

    # ── Flutter ────────────────────────────────────────────────

    def test_detect_flutter_edge_insets(self):
        line = "  padding: EdgeInsets.all(16)"
        findings = self.detector.detect(line, 1, "test.dart")
        assert len(findings) == 1
        assert findings[0].value == "16"

    def test_detect_flutter_border_radius(self):
        line = "  borderRadius: BorderRadius.circular(12)"
        findings = self.detector.detect(line, 1, "test.dart")
        assert len(findings) == 1
        assert findings[0].value == "12"

    # ── React Native ──────────────────────────────────────────

    def test_detect_rn_margin(self):
        line = "  marginTop: 16,"
        findings = self.detector.detect(line, 1, "test.tsx")
        assert len(findings) == 1
        assert findings[0].value == "16"

    def test_detect_rn_padding(self):
        line = "  paddingHorizontal: 12,"
        findings = self.detector.detect(line, 1, "test.tsx")
        assert len(findings) == 1

    def test_detect_rn_border_radius(self):
        line = "  borderRadius: 8,"
        findings = self.detector.detect(line, 1, "test.tsx")
        assert len(findings) == 1

    def test_detect_rn_font_size(self):
        line = "  fontSize: 14,"
        findings = self.detector.detect(line, 1, "test.tsx")
        assert len(findings) == 1

    # ── Android XML ────────────────────────────────────────────

    def test_detect_android_margin(self):
        line = '    android:layout_margin="16dp"'
        findings = self.detector.detect(line, 1, "test.xml")
        assert len(findings) == 1
        assert findings[0].value == "16"

    def test_detect_android_height(self):
        line = '    android:layout_height="48dp"'
        findings = self.detector.detect(line, 1, "test.xml")
        assert len(findings) == 1

    # ── 跳过规则 ───────────────────────────────────────────────

    def test_skip_comment(self):
        line = "// margin: 16px"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 0

    def test_skip_constant_definition(self):
        line = "MARGIN_LARGE = 24"
        findings = self.detector.detect(line, 1, "test.py")
        assert len(findings) == 0

    def test_skip_import(self):
        line = 'import margin from "styles"'
        findings = self.detector.detect(line, 1, "test.js")
        assert len(findings) == 0

    # ── 兜底：带单位的数字 ─────────────────────────────────────

    def test_detect_unit_number_fallback(self):
        line = "  offset: 12px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert len(findings) == 1

    # ── severity ───────────────────────────────────────────────

    def test_severity_is_medium(self):
        line = "  margin: 16px;"
        findings = self.detector.detect(line, 1, "test.css")
        assert all(f.severity.value == "medium" for f in findings)


class TestIgnoreLogs:
    """测试忽略日志功能"""

    def test_string_detector_ignore_logs(self):
        detector = StringDetector(ignore_logs=True)
        # 日志语句应该被忽略
        line = 'print("操作失败，请重试")'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 0

        # 非日志语句应该被检测
        line = 'message = "操作失败，请重试"'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_number_detector_ignore_logs(self):
        detector = NumberDetector(ignore_logs=True)
        # 日志语句应该被忽略
        line = 'console.log("timeout:", 3600)'
        findings = detector.detect(line, 1, "test.js")
        assert len(findings) == 0

        # 非日志语句应该被检测
        line = 'result = value * 3600'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_config_detector_ignore_logs(self):
        detector = ConfigDetector(ignore_logs=True)
        # 日志语句应该被忽略
        line = 'logger.info("timeout = 30")'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 0

        # 非日志语句应该被检测
        line = 'timeout = 30'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 1

    def test_ignore_logs_disabled_by_default(self):
        detector = StringDetector()
        # 默认不忽略日志
        line = 'print("操作失败")'
        findings = detector.detect(line, 1, "test.py")
        assert len(findings) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
