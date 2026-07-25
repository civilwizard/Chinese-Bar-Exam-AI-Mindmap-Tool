# FaMind / 法考思维导图 AI 生成工具

**AI-powered mind map generator for China's Bar Exam (法考 / National Unified Legal Profession Qualification Examination).**

输入法律主题，通过 LangChain + LLM 三阶段流水线自动生成结构化思维导图，并提供可视化编辑器进行手动调整。  
Enter a legal topic, and the system runs a 3-stage LLM pipeline to produce a structured mind map with auto-layout and a visual editor.

## Features / 功能

- **文本输入** — 输入法律主题，自动生成思维导图
- **语音输入** — 浏览器语音识别，支持中文普通话
- **三阶段生成** — 结构生成 → 自我审查 → 格式化输出
- **可视化编辑器** — 拖拽、缩放、连线、折叠/展开节点、层级自动布局
- **多 API 支持** — 兼容 OpenAI API 格式的任意 LLM（DeepSeek、Qwen 等）
- **离线语音识别** — 基于 sherpa-onnx 的 SenseVoice 模型

## Quick Start / 快速开始

### Prerequisites / 环境要求

- Python 3.10+
- pip

### Installation / 安装

```bash
# 克隆仓库
git clone <repo-url>
cd 法考agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux / Git Bash
# 或: venv\Scripts\activate  # Windows CMD

# 安装依赖
pip install -r requirements.txt
```

### API Key Configuration / 配置 API Key

Configure your LLM API in `config/apikey.json`:

```json
{
  "provider": "deepseek",
  "api_key": "your-api-key-here",
  "base_url": "https://api.deepseek.com/v1",
  "model": "deepseek-v4-flash"
}
```

也可在启动后在 Web 界面的设置面板中修改。

### Voice Recognition Model / 语音识别模型

语音输入功能需要下载离线模型（~230MB），模型文件较大不纳入版本控制：

```bash
# Download the SenseVoice model to data/models/
# 下载地址：https://github.com/k2-fsa/sherpa-onnx/releases
# 文件存放路径：data/models/sensevoice_int8_zh/model.int8.onnx
```

也可在[此处](https://github.com/k2-fsa/sherpa-onnx/releases)下载 `sherpa-onnx-sense-voice-zh-int8` 模型，
解压后放入 `data/models/` 目录。如不使用语音输入功能，可跳过此步骤。

### Run / 运行

```bash
python main.py
```

Open `http://127.0.0.1:5000` in your browser.

## Project Structure / 项目结构

```
├── main.py                  # Flask 入口，路由注册
├── api/                     # HTTP 接口层
│   ├── mindmap_api.py       # POST /process, /voice, /click
│   └── setting_config.py    # GET/POST /api/settings
├── service/                 # 业务逻辑
│   ├── mindmap/mindmap.py   # 思维导图生成服务
│   └── asr/                 # 语音识别（WebSocket + sherpa-onnx）
├── module/                  # AI 核心
│   └── mindmap/
│       ├── generator.py     # 三阶段 LLM 生成链 + 自动布局
│       └── schema.py        # Pydantic 数据模型
├── common/                  # 工具模块
│   ├── apikey.py            # API Key 管理
│   └── template.py          # Prompt 模板加载
├── data/                    # 前端页面 + Prompt 模板
│   ├── index.html           # 主页面（输入 + 设置）
│   └── 思维导图编辑器.html   # 可视化编辑器
├── config/                  # API 配置
└── requirements.txt         # Python 依赖
```

## Pipeline / 三阶段生成流水线

1. **Structure** — LLM generates a hierarchical outline from a legal topic
2. **Review** — Self-correction of the outline for accuracy
3. **Format** — Outline → structured JSON (nodes with coordinates, colors, edges)
4. **Auto-layout** — BFS for depth, DFS for Y, layer-based X — automatic tree layout

## License / 许可证

MIT License
