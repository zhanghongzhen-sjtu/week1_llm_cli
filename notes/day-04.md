# Day 4：异步、并发调用与耗时统计

## 今日核心结论

- `async` 用来定义异步函数，表示这个函数里面可能有需要等待的操作。
- `await` 用来等待一个异步操作完成，但等待时可以把控制权让出去。
- `asyncio.gather()` 可以同时等待多个异步任务，适合处理多个网络请求。
- 异步并发不是让单个请求变快，而是减少多个等待型任务的总耗时。
- Day 4 的目标是理解并发为什么适合 API 调用，再用 `httpx.AsyncClient` 做一个最小演示。

## 关键概念

### `async`

它是什么：`async` 用来定义异步函数，例如 `async def fetch_delay()`。

它解决什么问题：告诉 Python 这个函数不是普通函数，它里面可能会等待网络、文件或其他耗时操作。

今天代码里在哪里出现：Day 4 会在 `app/async_demo.py` 里用 `async def` 定义异步请求函数。

### `await`

它是什么：`await` 用来等待一个异步操作的结果，例如等待一次 HTTP 请求返回。

它解决什么问题：让程序在等待网络返回时不把整个事件循环卡死，从而可以继续调度其他任务。

今天代码里在哪里出现：Day 4 会在 `fetch_delay()` 里等待 `client.get()`，也会在 `main()` 里等待并发任务完成。

### `asyncio.gather()`

它是什么：`asyncio.gather()` 用来把多个异步任务放在一起，同时等待它们全部完成。

它解决什么问题：当你要发多个 API 请求时，不必一个等完再发下一个，可以把等待时间重叠起来。

今天代码里在哪里出现：Day 4 会在 `run_concurrent()` 中同时发起多个 `/delay/2` 请求并统计总耗时。

### 等待型任务

它是什么：等待型任务是指主要时间花在等外部结果上，比如 HTTP 请求、数据库查询、文件或网络读取。

它解决什么问题：帮助判断什么时候异步并发有价值。异步不会让单个请求本身变快，但能把多个等待时间重叠起来。

今天代码里在哪里出现：Day 4 会用多个 `httpbin.org/delay/2` 请求模拟等待型任务，对比顺序请求和并发请求的总耗时。

### `httpx.AsyncClient`

它是什么：`httpx.AsyncClient` 是 `httpx` 提供的异步 HTTP 客户端，写法通常配合 `async with` 和 `await client.get(...)`。

它解决什么问题：让 HTTP 请求可以参与异步调度，适合同时发起多个 API 请求。

今天代码里在哪里出现：Day 4 会在 `app/async_demo.py` 里用 `AsyncClient` 写异步请求演示。

### 异步不等于并发

它是什么：异步函数只是具备“可以等待时让出控制权”的能力；是否并发，要看有没有同时创建多个任务。

它解决什么问题：避免误以为只要写了 `async def` 和 `await`，代码就一定会同时运行。循环里一个个 `await` 仍然是顺序执行。

今天代码里在哪里出现：`run_sequential()` 虽然使用了 `async` 和 `await`，但它在 `for` 循环里逐个等待 `fetch_delay()`，所以仍然是顺序请求。

### `asyncio.run()`

它是什么：`asyncio.run()` 是从普通 Python 程序启动异步主函数的入口。

它解决什么问题：顶层代码不能直接写 `await main()`，所以需要用 `asyncio.run(main())` 创建事件循环并运行异步流程。

今天代码里在哪里出现：`app/async_demo.py` 文件底部用 `asyncio.run(main())` 启动 Day 4 的异步演示。

## 资料来源

- 资料名：Python 官方文档 - `asyncio`
  链接：https://docs.python.org/3/library/asyncio.html
  你今天要从这里带走什么：先看 `asyncio` 是 Python 写并发代码的标准库，不需要一开始理解全部细节。

- 资料名：Python 官方文档 - Coroutines and Tasks
  链接：https://docs.python.org/3/library/asyncio-task.html
  你今天要从这里带走什么：重点看 coroutine、task、`asyncio.gather()` 的基本含义。

- 资料名：HTTPX Async Support
  链接：https://www.python-httpx.org/async/
  你今天要从这里带走什么：重点看 `httpx.AsyncClient` 和 `await client.get(...)` 的写法。

## 代码关联

- `app/async_demo.py`：Day 4 新增的演示文件，用来对比顺序请求和异步并发请求的耗时。
- `fetch_delay()`：发送一次 `httpbin.org/delay/2` 请求，并返回单次请求耗时。
- `run_sequential()`：顺序发送 3 次请求，一个完成后才开始下一个。
- `run_concurrent()`：用 `asyncio.gather()` 同时等待 3 个请求完成。
- `main()`：用 `asyncio.run()` 启动异步主流程，并捕获 `httpx` 请求异常。
- `app/http_demo.py`：Day 2 的同步 HTTP 示例，今天会拿它和异步写法做对比。
- `requirements.txt`：已经包含 `httpx`，所以可以直接使用 `httpx.AsyncClient`。

### 今日运行结果

- 运行命令：`python -m app.async_demo`
- 顺序请求：3 次 `/delay/2` 请求总耗时约 `8.31s`。
- 并发请求：3 次 `/delay/2` 请求总耗时约 `3.40s`。
- 观察结论：并发没有让单个请求变成 0 秒，而是把多个请求的等待时间重叠了。

## 常见坑

- `async def` 定义出来的函数，直接调用不会立刻执行完整逻辑，通常需要 `await` 或 `asyncio.run()`。
- 忘记写 `await` 时，可能只得到一个 coroutine 对象，而不是你想要的真正结果。
- `asyncio.gather()` 适合等待多个异步任务，不代表所有 Python 代码都会自动变快。
- Day 4 示例用 `GET` 是为了请求 `httpbin.org/delay/2` 观察耗时；异步调用 DeepSeek 时仍然会用 `POST`。

### 今日真实提问

- 问：Day 3 里用的是 `POST`，为什么 Day 4 示例变成了 `await client.get(url)`？
  答：因为 Day 4 先用 `httpbin.org/delay/2` 演示等待耗时，这个测试接口用 `GET` 就够了；异步不是只能用 `GET`，如果调用 DeepSeek 仍然会写 `await client.post(url, headers=headers, json=payload)`。

## 一句话复盘

Day 4 的主线是理解：多个网络请求慢在“等待”，异步并发就是把多个等待时间重叠起来。
