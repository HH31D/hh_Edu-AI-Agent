<img width="1913" height="912" alt="image" src="https://github.com/user-attachments/assets/bd7bec7a-d2c7-4a24-a185-d4b6a450c483" />
# 🎓 中职师范生能力智能诊断 Agent (Graph RAG + AIGC)

## 📖 项目简介
本项目基于中职教育真实痛点，采用 **原生 Python 手搓 Agent 闭环**，结合 **Neo4j 图谱**与 **AIGC**，实现从“自然语言痛点诊断”到“教学海报生成”的完整业务闭环。

## ✨ 核心亮点
- **纯手搓底层**：不依赖重度框架，手写 Text2Cypher、滑动窗口记忆与自我纠错（Self-Correction）。
- **Graph RAG 防幻觉**：基于国家红头文件构建 50+ 节点因果图谱，精准溯源国家标准能力点。
- **AIGC 辅教闭环**：诊断出能力短板后，自动生成画图 Prompt 并调用 API，一键输出教学海报。

## 🛠️ 技术栈
Python / FastAPI / Neo4j / LLM / AIGC / Docker / Streamlit

## 🚀 快速启动
1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量（新建 `.env` 文件）：
   ```text
   NEO4J_PASSWORD=你的数据库密码
   DEEPSEEK_API_KEY=你的大模型密钥
