import json
import redis
import config

class MemoryManager:
    """记忆管理器 - 短期+长期+向量"""
    
    def __init__(self, user_id: str, redis_client=None):
        self.user_id = user_id
        self.redis_client = redis_client or redis.Redis(
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            db=config.REDIS_DB,
            decode_responses=True
        )
        
        # 短期记忆key（存最近对话）
        self.short_term_key = f"memory:short:{user_id}"
        # 长期记忆key（存用户画像）
        self.long_term_key = f"memory:long:{user_id}"
    
    def add_conversation(self, user_input: str, ai_response: str):
        """添加对话到短期记忆"""
        # 存到 Redis 列表，只保留最近10条
        self.redis_client.lpush(
            self.short_term_key,
            json.dumps({"user": user_input, "ai": ai_response})
        )
        self.redis_client.ltrim(self.short_term_key, 0, 9)
    
    def get_short_term(self) -> str:
        """获取短期记忆"""
        items = self.redis_client.lrange(self.short_term_key, 0, -1)
        if not items:
            return ""
        
        context = []
        for item in items:
            data = json.loads(item)
            context.append(f"用户: {data['user']}\nAI: {data['ai']}")
        
        return "\n".join(context)
    
    def save_long_term(self, key: str, value: str):
        """保存长期记忆"""
        self.redis_client.hset(self.long_term_key, key, value)
    
    def get_long_term(self, key: str) -> str:
        """获取长期记忆"""
        return self.redis_client.hget(self.long_term_key, key) or ""
    
    def get_all_long_term(self) -> dict:
        """获取所有长期记忆"""
        return self.redis_client.hgetall(self.long_term_key)
    
    def get_context(self, current_question: str) -> str:
        """获取完整上下文"""
        parts = []
        
        # 长期记忆
        long_term = self.get_all_long_term()
        if long_term:
            parts.append("用户信息：")
            for k, v in long_term.items():
                parts.append(f"- {k}: {v}")
        
        # 短期记忆
        short_term = self.get_short_term()
        if short_term:
            parts.append(f"\n最近对话：\n{short_term}")
        
        return "\n".join(parts)