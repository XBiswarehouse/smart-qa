from langchain_community.chat_models import ChatZhipuAI
import config

def get_llm(temperature: float = 0.3, streaming: bool = False):
    """获取智谱 LLM 实例"""
    return ChatZhipuAI(
        api_key=config.ZHIPU_API_KEY,
        model=config.ZHIPU_MODEL,
        temperature=temperature,
        streaming=streaming
    )