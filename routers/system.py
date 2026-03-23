from fastapi import APIRouter
import redis
import config

router = APIRouter(prefix="/system", tags=["系统"])

# Redis 连接
redis_client = redis.Redis(
    host=config.REDIS_HOST,
    port=config.REDIS_PORT,
    db=config.REDIS_DB,
    decode_responses=True
)

@router.get("/health")
async def health():
    """健康检查"""
    # 检查 Redis 是否可用
    try:
        redis_client.ping()
        redis_status = "ok"
    except:
        redis_status = "error"
    
    return {
        "status": "ok",
        "redis": redis_status
    }

@router.get("/stats")
async def get_stats():
    """系统统计"""
    # 这里可以添加更多统计信息
    return {
        "redis_connected": redis_client.ping(),
        "rate_limit_config": f"{config.RATE_LIMIT_PER_MINUTE}次/分钟"
    }