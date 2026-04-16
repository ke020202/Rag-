# 知识库
import os
import hashlib
import config_data as config
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime

def check_md5(md5_str):
    """检查传入的MD5是否存在于知识库中"""
    if not os.path.exists(config.md5_path):
        # 文件不存在，则肯定没有处理过这个md5
        open(config.md5_path,"w",encoding="utf-8").close()
        return False
    else:
        for line in open(config.md5_path,"r",encoding="utf-8"):
            line=line.strip() # 去除字符串前后的空格和回车
            if line==md5_str:
                return True
        return False
    

def save_md5(md5_str):
    """将新的MD5保存到知识库中"""
    with open(config.md5_path,'a',encoding="utf-8") as f:
        f.write(md5_str+'\n')

def get_string_md5(input_str,encoding="utf-8"):
    """将传入的字符串转化为md5字符串"""
    # 将字符串转化为bytes字符串
    str_bytes=input_str.encode(encoding)
    # 创建md5对象
    md5_obj=hashlib.md5() # 得到md5对象
    md5_obj.update(str_bytes) # 更新md5对象
    md5_hex=md5_obj.hexdigest() # 获取md5的十六进制字符串
    return md5_hex


class KnowledgeBase:
    def __init__(self):
        # 确保向量数据库的存储目录存在
        os.makedirs(config.persist_directory,exist_ok=True)

        # 向量存储的实例，Chroma向量库的对象
        self.chroma=Chroma(
            collection_name=config.collection_name, # 数据库的表名
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"), # 模型对象
            persist_directory=config.persist_directory # 数据库文件的存储路径
        ) 
        self.spliter=RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size, # 每个文本块的大小
            chunk_overlap=config.chunk_overlap, # 文本块之间的重叠部分大小
            separators=config.separators, # 文本分割的分隔符列表
            length_function=len,    # 计算文本长度的函数，这里使用内置的len函数
        ) # 文本分割器的对象

    def upload_by_str(self,data,filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""
        md5_hex=get_string_md5(data) # 获取字符串的md5值
        if check_md5(md5_hex):
            return "该文本已经存在于知识库中，无需重复上传"
        if len(data)>config.max_split_char_number:
            # 只有当文本长度大于设定的最小字符数时，才进行文本分割
            knowledge_chunks=self.spliter.split_text(data) # 对文本进行分割，得到文本块列表
        else:
            knowledge_chunks=[data] # 如果文本长度不大于设定的最小字符数，则直接将整个文本作为一个块
        
        # 
        metadata={
            "filename":filename, # 文件名
            "create_time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"), # 创建时间
            "operator":"hhh"
        }
        # 将文本块列表存入向量数据库中
        self.chroma.add_texts(
            knowledge_chunks, # 文本块列表.
            # 元数据列表，每个文本块对应一个元数据
            metadatas=[metadata for _ in knowledge_chunks], 
        )
        save_md5(md5_hex) # 将新的md5保存到知识库中
        return "文本上传成功！"

if __name__=="__main__":
    service=KnowledgeBase()
    r=service.upload_by_str("这是一个测试文本","test.txt")
    print(r)