# 智能企业知识库助手

基于 LangChain + FastAPI + 智谱 AI 的智能问答系统。支持上传文档、基于文档问答、多轮对话记忆、工具调用、流式输出。

## 功能特性

- 📄 **文档上传**：支持 TXT、MD、PDF 格式，自动切分向量化
- 💬 **智能问答**：基于 RAG 技术，根据文档内容回答
- 🧠 **多轮记忆**：记住对话历史，支持多轮交互
- 🔧 **工具调用**：Agent 自动调用天气、邮件等工具
- ⚡ **流式输出**：打字机效果，实时显示回答
- 🚀 **高并发**：Redis 缓存 + 限流 + 共享记忆

## 技术栈

| 技术       | 用途                 |
| ---------- | -------------------- |
| FastAPI    | 后端框架             |
| LangChain  | AI 应用框架          |
| 智谱 GLM-4 | 大模型               |
| Chroma     | 向量数据库           |
| Redis      | 缓存、限流、共享记忆 |
| PyPDF      | PDF 解析             |

## 项目结构

smart_qa/
├── app.py # 主程序
├── config.py # 配置文件
├── core/ # 核心模块
│ ├── rag_engine.py # RAG 引擎
│ ├── memory_manager.py # 记忆管理
│ ├── agent_executor.py # Agent 执行器
│ └── state.py # 全局状态
├── routers/ # API 路由
│ ├── kb.py # 知识库管理
│ ├── chat.py # 问答接口
│ └── system.py # 系统接口
├── tools/ # 工具定义
│ ├── weather.py # 天气查询
│ ├── email.py # 发送邮件
│ └── todo.py # 待办事项
├── prompts/ # 提示词文件
│ ├── qa.txt
│ ├── intent.txt
│ └── tool_decision.txt
└── static/ # 前端页面
└── index.html
