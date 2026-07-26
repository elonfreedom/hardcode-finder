// 示例 JavaScript 文件 - 用于测试硬编码检测

const API_URL = "https://api.example.com/v1/users";
const TIMEOUT = 5000;
const MAX_RETRIES = 3;

// 字符串硬编码
const ERROR_MESSAGE = "发生错误，请稍后重试";
const SUCCESS_MSG = "操作成功";

// 配置硬编码
const PAGE_SIZE = 20;
const CACHE_DURATION = 3600;

async function fetchUsers(page = 1) {
    const url = `${API_URL}?page=${page}&limit=${PAGE_SIZE}`;
    const response = await fetch(url, {
        timeout: TIMEOUT,
        headers: {
            "Content-Type": "application/json"
        }
    });
    return response.json();
}

function validateEmail(email) {
    // IP 地址硬编码
    const server = "192.168.1.100";
    const pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return pattern.test(email);
}

// API 端点硬编码
const endpoints = {
    users: "/api/v1/users",
    posts: "/api/v1/posts",
    comments: "/api/v1/comments"
};
