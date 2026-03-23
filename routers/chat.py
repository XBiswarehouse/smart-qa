from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os

import config
from core.memory_manager import MemoryManager
from core.agent_executor import AgentExecutor
from core.llm import get_llm
from core.state import get_knowledge_bases, get_kb_ids

router = APIRouter(prefix="/chat", tags=["聊天"])

# 不要在这里获取！删掉下面这行
# knowledge_bases = get_knowledge_bases()

# ==================== 根据配置选择 Redis 或内存 ====================
if config.USE_REDIS:
    import redis
    redis_client = redis.Redis(
        host=config.REDIS_HOST,
        port=config.REDIS_PORT,
        db=config.REDIS_DB,
        decode_responses=True
    )
else:
    # 内存版 Redis
    class MemoryRedis:
        def __init__(self):
            self._data = {}
            self._lists = {}
            self._hashes = {}
        
        def set(self, key, value):
            self._data[key] = value
            return True
        
        def get(self, key):
            return self._data.get(key)
        
        def setex(self, key, seconds, value):
            self._data[key] = value
            return True
        
        def incr(self, key):
            val = self._data.get(key, 0)
            val = int(val) + 1
            self._data[key] = str(val)
            return val
        
        def expire(self, key, seconds):
            return True
        
        def delete(self, key):
            if key in self._data:
                del self._data[key]
            if key in self._lists:
                del self._lists[key]
            if key in self._hashes:
                del self._hashes[key]
            return 1
        
        def lpush(self, key, value):
            if key not in self._lists:
                self._lists[key] = []
            self._lists[key].insert(0, value)
            return len(self._lists[key])
        
        def lrange(self, key, start, end):
            if key not in self._lists:
                return []
            return self._lists[key][start:end+1]
        
        def ltrim(self, key, start, end):
            if key in self._lists:
                self._lists[key] = self._lists[key][start:end+1]
            return True
        
        def hset(self, key, field, value):
            if key not in self._hashes:
                self._hashes[key] = {}
            self._hashes[key][field] = value
            return 1
        
        def hget(self, key, field):
            return self._hashes.get(key, {}).get(field)
        
        def hgetall(self, key):
            return self._hashes.get(key, {})
        
        def ping(self):
            return True
    
    redis_client = MemoryRedis()
# ================================================================

# Agent 实例
agent = AgentExecutor()


class ChatRequest(BaseModel):
    user_id: str
    kb_id: str
    message: str


def load_prompt(prompt_name: str) -> str:
    """加载提示词文件"""
    prompt_path = os.path.join(config.PROMPTS_DIR, f"{prompt_name}.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()


@router.post("")
async def chat(req: ChatRequest):
    """智能问答（非流式）"""
    # 每次使用时获取最新状态
    knowledge_bases = get_knowledge_bases()
    
    print(f"💬 收到问题: {req.message[:50]}..., 知识库: {req.kb_id}")
    print(f"当前知识库列表: {list(knowledge_bases.keys())}")
    
    if req.kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail=f"知识库不存在: {req.kb_id}")
    
    # 1. 限流检查
    rate_key = f"rate:{req.user_id}"
    count = redis_client.incr(rate_key)
    if count == 1:
        redis_client.expire(rate_key, 60)
    if count > config.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")
    
    # 2. 获取用户记忆
    memory = MemoryManager(req.user_id, redis_client)
    context = memory.get_context(req.message)
    
    # 3. RAG 检索
    kb = knowledge_bases[req.kb_id]["rag"]
    docs = kb.search(req.message)
    
    # 4. 构建最终上下文
    rag_context = "\n\n".join(docs) if docs else ""
    full_context = f"{context}\n\n相关文档：\n{rag_context}" if rag_context else context
    
    # 5. Agent 执行
    result = await agent.run(req.message, full_context)
    
    # 6. 保存记忆
    memory.add_conversation(req.message, result["answer"])
    
    return {
        "answer": result["answer"],
        "kb_id": req.kb_id
    }


@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """智能问答（流式输出）"""
    # 每次使用时获取最新状态
    knowledge_bases = get_knowledge_bases()
    
    print(f"💬 流式问题: {req.message[:50]}..., 知识库: {req.kb_id}")
    print(f"当前知识库列表: {list(knowledge_bases.keys())}")
    
    if req.kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail=f"知识库不存在: {req.kb_id}")
    
    # 1. 限流检查
    rate_key = f"rate:{req.user_id}"
    count = redis_client.incr(rate_key)
    if count == 1:
        redis_client.expire(rate_key, 60)
    if count > config.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")
    
    # 2. 获取用户记忆
    memory = MemoryManager(req.user_id, redis_client)
    context = memory.get_context(req.message)
    
    # 3. RAG 检索
    kb = knowledge_bases[req.kb_id]["rag"]
    docs = kb.search(req.message)
    
    # 4. 构建最终上下文
    rag_context = "\n\n".join(docs) if docs else ""
    full_context = f"{context}\n\n相关文档：\n{rag_context}" if rag_context else context
    
    # 5. 构建 prompt
    qa_prompt = load_prompt("qa")
    final_prompt = qa_prompt.format(
        context=full_context if full_context else "无相关资料",
        question=req.message
    )
    
    # 6. 流式调用智谱
    llm = get_llm(temperature=0.3, streaming=True)
    
    async def generate():
        full_answer = ""
        async for chunk in llm.astream(final_prompt):
            content = chunk.content
            full_answer += content
            yield content
        
        # 保存记忆
        memory.add_conversation(req.message, full_answer)
    
    return StreamingResponse(generate(), media_type="text/plain")