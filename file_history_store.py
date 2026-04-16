import os
import json
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
from typing import Sequence


def get_history(session_id):
    """根据会话id，获取对应的历史记录存储对象"""
    return FileChatMessageHistoryStore(session_id=session_id,storage_path="./chat_history")


class FileChatMessageHistoryStore(BaseChatMessageHistory):
    def __init__(self,session_id,storage_path):
        self.session_id=session_id # 会话id
        self.storage_path=storage_path # 不同id的存储文件，所在的文件夹路径
        # 完整的文件路径
        self.file_path=os.path.join(self.storage_path,self.session_id)
        # 确保文件夹存在
        os.makedirs(os.path.dirname(self.file_path),exist_ok=True)
    
    def add_message(self,messages:Sequence[BaseMessage])->None:
        # Sqeuence序列 类似list\tuple等，表示一系列消息对象
        all_messages=list(self.messages) # 已有的消息列表
        all_messages.extend(messages) # 新的和已有的融合成一个list
        # 将消息对象转换成字典列表，方便json序列化
        new_message=[message_to_dict(message) for message in all_messages]
        
        # 将数据写入文件
        with open(self.file_path,"w",encoding="utf-8") as f:
            json.dump(new_message,f)
    
    @property # 让一个 “方法”，用起来像 “属性” 一样。
    def messages(self) -> list[BaseMessage]:
        # 从文件中读取,当前文件内: list[字典]
        try:
            with open(self.file_path,"r",encoding="utf-8") as f:
                messages_data=json.load(f)
                return messages_from_dict(messages_data)
        except (FileNotFoundError,json.JSONDecodeError):
            """当以历史纪录文件存在但内容为空，或损坏时，例如手动清空文件或写入不完整，JSON.load(F)会抛出JSONDecoderERROR，导致系统崩溃"""
            return [] # 如果文件不存在，返回一个空列表
    
    def clear(self)->None:
        # 删除文件
        with open(self.file_path,"w",encoding="utf-8") as f:
            json.dump([],f) # 写入一个空列表，清空历史记录