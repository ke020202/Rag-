import streamlit as st
import time
from rag import RagService
import config_data as config


# 标题
st.title("RAG智能客服")
st.divider() # 分割线

if "rag" not in st.session_state:
    st.session_state["rag"]=RagService()

if "message" not in st.session_state:
    st.session_state["message"]=[{"role":"assistant","content":"您好！我是RAG智能客服，有什么可以帮助您的吗？"}]

for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 在页面最下方提供用户输入栏
prompt=st.chat_input()

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role":"user","content":prompt})

    ai_res_list=[]
    with st.spinner("正在思考..."):
        # 模拟AI回复
        res_stream=st.session_state["rag"].chain.stream({"input":prompt},config=config.session_config)

        response = st.chat_message("assistant").write_stream(res_stream)
        st.session_state["message"].append({"role":"assistant","content":response})
