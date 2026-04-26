# NotificationAssistant

一个基于 Django 的通知处理工具：上传通知截图后，系统会调用 LLM 提取关键信息，并将结果按固定流程同步到飞书文档（标题、待办、摘要、来源/优先级、图片）。


## 功能概览

- 上传通知截图并实时查看处理进度
- 自动提取通知字段（日期、主题、摘要）
- 写入飞书前支持人工预览确认，可重新提取或取消
- 以流式接口返回处理状态（`NDJSON`）
- 自动执行飞书文档 7 步同步流程
- 支持来源与优先级标记，便于后续归档和跟进

## 技术栈

- Python 3.13+
- Django 5.x
- `uv`（推荐）或 `pip`
- 飞书开放平台 SDK（`lark-oapi`）
- LLM 提供方：OpenAI / 智谱

## 项目结构

- `notification_assistant/`：Django 项目配置（路由、settings 等）
- `app/`：页面与接口逻辑（含流式处理入口）
- `templates/index.html`：前端页面
- `feishu/`：飞书相关能力（鉴权、文档块创建、图片上传/替换）

## 快速开始

### 1) 安装依赖（推荐 uv）

```bash
uv sync
```

> `requirements.txt` 仅作兼容保留，优先使用 `uv`。

### 2) 配置环境变量

可在系统环境变量中设置，或在项目根目录创建 `.env`（启动时自动加载）。

示例（推荐复制 `.env.example` 后修改）：

```env
# ===== LLM =====
# openai | zhipu
LLM_PROVIDER=zhipu
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
ZHIPU_API_KEY=your_zhipu_api_key_here
ZHIPU_MODEL=glm-4.6v-flash

# ===== Feishu =====
FEI_SHU_APP_ID=your_feishu_app_id
FEI_SHU_APP_SECRET=your_feishu_app_secret
FEI_SHU_DOCUMENT_ID=your_feishu_document_id
FEI_SHU_PARENT_BLOCK_ID=your_feishu_parent_block_id
```

> Feishu 部分的书写可以参考如下获得 https://open.feishu.cn/api-explorer?apiName=get&project=docx&resource=document.block.children&version=v1 

PowerShell 临时设置示例：

```powershell
$env:LLM_PROVIDER="zhipu"
$env:ZHIPU_API_KEY="你的智谱 API Key"
$env:ZHIPU_MODEL="glm-4.6v-flash"
```

### 3) 启动参数覆盖（优先于 .env）

如果你希望每次运行时动态指定文档位置，可以在 `manage.py` 启动命令中传入以下参数：

- `--feishu-document-id`
- `--feishu-parent-block-id`

支持两种写法：

```bash
uv run python manage.py runserver --feishu-document-id your_doc_id --feishu-parent-block-id your_parent_block_id
```

```bash
uv run python manage.py runserver --feishu-document-id=your_doc_id --feishu-parent-block-id=your_parent_block_id
```

优先级说明：命令行参数 > `.env` 环境变量。

### 4) 初始化数据库并启动

```bash
uv run python manage.py migrate
uv run python manage.py runserver
```

> 不传地址时，项目默认监听 `0.0.0.0:6767`。

浏览器访问：`http://127.0.0.1:6767/`

### 5) 在数据库中维护页面选项

- 首页中的 `来源`、`优先级`、`负责人` 已改为从本地 `sqlite` 数据库读取
- 首次执行 `migrate` 后会自动写入一批默认选项
- 后续可通过 Django 后台维护这些选项，无需改代码

先创建管理员账号：

```bash
uv run python manage.py createsuperuser
```

然后访问后台：

- `http://127.0.0.1:6767/admin/`
- 可在 `通知来源`、`通知优先级`、`通知负责人` 中新增、修改、排序、停用选项

## 兼容 pip（可选）

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

如需临时覆盖飞书文档参数，也可追加：

```bash
python manage.py runserver --feishu-document-id your_doc_id --feishu-parent-block-id your_parent_block_id
```

## 核心接口

### 页面

- `GET /`：通知处理页面

### 流式处理接口

- `POST /api/process-notice/`
- `Content-Type`: `multipart/form-data`
- 表单字段：
  - `image`：通知截图文件（必填）
  - `source`：来源（如 QQ / 微信 / 邮件）
  - `priority`：优先级（高 / 中 / 低）

接口返回 `application/x-ndjson`，按行推送 JSON 事件（`progress` / `done` / `error`）。

示例事件：

```json
{"type":"progress","step":1,"total":7,"message":"步骤 1/7：智谱 API 正在提取截图内容…"}
{"type":"done","extracted":{"date_mmdd":"0326","topic":"例会通知","summary":"..."}}
```

## 飞书同步流程（7 步）

1. 提取截图内容（LLM）
2. 人工预览并确认抽取结果
3. 创建标题块
4. 创建待办块
5. 创建摘要块
6. 创建来源/优先级块
7. 创建图片块 + 上传 + 替换

## 开发说明

- 当前默认开发配置：`DEBUG=True`、`ALLOWED_HOSTS=["*"]`
- 本地数据库：`sqlite3`（`db.sqlite3`）

