# StockAssist Web 客户端

一个优雅的股票分析助手Web界面，基于多智能体协作系统。

## 功能特性

- 🎨 **优雅设计** - 温暖大地色系，响应式布局
- 🤖 **多智能体分析** - 基本面、技术面、估值、新闻四维度分析
- 🔄 **实时流式输出** - Agent分析结果实时卡片展示
- 📊 **Markdown渲染** - 完整支持Markdown格式的分析报告
- 🎯 **模型选择** - 支持动态切换AI模型

## 快速开始

### 1. 安装依赖

```bash
# 安装Web服务依赖
pip install -r requirements-web.txt

# 确保已安装主项目依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件，配置API密钥和模型：

```env
OPENAI_COMPATIBLE_API_KEY="your-api-key"
OPENAI_COMPATIBLE_BASE_URL="https://api.openai-proxy.org/v1"
OPENAI_COMPATIBLE_MODEL="deepseek-v4-pro"
```

### 3. 启动Web服务

```bash
python web_server.py
```

服务将在 `http://localhost:5000` 启动。

### 4. 访问界面

在浏览器中打开 `http://localhost:5000`

## 使用说明

### 1. 选择模型

在导航栏的下拉列表中选择您想使用的AI模型。系统会自动更新`.env`文件中的配置。

可用模型：
- GPT-5.5
- GPT-4o
- DeepSeek V4 Pro
- DeepSeek V3
- Claude Opus 4.8
- Claude Sonnet 5

### 2. 输入分析指令

在输入框中输入您的分析需求，例如：

- `帮我看看茅台(600519)这只股票值得投资吗`
- `分析一下比亚迪(002594)的投资价值`
- `我想了解贵州茅台的基本面情况`

系统会自动识别股票代码和公司名称。

### 3. 查看分析结果

- **Agent卡片** - 每个分析维度（基本面、技术面、估值、新闻）以独立卡片形式展示
- **实时更新** - Agent完成分析后，卡片内容会实时更新
- **综合报告** - 所有分析完成后，综合总结会以全屏形式展示

## 项目结构

```
Financial-MCP-Agent/
├── web_server.py          # Flask后端服务
├── web/                   # 前端文件
│   ├── index.html        # 主页面
│   ├── style.css         # 样式文件
│   └── app.js            # 交互逻辑
├── src/                   # 主项目源码
│   ├── main.py           # 主程序入口
│   └── agents/           # Agent模块
├── .env                   # 环境配置
└── requirements-web.txt   # Web依赖
```

## API接口

### 获取模型列表

```
GET /api/models
```

返回当前配置的模型和可用模型列表。

### 更新模型

```
POST /api/models
Content-Type: application/json

{
  "model": "gpt-5.5"
}
```

### 执行分析

```
POST /api/analyze
Content-Type: application/json

{
  "command": "帮我看看茅台(600519)这只股票值得投资吗"
}
```

返回Server-Sent Events (SSE)流式响应。

## 设计特色

### 色彩系统
- 背景：温暖奶油色 `#F7F4EF`
- 表面：纯白 `#FFFFFF` 和浅色 `#FBF9F5`
- 边框：温暖发线 `#E7E1D7`
- 强调色：陶土色 `#C4612F`

### 字体排版
- 标题：Playfair Display（衬线字体）
- 正文：Inter（无衬线字体）
- 斜体关键词用强调色标注

### 交互设计
- 悬停提升效果
- 流畅的动画过渡
- 实时状态反馈
- 响应式布局

## 技术栈

- **后端**: Flask + Python
- **前端**: 原生JavaScript + HTML5 + CSS3
- **Markdown**: Marked.js
- **通信**: Server-Sent Events (SSE)
- **AI**: 多模型支持（OpenAI、DeepSeek、Claude等）

## 故障排除

### 端口被占用

如果5000端口被占用，可以在`web_server.py`中修改端口：

```python
app.run(host='0.0.0.0', port=8080, debug=True)
```

### 模型切换不生效

确保`.env`文件有写入权限，并且格式正确。

### Agent输出不显示

检查后端日志，确认`src/main.py`正常执行，并且输出被正确捕获。

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提Issue。
