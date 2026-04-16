from langchain_chroma import Chroma
import config_data as config

class VectorStoreService(object):
    def __init__(self,embedding):
        self.embedding=embedding
        self.vector_store=Chroma(
            collection_name=config.collection_name, # 数据库的表名
            embedding_function=self.embedding, # 模型对象
            persist_directory=config.persist_directory # 数据库文件的存储路径
        )
    
    # 构建向量检索器，
    def get_retriever(self):
        """ 返回向量检索器，方便加入chain """
        # 返回一个向量检索器对象,每次检索返回3条结果
        return self.vector_store.as_retriever(search_kwargs={"k":config.similarity_threshold}) 
        
if __name__=="__main__":
    from langchain_community.embeddings import DashScopeEmbeddings
    retireve=VectorStoreService(DashScopeEmbeddings(model="text-embedding-v4")).get_retriever()
    res=retireve.invoke("我一米七，尺寸推荐")
    print(res)