# StockAssist · 金融分析智能体系统

> 基于 LangGraph 多智能体编排 + MCP 工具链 + LoRA 微调的 A 股/美股金融分析系统。
> 输入一句自然语言（如「帮我看看比亚迪值得投资吗？」），系统自动完成数据拉取 → 多 Agent 并行分析 → 风险/情感打分 → 综合报告输出。

## ✨ 核心特性

- **多智能体并行分析**：基本面、技术面、估值、新闻情感四路 Agent 并行执行，再由总结 Agent 汇总成报告。
- **MCP 工具链**：通过 Model Context Protocol 连接 A 股行情/财务数据源（baostock），Agent 自主调用工具获取真实数据。
- **LoRA 微调模型**：基于 Qwen3-0.6B 微调的风险评估与新闻情感分析模型，本地推理，接入新闻 Agent。
- **Web 交互界面**：提供浏览器端对话式分析界面，实时展示分析进度与最终报告。

## 🏗️ 系统架构

```
用户 Query
   │
   ▼
start_node（提取公司名/代码/日期）
   │
   ├──► fundamental_agent  基本面分析
   ├──► technical_agent    技术分析
   ├──► value_agent        估值分析
   └──► news_agent         新闻情感 + LoRA 风险打分
   │
   ▼
summary_agent（汇总生成综合报告）
   │
   ▼
reports/*.md
```

## 📦 目录结构

| 目录 | 说明 |
| --- | --- |
| `Financial-MCP-Agent/` | 多智能体主系统（LangGraph 工作流 + Web 服务） |
| `a-share-mcp-is-just-i-need/` | A 股数据 MCP Server（行情、财务、宏观、指数等工具） |
| `train_qwen_*.py` | Qwen 风险 / 情感模型 LoRA 微调脚本 |
| `test_qwen_*.py` / `test_risk_model.py` | 微调模型推理测试 |
| `download.py` / `data_process.py` | 数据集下载与预处理 |
| `nasdaq_news_sentiment/` `risk_nasdaq/` | 情感 / 风险数据集与探索性分析 |

## 🚀 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cd Financial-MCP-Agent
cp .env.example .env      # 填入你的 API Key / Base URL

# 3. 启动 A 股 MCP Server（另开终端）
cd a-share-mcp-is-just-i-need
python mcp_server.py

# 4. 命令行运行
cd Financial-MCP-Agent
python -m src.main

# 或启动 Web 界面
python web_server.py      # 浏览器访问 http://localhost:8000
```

> 模型权重（基座 Qwen3-0.6B 及微调 adapter）体积较大，未纳入版本库。
> 基座模型可从 HuggingFace 下载，微调脚本见 `train_qwen_*.py`。

## 🗺️ 开发里程碑

- **v0.1.0**（M0–M2）：LangGraph 工作流 + MCP 连接 + 三大分析 Agent 打通，可产出报告雏形。
- **v1.0.0**（M5–M7）：LoRA 风险/情感微调接入新闻 Agent，Web 交互界面上线，全链路可演示。

## 🛠️ 技术栈

LangGraph · LangChain · MCP · Qwen3 · PEFT/LoRA · Transformers · baostock · Python
