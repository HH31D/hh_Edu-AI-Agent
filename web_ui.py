import streamlit as st
import requests
import os

# ================= 1. 页面基础设置 =================
st.set_page_config(
    page_title="中职师范生能力智能诊断",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ================= 2. 自定义 CSS 样式 =================
custom_css = """
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .title-text {
        background: -webkit-linear-gradient(45deg, #4A90E2, #8E44AD);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.5rem;
        margin-bottom: 0px;
    }
    .sidebar-card {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #4A90E2;
        margin-bottom: 10px;
        color: #333;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .stChatMessage {
        border-radius: 15px;
        padding: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ================= 3. 顶部标题区 =================
st.markdown('<h1 class="title-text">🎓 中职师范生能力智能诊断</h1>', unsafe_allow_html=True)
st.markdown("基于《中等职业教育专业师范生教师职业能力标准》与 **Graph RAG** 技术，为您提供权威诊断。")
st.divider()

# ================= 4. 侧边栏设计 =================
with st.sidebar:
    # 使用自适应宽度，防止撑爆侧边栏
    try:
        st.image("1.png", use_container_width=True)
    except Exception:
        st.markdown("### 🎓 智教棱镜")
        
    st.title("系统面板")
    st.markdown('<div class="sidebar-card"><b>⚙️ 后端服务</b><br>FastAPI + Pydantic</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-card"><b>🧠 大模型引擎</b><br>DeepSeek (Graph RAG)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-card"><b>🕸️ 知识底座</b><br>Neo4j 国家标准图谱</div>', unsafe_allow_html=True)
    
    st.divider()
    st.info("💡 **使用指南**\n\n您可以描述在教学中的真实困境，例如：\n* 学生上课睡觉叫不醒怎么办？\n* 实训课上学生不按规程操作怎么管？\n* 学生当众顶撞老师如何应对？")

# ================= 5. 状态管理 =================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "您好！我是您的职教智能助手。请告诉我您目前遇到的教学困境，我将基于国家政策标准为您进行诊断。"}
    ]
if "session_id" not in st.session_state:
    st.session_state.session_id = "teacher_zhongzhi_001"

# ================= 6. 渲染历史聊天 =================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ================= 7. 接收用户输入 =================
if prompt := st.chat_input("请描述您遇到的教学痛点..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("🔍 AI 专家正在查阅图谱，生成诊断报告..."):
            
            # 🚀 环境判断逻辑（已修复缩进，放在 spinner 内部）
            env_type = os.environ.get("RUN_ENV", "local")
            if env_type == "docker":
                url = "http://host.docker.internal:8000/ask"
            else:
                url = "http://127.0.0.1:8000/ask"
            
            payload = {"question": prompt, "session_id": st.session_state.session_id}
            
            try:
                response = requests.post(url, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("ai_answer", "未获取到回答")
                    
                    st.markdown(answer)
                # 🚀 新增：AIGC 生成 Mermaid 思维导图
                    if "mermaid_code" in data:
                        st.divider() 
                        st.markdown("### 🎨 AIGC 辅教物料：专属能力提升路径图")
                        st.caption("✨ 由大模型根据您的痛点，自动生成的师范生进阶指南")
                        
                        # 渲染漂亮的思维导图
                        st.markdown(f"```mermaid\n{data.get('mermaid_code')}\n```")
                        
                        st.success("✅ 建议您将这份路径图保存在手机里，作为近期的自我提升计划！")
                    
                    with st.expander("🛠️ 查看底层 Graph RAG 推理详情"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.caption("大模型自动生成的 Cypher 代码")
                            st.code(data.get('generated_cypher'), language='cypher')
                        with col2:
                            st.caption("国家标准图谱召回的客观事实")
                            st.success(data.get('graph_data'))
                    
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error(f"后端处理失败，状态码: {response.status_code}")
            except Exception as e:
                st.error(f"🔌 无法连接到后端，请确认服务已启动。报错: {e}")