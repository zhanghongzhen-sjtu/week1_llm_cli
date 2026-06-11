from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings


class LLMClientError(RuntimeError):
    """LLM 请求失败时抛出的统一异常。"""


def build_chat_completion_url(base_url: str) -> str:
    """把基础地址拼成 chat completions 接口地址。"""
    return f"{base_url.rstrip('/')}/chat/completions"


def build_payload(settings: Settings, user_message: str) -> dict[str, Any]:
    """构造 DeepSeek 兼容的 OpenAI-style 请求体。"""
    clean_message = user_message.strip()

    if not clean_message:
        raise ValueError("输入内容不能为空。")

    payload: dict[str, Any] = {
        "model": settings.model,
        "messages": [
            {
                "role": "system",
                "content": "你是一个耐心的中文 Python 学习助手，回答要简洁清楚。",
            },
            {"role": "user", "content": clean_message},
        ],
        "stream": False,
        "temperature": 0.7,
    }

    if settings.model.startswith("deepseek-v4-"):
        payload["thinking"] = {"type": "disabled"}

    return payload


def extract_assistant_content(data: dict[str, Any]) -> str:
    """从接口返回的 JSON 中取出 assistant 的文本。"""
    choices = data.get("choices")

    if not isinstance(choices, list) or not choices:
        raise LLMClientError("返回结果里没有 choices，无法读取模型回复。")

    first_choice = choices[0]

    if not isinstance(first_choice, dict):
        raise LLMClientError("choices[0] 格式不正确。")

    message = first_choice.get("message")

    if not isinstance(message, dict):
        raise LLMClientError("choices[0].message 格式不正确。")

    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        raise LLMClientError("模型回复为空。")

    return content.strip()


def ask_deepseek(settings: Settings, user_message: str) -> str:
    """向 DeepSeek 发起一次非流式聊天请求，并返回 assistant 回复。"""
    headers = {
        "Authorization": f"Bearer {settings.api_key}",
        "Content-Type": "application/json",
    }
    url = build_chat_completion_url(settings.base_url)
    payload = build_payload(settings, user_message)

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()

    except httpx.TimeoutException as error:
        raise LLMClientError("请求 DeepSeek 超时，请稍后重试。") from error

    except httpx.HTTPStatusError as error:
        status_code = error.response.status_code

        if status_code == 401:
            detail = "API Key 无效或没有权限。"
        elif status_code == 429:
            detail = "请求太频繁，或账号额度不足。"
        else:
            detail = f"HTTP 状态码 {status_code}。"

        raise LLMClientError(f"DeepSeek 请求失败：{detail}") from error

    except httpx.RequestError as error:
        raise LLMClientError(f"请求 DeepSeek 失败：{error}") from error

    try:
        data = response.json()
    except ValueError as error:
        raise LLMClientError("DeepSeek 返回的内容不是合法 JSON。") from error

    return extract_assistant_content(data)
