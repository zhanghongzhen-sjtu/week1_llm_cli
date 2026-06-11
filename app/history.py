from datetime import datetime
from pathlib import Path
from typing import Any, Literal
import json


Role = Literal["user", "assistant", "system"]


def load_history(history_path: Path) -> list[dict[str, Any]]:
    """读取历史记录；如果文件不存在，就返回空列表。"""
    if not history_path.exists():
        return []

    text = history_path.read_text(encoding="utf-8")

    if not text.strip():
        return []

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"history.json 格式错误：{error}") from error

    if not isinstance(data, list):
        raise ValueError("history.json 的最外层必须是列表。")

    return data


def save_message(history_path: Path, role: Role, content: str) -> dict[str, Any]:
    """保存一条对话消息到 JSON 历史文件。"""
    if role not in {"user", "assistant", "system"}:
        raise ValueError("role 只能是 user、assistant 或 system。")

    clean_content = content.strip()

    if not clean_content:
        raise ValueError("输入内容不能为空。")

    history_path.parent.mkdir(parents=True, exist_ok=True)
    history = load_history(history_path)

    record: dict[str, Any] = {
        "role": role,
        "content": clean_content,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    history.append(record)

    history_path.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return record


def save_user_message(history_path: Path, message: str) -> dict[str, Any]:
    """保存一条用户消息到 JSON 历史文件。"""
    return save_message(history_path, "user", message)
