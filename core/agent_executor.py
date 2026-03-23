from langchain.agents import create_tool_calling_agent, AgentExecutor as LangChainAgentExecutor
from langchain.prompts import ChatPromptTemplate
import config
from tools import ALL_TOOLS
from .llm import get_llm

class AgentExecutor:
    """Agent执行器 - 自动决定用哪个工具"""
    
    def __init__(self):
        self.llm = get_llm(temperature=0.3)
        self.tools = ALL_TOOLS
        self.agent = None
        self.executor = None
        
    def _ensure_initialized(self):
        """确保Agent已初始化"""
        if not self.agent:
            prompt = ChatPromptTemplate.from_messages([
                ("system", "你是智能助手，可以使用工具完成任务"),
                ("user", "{input}"),
                ("placeholder", "{agent_scratchpad}")
            ])
            
            self.agent = create_tool_calling_agent(
                self.llm,
                self.tools,
                prompt
            )
            self.executor = LangChainAgentExecutor(
                agent=self.agent,
                tools=self.tools,
                verbose=True,
                max_iterations=3
            )
    
    async def run(self, question: str, context: str = "") -> dict:
        """执行Agent"""
        self._ensure_initialized()
        
        # 构建输入
        full_input = f"{context}\n\n用户问题：{question}" if context else question
        
        result = await self.executor.ainvoke({"input": full_input})
        
        return {
            "answer": result["output"],
            "used_tools": True
        }