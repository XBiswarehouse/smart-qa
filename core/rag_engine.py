import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import ZhipuAIEmbeddings  # 智谱 embeddings
from langchain_community.vectorstores import Chroma
import config
from .llm import get_llm

class RAGEngine:
    """RAG引擎 - 文档存储和检索"""
    
    def __init__(self, kb_id: str):
        self.kb_id = kb_id
        self.vector_dir = os.path.join(config.VECTOR_DB_DIR, kb_id)
        self.vectorstore = None
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP
        )
        # 智谱 embeddings
        self.embeddings = ZhipuAIEmbeddings(
            api_key=config.ZHIPU_API_KEY
        )
        
        # 如果已有向量库，加载
        if os.path.exists(self.vector_dir):
            self.vectorstore = Chroma(
                embedding_function=self.embeddings,
                persist_directory=self.vector_dir
            )
    
    def add_texts(self, texts: list) -> int:
        """添加文本到向量库"""
        if not self.vectorstore:
            self.vectorstore = Chroma.from_texts(
                texts,
                self.embeddings,
                persist_directory=self.vector_dir
            )
        else:
            self.vectorstore.add_texts(texts)
        
        self.vectorstore.persist()
        return len(texts)
    
    def search(self, question: str, k: int = config.SEARCH_K) -> list:
        """搜索相关文档"""
        if not self.vectorstore:
            return []
        
        docs = self.vectorstore.similarity_search(question, k=k)
        return [doc.page_content for doc in docs]
    
    def split_text(self, text: str) -> list:
        """切分文本"""
        return self.splitter.split_text(text)