from pathlib import Path
from rich.console import Console
from app.config import load_settings
from app.history import save_user_message


console = Console()


def main() -> None:
    """Day 1 最小程序：读取配置，并保存一条输入历史。"""
    project_root = Path(__file__).resolve().parent
    history_path = project_root / "data" / "history.json"

    try:
        settings = load_settings()
        console.print(f"[green]配置读取成功[/green]：model={settings.model}")

        message = input("请输入一句话：")
        record = save_user_message(history_path, message)

        console.print("[green]历史保存成功[/green]")
        console.print(record)

    except (FileNotFoundError, ValueError) as error:
        console.print(f"[red]运行失败[/red]：{error}")

    except KeyboardInterrupt:
        console.print("\n[yellow]程序已手动中断。[/yellow]")


if __name__ == "__main__":
    main()