# Hardcode Finder

🔍 检测代码中的硬编码值，并给出修改建议。

支持 Android (Java/Kotlin)、iOS (Swift/ObjC)、Web (JS/TS/Vue) 等 20+ 种编程语言。

## 快速开始

### 安装

```bash
# 进入工具目录
cd "/Users/elonfreedom/AI Skill/hardcode-finder"

# 开发模式安装（推荐）
pip3 install -e .
```

### 基本使用

```bash
# 扫描当前目录
hardcode-finder

# 扫描指定项目
hardcode-finder /path/to/your/project

# 或者使用 Python 模块方式运行
python3 -m hardcode_finder /path/to/your/project
```

## 命令行选项

| 选项 | 简写 | 说明 | 示例 |
|------|------|------|------|
| `--ext` | `-e` | 指定文件扩展名（逗号分隔） | `--ext py,js,swift` |
| `--type` | `-t` | 指定检测类型 | `--type string url` |
| `--format` | `-f` | 输出格式 | `--format json` |
| `--ignore` | `-i` | 忽略的目录（逗号分隔） | `--ignore build,dist` |
| `--ignore-logs` | | 忽略日志语句中的硬编码 | `--ignore-logs` |
| `--min-severity` | | 最低严重级别 | `--min-severity high` |
| `--no-color` | | 禁用彩色输出 | `--no-color` |
| `--no-suggestions` | | 不显示修改建议 | `--no-suggestions` |
| `--version` | `-v` | 显示版本号 | `-v` |
| `--help` | `-h` | 显示帮助信息 | `-h` |

## 使用示例

### 1. 扫描整个项目

```bash
hardcode-finder /path/to/project
```

### 2. 只检测高严重级别问题

```bash
hardcode-finder --min-severity high /path/to/project
```

### 3. 只检测特定类型的硬编码

```bash
# 只检测字符串和 URL
hardcode-finder --type string url /path/to/project

# 只检测数字和配置值
hardcode-finder --type number config /path/to/project
```

### 4. 指定文件类型

```bash
# 只扫描 Python 和 JavaScript 文件
hardcode-finder --ext py,js /path/to/project

# 只扫描 Swift 和 Kotlin 文件
hardcode-finder --ext swift,kt /path/to/project
```

### 5. 输出 JSON 格式（用于 CI/CD）

```bash
hardcode-finder --format json /path/to/project > report.json
```

### 6. 输出 CSV 格式（用于 Excel）

```bash
hardcode-finder --format csv /path/to/project > report.csv
```

### 7. 忽略特定目录

```bash
hardcode-finder --ignore node_modules,build,vendor /path/to/project
```

### 8. 忽略日志语句中的硬编码

```bash
# 忽略 print, console.log, logger 等日志语句中的硬编码
hardcode-finder --ignore-logs /path/to/project
```

## 输出格式

### 文本格式（默认）

```
Hardcode Finder 扫描报告

━━ 扫描摘要 ━━
  扫描文件数: 42
  发现问题数: 15
    HIGH: 3
    MEDIUM: 8
    LOW: 4

━━ 详细发现 ━━

  /path/to/api.js
    Line 42: [HIGH] url
      const API_URL = "https://api.example.com/v1/users"
      Value: https://api.example.com/v1/users
      Suggestion:
        建议提取到环境变量或配置文件：
          - 环境变量：API_BASE_URL=https://api.example.com
          - 配置文件：config.yaml 中的 baseUrl 字段
```

### JSON 格式

```json
{
  "summary": {
    "total": 15,
    "files_scanned": 42,
    "by_severity": {"high": 3, "medium": 8, "low": 4},
    "by_type": {"string": 5, "number": 6, "url": 2, "config": 2}
  },
  "findings": [
    {
      "file_path": "/path/to/api.js",
      "line_number": 42,
      "column": 18,
      "code_snippet": "const API_URL = \"https://api.example.com/v1/users\"",
      "finding_type": "url",
      "value": "https://api.example.com/v1/users",
      "severity": "high",
      "suggestion": "建议提取到环境变量或配置文件..."
    }
  ],
  "errors": []
}
```

## 检测类型说明

| 类型 | 说明 | 示例 | 严重级别 |
|------|------|------|----------|
| `string` | 字符串常量 | `"Hello World"`, `"操作成功"` | Medium / High (中文) |
| `number` | 魔法数字 | `3600`, `50`, `1024` | Low / Medium |
| `url` | URL 和 API 端点 | `https://api.example.com`, `/api/v1/users` | High |
| `config` | 配置值 | `timeout=30`, `PAGE_SIZE=20` | Medium |
| `layout` | UI 布局硬编码 | `margin: 16px`, `.padding(12)`, `EdgeInsets.all(16)` | Medium |

## 支持的语言

| 平台 | 语言 | 文件扩展名 |
|------|------|------------|
| **Web** | JavaScript | `.js`, `.jsx` |
| | TypeScript | `.ts`, `.tsx` |
| | Vue | `.vue` |
| | HTML/CSS | `.html`, `.css` |
| **Android** | Java | `.java` |
| | Kotlin | `.kt`, `.kts` |
| **iOS** | Swift | `.swift` |
| | Objective-C | `.m`, `.mm`, `.h` |
| **后端** | Python | `.py` |
| | Go | `.go` |
| | Rust | `.rs` |
| | Ruby | `.rb` |
| | PHP | `.php` |
| | C/C++ | `.c`, `.cpp` |
| | C# | `.cs` |

## 返回码

| 返回码 | 说明 |
|--------|------|
| `0` | 没有发现高严重级别问题 |
| `1` | 发现高严重级别问题 |

## 集成到 CI/CD

### GitHub Actions

```yaml
name: Check Hardcoded Values

on: [push, pull_request]

jobs:
  check-hardcodes:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'

      - name: Install hardcode-finder
        run: |
          cd hardcode-finder
          pip install -e .

      - name: Check for hardcoded values
        run: |
          hardcode-finder --min-severity high --format json . > report.json
          if [ $? -eq 1 ]; then
            echo "::error::发现高严重级别的硬编码问题！"
            cat report.json
            exit 1
          fi
```

### GitLab CI

```yaml
check-hardcodes:
  stage: test
  script:
    - cd hardcode-finder && pip install -e .
    - hardcode-finder --min-severity high --format json . > report.json
    - |
      if [ $? -eq 1 ]; then
        echo "发现高严重级别的硬编码问题！"
        cat report.json
        exit 1
      fi
  artifacts:
    paths:
      - report.json
```

## 修改建议

### 字符串硬编码

**中文字符串** → 提取到国际化资源文件：
- Android: `res/values/strings.xml`
- iOS: `Localizable.strings`
- Web: `i18n/locale/*.json`

**英文字符串** → 提取为常量：
```python
# 之前
message = "Hello World"

# 之后
GREETING_MESSAGE = "Hello World"
message = GREETING_MESSAGE
```

### 数字硬编码

```python
# 之前
if len(items) > 50:
    print("Too many items")

# 之后
MAX_ITEMS_LIMIT = 50

if len(items) > MAX_ITEMS_LIMIT:
    print("Too many items")
```

### URL 硬编码

```python
# 之前
API_URL = "https://api.example.com/v1"

# 之后（使用环境变量）
import os
API_URL = os.getenv("API_BASE_URL", "https://api.example.com/v1")
```

### 配置值硬编码

```python
# 之前
timeout = 30
page_size = 20

# 之后（使用配置文件）
# config.yaml
# timeout: 30
# page_size: 20

import yaml
with open("config.yaml") as f:
    config = yaml.safe_load(f)
    timeout = config["timeout"]
    page_size = config["page_size"]
```

### 布局硬编码

```css
/* 之前 */
.card {
    margin: 16px;
    padding: 12px;
    border-radius: 8px;
    height: 48px;
    font-size: 14px;
}

/* 之后（使用设计 Token） */
.card {
    margin: var(--spacing-md);
    padding: var(--spacing-sm);
    border-radius: var(--radius-md);
    height: var(--component-height-md);
    font-size: var(--font-size-body);
}
```

```swift
// 之前
Text("Hello")
    .padding(16)
    .cornerRadius(12)
    .frame(width: 200, height: 48)

// 之后（使用 DesignTokens）
Text("Hello")
    .padding(DesignTokens.spacing.md)
    .cornerRadius(DesignTokens.radius.md)
    .frame(width: 200, height: 48)
```

支持检测的布局属性：
- **间距**: margin, padding (含 top/right/bottom/left 方向)
- **圆角**: border-radius, cornerRadius, BorderRadius.circular
- **尺寸**: width, height, min/max-width/height
- **字体**: font-size, line-height, letter-spacing
- **间距**: gap, row-gap, column-gap
- **定位**: top, right, bottom, left, offset
- **边框**: border-width
- **阴影**: box-shadow

支持的框架语法：
- **CSS/Sass/Less**: `margin: 16px;`, `padding: 1.5rem;`
- **SwiftUI**: `.padding(16)`, `.cornerRadius(12)`, `.frame(width: 200)`
- **Flutter**: `EdgeInsets.all(16)`, `BorderRadius.circular(12)`
- **React Native**: `marginTop: 16`, `borderRadius: 8`
- **Android XML**: `android:layout_margin="16dp"`

## 常见问题

### Q: 如何只扫描特定目录？

```bash
hardcode-finder /path/to/project/src
```

### Q: 如何忽略某些文件？

目前支持通过 `--ignore` 忽略目录。如需忽略特定文件，可以将文件扩展名排除：

```bash
hardcode-finder --ext py,js  # 只扫描 .py 和 .js 文件
```

### Q: JSON 输出中的中文是乱码？

使用 `--format json` 时，中文会被正确编码为 Unicode 转义序列。使用支持 UTF-8 的工具查看即可。

### Q: 如何在 Windows 上使用？

```cmd
# 使用 Python 模块方式
python -m hardcode_finder C:\path\to\project
```

## 许可证

MIT License
