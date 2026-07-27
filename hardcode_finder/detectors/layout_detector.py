"""布局/样式硬编码检测器 - 检测 margin、padding、圆角、高度等 UI 常量"""

import re
from typing import Optional

from hardcode_finder.detectors.base import BaseDetector
from hardcode_finder.models import Finding, FindingType, Severity


class LayoutDetector(BaseDetector):
    """检测 UI 布局相关的硬编码值

    支持的场景:
    - CSS/SwiftUI/Flutter/React Native/Android 等框架中的
      margin, padding, border-radius, width, height, font-size, gap, inset 等
    - 像素值 (px), dp, pt, rem, em, rpx 等单位
    """

    # ── CSS 属性关键字（冒号后面跟数值） ──────────────────────────
    CSS_PROPS = [
        # 间距
        "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
        "padding", "padding-top", "padding-right", "padding-bottom", "padding-left",
        # 圆角
        "border-radius",
        "border-top-left-radius", "border-top-right-radius",
        "border-bottom-left-radius", "border-bottom-right-radius",
        # 尺寸
        "width", "height", "min-width", "min-height", "max-width", "max-height",
        # 间距
        "gap", "row-gap", "column-gap", "grid-gap",
        # 定位 / inset
        "top", "right", "bottom", "left",
        # 字体
        "font-size", "line-height", "letter-spacing",
        # 边框
        "border-width", "border-top-width", "border-right-width",
        "border-bottom-width", "border-left-width",
        # 阴影 / 偏移
        "box-shadow",
    ]

    # CSS 属性模式:  前面不能紧跟字母（防止 marginTop 中的 top 被误匹配）
    _css_prop_alternation = "|".join(re.escape(p) for p in CSS_PROPS)
    CSS_PATTERN = re.compile(
        rf"(?<![a-zA-Z])(?:{_css_prop_alternation})\s*:\s*(-?\d+(?:\.\d+)?)(px|rem|em|rpx|vw|vh|pt|dp|%|vmin|vmax)?",
        re.IGNORECASE,
    )

    # ── SwiftUI 修饰符 ─────────────────────────────────────────
    SWIFTUI_PATTERN = re.compile(
        r"\.(padding|frame|cornerRadius|border|offset|font)\s*\("
        r"[^)]*?(\d+(?:\.\d+)?)",
        re.IGNORECASE,
    )

    # ── Flutter / Dart ─────────────────────────────────────────
    FLUTTER_PATTERN = re.compile(
        r"(?:EdgeInsets\.(?:all|symmetric|only|fromLTRB)|"
        r"BorderRadius\.(?:circular|all)|"
        r"SizedBox|Radius\.circular)\s*\(\s*(\d+(?:\.\d+)?)",
        re.IGNORECASE,
    )

    # ── React Native StyleSheet ────────────────────────────────
    RN_PROPS = [
        "margin", "marginTop", "marginRight", "marginBottom", "marginLeft",
        "marginHorizontal", "marginVertical",
        "padding", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft",
        "paddingHorizontal", "paddingVertical",
        "borderRadius", "borderTopLeftRadius", "borderTopRightRadius",
        "borderBottomLeftRadius", "borderBottomRightRadius",
        "width", "height", "minWidth", "minHeight", "maxWidth", "maxHeight",
        "top", "right", "bottom", "left",
        "fontSize", "lineHeight", "letterSpacing",
        "gap", "rowGap", "columnGap",
    ]

    _rn_prop_alternation = "|".join(re.escape(p) for p in RN_PROPS)
    RN_PATTERN = re.compile(
        rf"(?<![a-zA-Z])(?:{_rn_prop_alternation})\s*:\s*(\d+(?:\.\d+)?)",
    )

    # ── Android XML 属性 ───────────────────────────────────────
    ANDROID_PATTERN = re.compile(
        r'android:layout_(?:margin\w*|width|height|padding\w*)\s*=\s*"(\d+(?:\.\d+)?)(dp|sp|px|dip)?"',
        re.IGNORECASE,
    )

    # ── 通用数字 + 布局单位（兜底） ──────────────────────────────
    UNIT_PATTERN = re.compile(
        r"(\d+(?:\.\d+)?)\s*(px|rem|em|rpx|vw|vh|pt|dp|sp|dip)\b",
        re.IGNORECASE,
    )

    # 可接受的小数值（常用于 0-1 之间的比例或倍数）
    ACCEPTABLE_VALUES = {0, 0.0, 1, 1.0, 2, 2.0}

    # 常量定义行应跳过
    CONST_LINE_PATTERN = re.compile(
        r"^(?:const|final|static\s+const|var|let|readonly\s+)?\s*"
        r"[A-Z_][A-Z0-9_]*\s*[:=]",
    )

    def detect(
        self,
        line: str,
        line_number: int,
        file_path: str,
        context: Optional[dict] = None,
    ) -> list[Finding]:
        findings: list[Finding] = []
        stripped = line.strip()

        # 跳过注释
        if stripped.startswith("//") or stripped.startswith("#") or stripped.startswith("*"):
            return findings

        # 跳过常量定义行
        if self.CONST_LINE_PATTERN.match(stripped):
            return findings

        # 跳过 import / require
        if re.match(r"^(import|from|require|@import)", stripped):
            return findings

        # 已检测过的数值位置去重（同一行同一数值只报一次）
        seen_value_positions: set[int] = set()

        # 1) CSS 属性模式
        for m in self.CSS_PATTERN.finditer(line):
            val_pos = m.start(1)  # 数字捕获组的起始位置
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(1)
            if self._is_acceptable(value_str):
                continue
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(m.group(0)),
            ))

        # 2) SwiftUI 修饰符
        for m in self.SWIFTUI_PATTERN.finditer(line):
            val_pos = m.start(2)
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(2)
            if self._is_acceptable(value_str):
                continue
            modifier = m.group(1)
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(modifier),
            ))

        # 3) Flutter / Dart
        for m in self.FLUTTER_PATTERN.finditer(line):
            val_pos = m.start(1)
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(1)
            if self._is_acceptable(value_str):
                continue
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(m.group(0)),
            ))

        # 4) React Native
        for m in self.RN_PATTERN.finditer(line):
            val_pos = m.start(1)
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(1)
            if self._is_acceptable(value_str):
                continue
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(m.group(0)),
            ))

        # 5) Android XML
        for m in self.ANDROID_PATTERN.finditer(line):
            val_pos = m.start(1)
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(1)
            if self._is_acceptable(value_str):
                continue
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(m.group(0)),
            ))

        # 6) 兜底：带布局单位的裸数字（仅在有明确单位时）
        for m in self.UNIT_PATTERN.finditer(line):
            val_pos = m.start(1)
            if val_pos in seen_value_positions:
                continue
            seen_value_positions.add(val_pos)
            value_str = m.group(1)
            if self._is_acceptable(value_str):
                continue
            findings.append(self._make_layout_finding(
                file_path, line_number, val_pos, line, value_str,
                self._guess_category(m.group(2)),
            ))

        return findings

    # ── helper ──────────────────────────────────────────────────

    @staticmethod
    def _is_acceptable(value_str: str) -> bool:
        """判断数值是否可接受（0、1 等常见值）"""
        try:
            v = float(value_str)
            return v in LayoutDetector.ACCEPTABLE_VALUES
        except ValueError:
            return False

    @staticmethod
    def _guess_category(context: str) -> str:
        """根据上下文猜测布局类别"""
        ctx = context.lower()
        if "margin" in ctx:
            return "margin"
        if "padding" in ctx:
            return "padding"
        if "radius" in ctx or "corner" in ctx:
            return "border-radius"
        if "width" in ctx:
            return "width"
        if "height" in ctx:
            return "height"
        if "font" in ctx or "fontsize" in ctx:
            return "font-size"
        if "gap" in ctx:
            return "gap"
        if "border" in ctx:
            return "border"
        if "shadow" in ctx:
            return "shadow"
        if any(kw in ctx for kw in ("top", "right", "bottom", "left", "offset", "inset")):
            return "position"
        return "layout"

    @staticmethod
    def _make_layout_finding(
        file_path: str,
        line_number: int,
        column: int,
        code_snippet: str,
        value: str,
        category: str,
    ) -> Finding:
        """创建布局硬编码 Finding"""
        return Finding(
            file_path=file_path,
            line_number=line_number,
            column=column,
            code_snippet=code_snippet.strip(),
            finding_type=FindingType.LAYOUT,
            value=value,
            severity=Severity.MEDIUM,
            suggestion=(
                f"建议将 {category} 值 {value} 提取为设计常量：\n"
                f"  - 定义在主题/设计 token 文件中（如 DesignTokens.spacing_*, Theme.Spacing）\n"
                f"  - 或使用语义化常量名，如：{category.upper().replace('-', '_')}_MEDIUM = {value}"
            ),
        )
