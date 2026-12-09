import os
import urllib.parse
from fastapi import FastAPI
from pydantic import BaseModel, Field
from openai import OpenAI
from neo4j import GraphDatabase, basic_auth
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# 1. 加载环境变量
load_dotenv(dotenv_path="test2.env")
neo4j_password = os.getenv("NEO4J_PASSWORD")
deepseek_key = os.getenv("DEEPSEEK_API_KEY")

# 2. 启动 FastAPI 服务
app = FastAPI(title="中职诊断系统", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# 3. 连接服务 (自动判断环境)
env_type = os.environ.get("RUN_ENV", "local")
db_host = "host.docker.internal" if env_type == "docker" else "127.0.0.1"
driver = GraphDatabase.driver(f"bolt://{db_host}:7687", auth=basic_auth("neo4j", neo4j_password))
client = OpenAI(api_key=deepseek_key, base_url="https://api.deepseek.com")

# 记忆词典
session_memory = {}

class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    session_id: str = Field(..., min_length=3, max_length=20)

@app.post("/ask")
async def ask_ai(request: QuestionRequest):
    user_question = request.question
    session_id = request.session_id
    
    # 记忆管理
    if session_id not in session_memory:
        session_memory[session_id] = []
    session_memory[session_id].append({"role": "user", "content": user_question})
    if len(session_memory[session_id]) > 16:
        session_memory[session_id] = session_memory[session_id][-16:]
    history_text = "".join([f"{msg['role']}: {msg['content']}\n" for msg in session_memory[session_id][:-1]])

    # 第一部分：Text2Cypher
    prompt = f"""
    你是一个顶级的职业教育政策专家与 Neo4j 图数据库专家。当前图谱结构如下：
    - 节点：Domain(能力领域), Item(能力项), Point(能力点), Symptom(痛点现象)。
    - 关系：[:包含], [:暴露出缺陷]。
    历史对话：{history_text}
    请生成 Cypher 查询。必须遵守：
    1. MATCH (s:Symptom)-[:暴露出缺陷]->(p:Point)<-[:包含]-(i:Item)<-[:包含]-(d:Domain)
       WHERE s.name CONTAINS '关键词' OR s.desc CONTAINS '关键词'
       RETURN d.name AS 所属领域, i.name AS 能力项, p.name AS 缺失能力点, p.desc AS 标准要求
    2. 使用 CONTAINS 模糊匹配，不要精确等于。
    3. 只返回纯代码。
    用户当前提问：{user_question}
    """
    
    cypher_res = client.chat.completions.create(model="deepseek-chat", messages=[{"role": "user", "content": prompt}], temperature=0)
    ai_cypher = cypher_res.choices[0].message.content.strip().replace("```cypher", "").replace("```", "").strip()

    # 第二部分：执行与自我纠错
    graph_data = []
    for attempt in range(2):
        try:
            with driver.session(database="zhongzhi") as session:
                result = session.run(ai_cypher)
                graph_data = [str(record) for record in result]
            break 
        except Exception as e:
            if attempt == 1:
                graph_data = [f"系统查询失败: {e}"]
                break
            fix_res = client.chat.completions.create(model="deepseek-chat", messages=[{"role": "user", "content": f"代码报错：{e}。请重写。"}])
            ai_cypher = fix_res.choices[0].message.content.strip().replace("```cypher", "").replace("```", "").strip()

    # 第三部分：生成诊断报告
    answer_res = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": f"你是资深职教专家。图谱查到的能力缺陷是：{graph_data}。请出具包含【政策诊断】【能力解读】【行动建议】的报告。"},
            {"role": "user", "content": user_question}
        ]
    )
    final_answer = answer_res.choices[0].message.content

        # ================= 第四部分：AIGC 辅教闭环 (Mermaid 高级版) =================
    aigc_prompt_request = f"""
    你是一位顶级的师范生职业发展导师与教育行业排版专家。老师目前的教学痛点是：{user_question}。
    
    请针对该痛点，为这位中职师范生生成一份专属的【个人能力提升路径图】。
    
    **思维导图要求：**
    1. **三个核心维度**：必须包含【诊断缺失能力】、【理论提升】、【实操落地】。
    2. **专业文案**：使用中职教育专业术语，语言要温暖、专业、具有指导性（每个节点不超过15个字）。
    3. **美观与配色**：使用 Mermaid 的 classDef 语法为不同层级上色。
    
    **必须严格遵守的 Mermaid 语法铁律**：
    1. 必须是纯 Mermaid 代码，只使用 `graph TD` 语法。
    2. 节点文字必须用双引号包裹，例如：`A["诊断缺失能力"]`。
    3. 绝对不能包含任何 markdown 标记（如 ```mermaid），只返回纯代码。
    
    **【经典优秀参考示例】：**
    graph TD
        classDef root fill:#4A90E2,stroke:#fff,stroke-width:2px,color:#fff;
        classDef issue fill:#FF6B6B,stroke:#fff,stroke-width:1px,color:#fff;
        classDef theory fill:#38B2AC,stroke:#fff,stroke-width:1px,color:#fff;
        classDef practice fill:#ED8936,stroke:#fff,stroke-width:1px,color:#fff;
    
        Root["师范生能力提升路径"]:::root
        Root --> A["诊断缺失能力"]:::issue
        Root --> B["理论提升"]:::theory
        Root --> C["实操落地"]:::practice
        
        A --> A1["缺乏班级管理能力"]
        A --> A2["缺乏心理辅导技巧"]
        
        B --> B1["研读《中等职业教育学》"]
        B --> B2["学习非暴力沟通理论"]
        
        C --> C1["设计一节主题班会"]
        C --> C2["建立学生心理档案"]
    """
    
    image_prompt_res = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": aigc_prompt_request}],
        temperature=0.2
    )

    # 提取纯 Mermaid 代码并清洗
    mermaid_code = image_prompt_res.choices[0].message.content.strip().replace("```mermaid", "").replace("```", "").strip()
    print(f"\n【后台日志】AIGC 生成的提升路径图代码:\n{mermaid_code}")

    # 存入记忆
    session_memory[session_id].append({"role": "assistant", "content": final_answer})

    return {
        "generated_cypher": ai_cypher,
        "graph_data": graph_data,
        "ai_answer": final_answer,
        "mermaid_code": mermaid_code  
    }
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)