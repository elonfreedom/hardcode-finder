# 示例 Python 文件 - 用于测试硬编码检测

import os

# 字符串硬编码
GREETING = "Hello World"
ERROR_MSG = "操作失败，请重试"
API_VERSION = "v1"

# 数字硬编码
MAX_ITEMS = 100
TIMEOUT = 30
RETRY_COUNT = 3

# URL 硬编码
API_BASE_URL = "https://api.example.com/v1"
DB_HOST = "192.168.1.100"

# 配置硬编码
PAGE_SIZE = 20
CACHE_TTL = 3600

def get_user(user_id):
    """获取用户信息"""
    url = f"{API_BASE_URL}/users/{user_id}"
    # 这里应该使用配置的超时时间
    timeout = 30
    return fetch(url, timeout=timeout)

def process_items(items):
    """处理项目列表"""
    # 魔法数字
    if len(items) > 50:
        print("项目数量超过限制")
    return items[:10]

class Config:
    SECRET_KEY = "my_secret_key_123"
    EMAIL = "admin@example.com"
    DEBUG = True

# 布局硬编码示例（应被 LayoutDetector 检测）
CSS_STYLE = """
.card {
    margin: 16px;
    padding: 12px;
    border-radius: 8px;
    width: 200px;
    height: 48px;
    font-size: 14px;
    gap: 24px;
}
"""

def render_swiftui():
    return (
        Text("Hello")
        .padding(16)
        .cornerRadius(12)
        .frame(width: 200, height: 48)
    )
