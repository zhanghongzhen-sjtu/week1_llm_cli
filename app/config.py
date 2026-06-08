from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
import os


@dataclass(frozen=True)
class Settings:
    """保存项目配置，避免在代码里到处读取环境变量。"""

    api_key: str
    base_url: str
    model: str


def load_settings() -> Settings:
    """从 .env 文件读取 LLM 配置。"""
    project_root = Path(__file__).resolve().parent.parent
    env_path = project_root / ".env"

    if not env_path.exists():
        raise FileNotFoundError("没有找到 .env 文件，请先创建配置文件。")

    load_dotenv(env_path)

    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    if not api_key:
        raise ValueError("LLM_API_KEY 不能为空。")

    if not base_url:
        raise ValueError("LLM_BASE_URL 不能为空。")

    if not model:
        raise ValueError("LLM_MODEL 不能为空。")

    return Settings(api_key=api_key, base_url=base_url, model=model)