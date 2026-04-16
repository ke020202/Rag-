import os

# 获取当前脚本所在目录作为基础目录 (即 rag案例 文件夹)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
md5_path = os.path.join(BASE_DIR, "md5.text")

# Chroma向量数据库的配置
collection_name="rag_collection" # 数据库的表名
persist_directory=os.path.join(BASE_DIR, "chroma_db") # 数据库文件的存储路径

# Spliter 文本分割的配置
chunk_size=1000 # 每个文本块的大小
chunk_overlap=100 # 文本块之间的重叠部分大小
separators=["\n\n", "\n", ",", " ",".","。","，"] # 文本分割的分隔符列表
max_split_char_number=1000 # 进行文本分割的文本的最小字符数

# 相似度检索
similarity_threshold=2 # 检索返回匹配的文档数量

embedding_model="text-embedding-v4" # 向量化模型的名称

chat_model="qwen3-max" # 聊天模型的名称

session_config={
    "configurable":{
        "session_id":"rag_session",
    }
}