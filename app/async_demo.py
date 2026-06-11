import asyncio
from time import perf_counter

import httpx
from rich.console import Console


console = Console()
DELAY_URL = "https://httpbin.org/delay/2"


async def fetch_delay(client: httpx.AsyncClient, request_id: int) -> float:
    """发送一次延迟请求，并返回这一次请求花了多少秒。"""
    start_time = perf_counter()

    response = await client.get(DELAY_URL)
    response.raise_for_status()

    cost = perf_counter() - start_time
    console.print(
        f"[cyan]请求 {request_id} 完成[/cyan] "
        f"状态码={response.status_code} 耗时={cost:.2f}s"
    )
    return cost


async def run_sequential() -> None:
    """顺序请求：一个请求完成后，才开始下一个请求。"""
    console.print("\n[bold yellow]顺序请求开始[/bold yellow]")
    start_time = perf_counter()

    async with httpx.AsyncClient(timeout=10.0) as client:
        for request_id in range(1, 4):
            await fetch_delay(client, request_id)

    total_cost = perf_counter() - start_time
    console.print(f"[yellow]顺序请求总耗时: {total_cost:.2f}s[/yellow]")


async def run_concurrent() -> None:
    """并发请求：三个请求一起发出去，然后一起等待结果。"""
    console.print("\n[bold green]并发请求开始[/bold green]")
    start_time = perf_counter()

    async with httpx.AsyncClient(timeout=10.0) as client:
        tasks = [
            fetch_delay(client, request_id)
            for request_id in range(1, 4)
        ]
        await asyncio.gather(*tasks)

    total_cost = perf_counter() - start_time
    console.print(f"[green]并发请求总耗时: {total_cost:.2f}s[/green]")


async def main() -> None:
    """运行顺序请求和并发请求，对比它们的总耗时。"""
    try:
        await run_sequential()
        await run_concurrent()

    except httpx.TimeoutException:
        console.print("[red]请求超时，请检查网络或稍后再试。[/red]")

    except httpx.HTTPStatusError as error:
        console.print(
            f"[red]请求失败，状态码: {error.response.status_code}[/red]"
        )

    except httpx.RequestError as error:
        console.print(f"[red]请求发送失败: {error}[/red]")


if __name__ == "__main__":
    asyncio.run(main())
