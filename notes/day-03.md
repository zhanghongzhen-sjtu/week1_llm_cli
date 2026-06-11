# Day 3：DeepSeek API 与最小聊天调用

## 今日核心结论

- DeepSeek API 可以按 OpenAI-compatible 格式调用，核心接口是 `POST /chat/completions`。
- 真正调用 LLM 时，请求里至少要有 `Authorization`、`model`、`messages` 和 `stream`。
- `app/llm_client.py` 负责把 HTTP 细节封装起来，让 `main.py` 只关心“输入问题、拿到回复、保存历史”。
- 失败请求不应该先写入历史记录，应该等模型成功返回后再同时保存 user 和 assistant 消息。
- 当前本地请求已经连到 DeepSeek，但 `.env` 里的 key 返回 `401`，需要换成可用的 DeepSeek API Key。

## 关键概念

### `.env` 三个核心配置

它是什么：`LLM_API_KEY` 是身份密钥，`LLM_BASE_URL` 是接口基础地址，`LLM_MODEL` 是要调用的模型名。

它解决什么问题：把敏感信息和可变配置从代码里拿出来，避免把 key 写死，也方便以后切换模型或服务商。

今天代码里在哪里出现：`app/config.py` 的 `load_settings()` 读取这三个值，`app/llm_client.py` 的 `ask_deepseek()` 使用它们发起请求。

### API Key 与工具能力

它是什么：API Key 只负责认证和计费，证明程序有权限调用 DeepSeek 模型；联网查天气这类能力需要额外接入工具或天气 API。

它解决什么问题：避免把“能调用模型”和“模型能实时访问外部世界”混在一起。模型默认只根据输入消息和已有知识回答，不会自动执行外部查询。

今天代码里在哪里出现：`app/llm_client.py` 只调用 `/chat/completions`，没有传入 `tools`，也没有实现天气查询函数。

### 模型生成与工具调用

它是什么：当前模型主要根据上下文生成下一个 token，连续生成 token 后形成回复；工具调用是额外机制，用来让程序访问天气、搜索、数据库等外部信息。

它解决什么问题：区分“模型会推理和生成文本”和“程序能访问外部世界”。没有工具时，模型只能基于已有输入和训练知识回答，不能自己查实时数据。

今天代码里在哪里出现：`build_payload()` 只传了 `model`、`messages`、`stream` 和 `temperature`，没有传 `tools`，所以 `ask_deepseek()` 只是普通聊天调用。

### OpenAI-compatible API

它是什么：一种兼容 OpenAI 请求格式的 API 写法，DeepSeek 可以用类似的 `messages`、`model`、`stream` 字段发起请求。

它解决什么问题：让不同模型服务可以用接近一致的代码调用，后续从 DeepSeek 切到其他兼容服务时改动更小。

今天代码里在哪里出现：`app/llm_client.py` 里的 `build_payload()` 按这个格式构造请求体。

### 请求体 `payload`

它是什么：`payload` 是通过 `POST` 请求发给 DeepSeek 的 JSON 数据，里面写清楚模型名、对话消息、是否流式返回和生成参数。

它解决什么问题：让程序把“用哪个模型、给模型什么角色要求、用户问了什么、希望怎样返回”一次性告诉 DeepSeek。

今天代码里在哪里出现：`app/llm_client.py` 的 `build_payload()` 负责创建 `payload`，`ask_deepseek()` 通过 `json=payload` 把它发出去。

### 请求头 `headers` 与 `Authorization: Bearer`

它是什么：`headers` 是 HTTP 请求的附加说明，`Authorization: Bearer <你的密钥>` 是在请求头里携带 API Key 的常见方式。

它解决什么问题：让服务端知道是谁在调用接口、请求体是什么格式，并判断有没有权限或额度。

今天代码里在哪里出现：`app/llm_client.py` 里的 `headers` 字典会把 `settings.api_key` 放进请求头，并设置 `Content-Type` 为 `application/json`。

### 发送请求 `client.post()`

它是什么：`client.post(url, headers=headers, json=payload)` 是真正把请求发给 DeepSeek 的动作。

它解决什么问题：把接口地址、身份信息和请求体合在一起，让本地 Python 程序能和远程模型服务通信。

今天代码里在哪里出现：`app/llm_client.py` 的 `ask_deepseek()` 里使用 `httpx.Client` 发送 `POST` 请求，并用 `response.raise_for_status()` 检查状态码。

### 响应 JSON 解析

它是什么：`response.json()` 会把 DeepSeek 返回的 JSON 字符串转成 Python 字典，`extract_assistant_content()` 再从字典里取出 assistant 回复。

它解决什么问题：API 返回的是一大包结构化数据，不是直接的一句话；解析 JSON 才能拿到真正要展示给用户的模型回答。

今天代码里在哪里出现：`app/llm_client.py` 的 `ask_deepseek()` 先调用 `response.json()`，再把结果交给 `extract_assistant_content()`。

### 三类请求异常

它是什么：`TimeoutException` 表示等太久超时，`HTTPStatusError` 表示服务端返回了失败状态码，`RequestError` 表示请求发送过程本身出错。

它解决什么问题：把“网络慢”“key 不对”“请求没发出去”分开处理，让报错更容易定位。

今天代码里在哪里出现：`app/llm_client.py` 的 `ask_deepseek()` 里分别捕获这三类异常，并转换成更适合新手阅读的 `LLMClientError`。

### `except as` 与 `raise from`

它是什么：`except 某类错误 as error` 会捕获指定错误并把错误对象保存到 `error` 变量里，`raise 新错误 from error` 会在保留原始错误原因的同时抛出更容易理解的新错误。

它解决什么问题：既能给用户显示清楚的中文报错，又不丢失底层错误来源，方便后续调试。

今天代码里在哪里出现：`app/llm_client.py` 的 `ask_deepseek()` 中把 `httpx` 的底层异常转换成统一的 `LLMClientError`。

### CLI 主流程串联

它是什么：`main.py` 把配置读取、用户输入、DeepSeek 调用、历史保存和错误展示串成一条完整流程。

它解决什么问题：让分散在 `config.py`、`llm_client.py`、`history.py` 里的能力变成一个用户可以直接运行的命令行程序。

今天代码里在哪里出现：`main.py` 的 `main()` 依次调用 `load_settings()`、`input()`、`ask_deepseek()` 和 `save_message()`。

### Chat Completions

它是什么：一种“给模型一组对话消息，让模型补出 assistant 回复”的接口。

它解决什么问题：把用户问题、系统要求和历史对话组织成统一结构，适合做聊天 CLI、问答助手和后续 Agent。

今天代码里在哪里出现：`build_chat_completion_url()` 会把 `LLM_BASE_URL` 拼成 `/chat/completions` 请求地址。

### 异常封装

它是什么：把超时、状态码错误、网络错误和返回格式错误统一转换成更容易读懂的错误。

它解决什么问题：新手不用一上来读很长的底层报错，也能知道是 key 错了、超时了，还是服务端返回异常。

今天代码里在哪里出现：`LLMClientError` 和 `ask_deepseek()` 里的 `except` 分支。

## 资料来源

- 资料名：DeepSeek API Docs - Your First API Call
  链接：https://api-docs.deepseek.com/
  你今天要从这里带走什么：重点看 “Invoke The Chat API”，理解 DeepSeek 可以用 OpenAI API 格式发起非流式聊天请求。

- 资料名：DeepSeek API Docs - Create Chat Completion
  链接：https://api-docs.deepseek.com/api/create-chat-completion
  你今天要从这里带走什么：重点看 `POST /chat/completions`、`model`、`messages`、`stream` 和 `thinking` 字段。

- 资料名：HTTPX QuickStart
  链接：https://www.python-httpx.org/quickstart/
  你今天要从这里带走什么：重点看 `httpx.post()`、`json=`、`headers=`、`raise_for_status()`，这些正好对应今天的真实 API 请求。

## 代码关联

- `app/llm_client.py`：Day 3 新增的核心文件，负责构造 DeepSeek 请求、发送 HTTP 请求、解析 assistant 回复和统一报错。
- `main.py`：从 Day 1 的“读取配置并保存输入”升级成“读取配置、调用 DeepSeek、保存一问一答”的 CLI 主流程。
- `app/history.py`：新增 `save_message()`，让历史记录不只保存 user，也能保存 assistant 和 system。
- `.env`：本地运行配置，当前 `LLM_BASE_URL` 已切到 `https://api.deepseek.com`，`LLM_MODEL` 已切到 `deepseek-v4-flash`。
- `.env.example`：公开模板，告诉以后复现项目的人应该填 DeepSeek 的 key、base URL 和模型名。

## 常见坑

- 报 `401` 不代表代码没连上网络，通常是 API Key 不对、不是 DeepSeek 的 key，或者账号没有权限。
- `LLM_BASE_URL` 不要写成完整接口地址，只写基础地址，例如 `https://api.deepseek.com`，代码会自动拼 `/chat/completions`。
- 失败请求不要提前写进 `history.json`，否则历史里会混入没有 assistant 回复的半条对话。
- 在 PowerShell 里用管道传中文输入时可能出现编码问题，正式使用时直接运行 `python main.py` 后手动输入更稳。
- `ModuleNotFoundError: No module named 'rich'` 不一定是项目没写依赖，也可能是运行时用了错误的虚拟环境。
- 有 API Key 不等于模型会自动联网；如果没有接入 `tools` 或天气 API，模型不能实时查询天气。
- 模型说“我是你的中文 Python 学习助手”，是因为 `payload` 里的 `system` 消息给它设定了这个角色。
- 可以把当前阶段理解成“只接了模型生成能力，还没接工具能力”；真正的 Agent 要把模型和工具串起来。

### 今日真实提问

- 问：Day 3 应该学什么、按什么顺序学？
  答：先理解 `.env` 配置，再理解 URL、`payload`、`headers`，最后看 `client.post()`、响应解析和异常处理。
- 问：`.env` 里的 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL` 分别是什么？
  答：`LLM_API_KEY` 管身份权限，`LLM_BASE_URL` 管接口基础地址，`LLM_MODEL` 管本次调用哪个模型。
- 问：`payload` 是什么，它为什么要放进 `json=payload`？
  答：`payload` 是发给 DeepSeek 的 JSON 请求体；`json=payload` 会让 `httpx` 自动把它转成 JSON 并放进请求体。
- 问：`headers`、`Authorization: Bearer`、`Content-Type` 分别负责什么？
  答：`headers` 是请求说明；`Authorization: Bearer` 携带 API Key 证明身份；`Content-Type` 告诉服务端请求体是 JSON。
- 问：`response = client.post(url, headers=headers, json=payload)` 是发请求还是接收响应？
  答：右边的 `client.post(...)` 先发请求给 DeepSeek，左边的 `response =` 再把 DeepSeek 返回的 HTTP 响应对象保存起来。
- 问：`client.post()` 是什么？
  答：它是 `httpx.Client` 对象上的方法，用来发送 HTTP `POST` 请求。
- 问：`httpx.Client` 里的 `Client` 是在哪里定义的？
  答：`Client` 不是本项目定义的，而是第三方库 `httpx` 提供的 HTTP 客户端类。
- 问：`response.json()` 和 `extract_assistant_content()` 分别做什么？
  答：`response.json()` 把返回的 JSON 转成 Python 字典，`extract_assistant_content()` 从字典里取出 assistant 的回复文本。
- 问：`except 某类错误 as error` 和 `raise 新错误 from error` 是什么结构？
  答：`except ... as error` 抓住原始错误并命名为 `error`，`raise ... from error` 抛出更清楚的新错误，同时保留原始错误来源。
- 问：运行 `main.py` 报 `ModuleNotFoundError: No module named 'rich'`，是不是要安装一些包？
  答：先检查是否用了正确虚拟环境；本项目的依赖装在 `week1_llm_cli/.venv`，如果用了外层 `.venv` 就会找不到 `rich`。
- 问：DeepSeek 接入了 API Key，为什么还是说自己是中文 Python 学习助手，而且不能实时查上海天气？
  答：API Key 只证明程序能调用模型，不提供联网能力；它说自己是 Python 学习助手，是因为 `build_payload()` 里的 `system` 消息这样设定了角色。
- 问：所以现在这个模型只是生成下一个 token，也就是推理，但是还没有工具吗？
  答：是的。当前代码只做普通聊天补全，模型负责根据上下文生成回复；如果要查天气、联网搜索或调用数据库，需要后续额外接入工具。
- 问：所以我现在接入的是光秃秃的模型吗？
  答：可以这么理解。更正式地说，当前只接入了基础聊天模型，没有接入外部工具、检索系统、数据库或 Agent 流程。

## 一句话复盘

Day 3 的主线是把前两天的配置读取、历史保存和 HTTP 请求串起来，第一次让命令行程序真正去调用 DeepSeek 模型。
