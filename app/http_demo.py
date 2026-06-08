from typing import Any

import httpx
from rich.console import Console


console = Console()


def print_basic_info(title: str, response: httpx.Response) -> None:
    """打印响应的基础信息，帮助你观察请求结果。"""
    console.print(f"\n[cyan]{title}[/cyan]")
    console.print(f"状态码: {response.status_code}")
    console.print(f"请求 URL: {response.request.url}")


def show_get_demo() -> None:
    """演示 GET 请求：查询参数放在 params 里。"""
    try:
        response = httpx.get(
            "https://httpbin.org/get",
            params={"topic": "python", "day": "2"},
            timeout=10.0,
        )
        response.raise_for_status()

        data: dict[str, Any] = response.json()
        print_basic_info("GET 请求成功", response)
        console.print(f"服务端收到的查询参数: {data.get('args')}")

    except httpx.TimeoutException:
        console.print("[red]GET 请求超时，请检查网络或稍后再试。[/red]")

    except httpx.HTTPStatusError as error:
        console.print(
            f"[red]GET 请求失败，状态码: {error.response.status_code}[/red]"
        )

    except httpx.RequestError as error:
        console.print(f"[red]GET 请求发送失败: {error}[/red]")


def show_post_demo() -> None:
    """演示 POST 请求：JSON 请求体放在 json 参数里。"""
    payload: dict[str, Any] = {
        "role": "user",
        "content": "hello from day2",
    }
    headers = {"Content-Type": "application/json"}

    try:
        response = httpx.post(
            "https://httpbin.org/post",
            json=payload,
            headers=headers,
            timeout=10.0,
        )
        response.raise_for_status()

        data: dict[str, Any] = response.json()
        print_basic_info("POST 请求成功", response)
        console.print(f"服务端收到的 JSON: {data.get('json')}")
        console.print(
            "服务端收到的 Content-Type: "
            f"{data.get('headers', {}).get('Content-Type')}"
        )

    except httpx.TimeoutException:
        console.print("[red]POST 请求超时，请检查网络或稍后再试。[/red]")

    except httpx.HTTPStatusError as error:
        console.print(
            f"[red]POST 请求失败，状态码: {error.response.status_code}[/red]"
        )

    except httpx.RequestError as error:
        console.print(f"[red]POST 请求发送失败: {error}[/red]")


def main() -> None:
    """依次运行 GET 和 POST 两个最小示例。"""
    show_get_demo()
    show_post_demo()


if __name__ == "__main__":
<<<<<<< ours
    main()
=======
    main()
>>>>>>> theirs
