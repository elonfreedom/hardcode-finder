#!/bin/bash

# Hardcode Finder 功能演示脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PYTHON_CMD="python3"

echo "============================================"
echo "  Hardcode Finder 功能演示"
echo "============================================"
echo ""

echo "1. 基本扫描（文本格式）"
echo "--------------------------------------------"
$PYTHON_CMD -m hardcode_finder tests/test_files/ 2>/dev/null
echo ""

echo "2. 只检测高严重级别问题"
echo "--------------------------------------------"
$PYTHON_CMD -m hardcode_finder --min-severity high tests/test_files/ 2>/dev/null
echo ""

echo "3. 只检测字符串和URL"
echo "--------------------------------------------"
$PYTHON_CMD -m hardcode_finder --type string url tests/test_files/ 2>/dev/null
echo ""

echo "4. JSON 格式输出（摘要）"
echo "--------------------------------------------"
$PYTHON_CMD -m hardcode_finder --format json tests/test_files/ 2>/dev/null | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(f\"总问题数: {data['summary']['total']}\")
print(f\"扫描文件: {data['summary']['files_scanned']}\")
print(f\"严重级别分布: {data['summary']['by_severity']}\")
print(f\"类型分布: {data['summary']['by_type']}\")
"
echo ""

echo "5. 只扫描 Python 文件"
echo "--------------------------------------------"
$PYTHON_CMD -m hardcode_finder --ext py tests/test_files/ 2>/dev/null
echo ""

echo "============================================"
echo "  演示完成！"
echo "============================================"
