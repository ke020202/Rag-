from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
from file_history_store import get_history
from vector_stores import VectorStoreService
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_models.tongyi import ChatTongyi

def print_prompt(prompt):
    print("="*20)
    print(prompt.to_string())
    print("="*20)
    return prompt

class RagService(object):
    def __init__(self):
        self.vector_service=VectorStoreService(
            embedding=DashScopeEmbeddings(model=config.embedding_model)
        )
        self.prompt_template=ChatPromptTemplate.from_messages(
            [
                ("system", "以我提供的已知参考资料为主，"
                "简洁和专业的回答用户问题。参考资料:{context}。"), # 参考资料
                ("system","并且我提供用户的对话历史记录如下："),
                MessagesPlaceholder("history"), # 历史记录占位符，后续会被替换成实际的历史记录
                ("user", "请回答用户提问：{input}") # 用户输入
            ]
        )

        self.chat_model=ChatTongyi(model=config.chat_model)
        self.chain=self.__get_chain()
    
    def __get_chain(self):
        """ 获取最终的执行链表 """
        retriever=self.vector_service.get_retriever()

        # 格式化检索到的文档列表
        def format_document(docs:list[Document]):
            if not docs:
                return "无相关资料"
            formatted_str=""
            for doc in docs:
                formatted_str+=f"文档内容：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"
            return formatted_str
        
        def format_for_retriever(value:dict)->str:
            """ 从输入中提取用户问题，供检索器使用 """
            return value["input"]
        
        def format_for_prompt_template(value):
            """ {input,context,history} """
            new_value={}
            new_value["input"]=value["input"]["input"] # 用户输入
            new_value["context"]=value["context"] # 检索到的文档内容
            new_value["history"]=value["input"]["history"] # 历史消息记录
            return new_value

        chain=(
            {
                "input":RunnablePassthrough(),
                "context":RunnableLambda(format_for_retriever) | retriever | format_document
            } | RunnableLambda(format_for_prompt_template) | self.prompt_template | print_prompt | self.chat_model | StrOutputParser()
        )

        conversation_chain=RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history"
        )

        return conversation_chain
    
if __name__=="__main__":
    # session id 配置
    session_config={
        "configurable":{
            "session_id":"user_001"
        }
    }

    res=RagService().chain.invoke({"input":"我一米七，尺寸推荐"},session_config)
    print(res)