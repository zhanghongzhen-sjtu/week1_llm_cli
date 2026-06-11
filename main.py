from pathlib import Path
from rich.console import Console
from app.config import load_settings
from app.history import save_message
from app.llm_client import LLMClientError, ask_deepseek


console = Console()


def main() -> None:
    """Day 3 最小程序：读取配置，调用 DeepSeek，并保存一问一答。"""
    project_root = Path(__file__).resolve().parent
    history_path = project_root / "data" / "history.json"

    try:
        settings = load_settings()
        console.print(f"[green]配置读取成功[/green]：model={settings.model}")

        message = input("请输入你想问 DeepSeek 的问题：")

        console.print("[cyan]DeepSeek 正在回复，请稍等...[/cyan]")
        answer = ask_deepseek(settings, message)

        save_message(history_path, "user", message)
        save_message(history_path, "assistant", answer)

        console.print("\n[bold green]DeepSeek 回复：[/bold green]")
        console.print(answer)
        console.print("\n[green]对话已保存到 data/history.json[/green]")

    except (FileNotFoundError, ValueError, LLMClientError) as error:
        console.print(f"[red]运行失败[/red]：{error}")

    except KeyboardInterrupt:
        console.print("\n[yellow]程序已手动中断。[/yellow]")


if __name__ == "__main__":
    main()
