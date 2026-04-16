"""
基于streamlit完成web网页上传服务
streamlit 当web界面元素发生变化，则代码重新执行一遍
"""
import time
import streamlit as st
from knowledge_base import KnowledgeBase

# 添加网页标题
st.title("知识库更新服务")

uploader_file=st.file_uploader(
    "上传文件",
    type=["txt"],
    accept_multiple_files=False, # 不允许上传多个文件
)

if "service" not in st.session_state: # 创建知识库服务的实例,自创建一次
    st.session_state.service=KnowledgeBase()

if uploader_file is not None:
    file_name=uploader_file.name
    file_type=uploader_file.type
    file_size=uploader_file.size/1024 # 转换为KB

    st.subheader(f"文件名: {file_name}")
    st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")

    # 修复：用标准文件对象的 .read() 替代废弃的 get_value()
    text = uploader_file.read().decode("utf-8")  # 将字节流转换为字符串

    # 在上传过程中显示一个加载动画
    with st.spinner("正在上传文件到知识库..."):
        time.sleep(1) # 模拟上传过程中的等待时间
        result=st.session_state.service.upload_by_str(text,file_name) # 将文本上传到知识库中
        st.write(result) # 显示上传结果


"""
conda activate itheima_AItest
streamlit run app_file_uploader.py
"""
#     streamlit run app_file_uploader.py