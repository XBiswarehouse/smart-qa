from .kb import router as kb_router
from .chat import router as chat_router
from .system import router as system_router

routers = [kb_router, chat_router, system_router]

print("✅ 路由模块加载完成")
print(f"   - kb_router: {kb_router.prefix}")
print(f"   - chat_router: {chat_router.prefix}")
print(f"   - system_router: {system_router.prefix}")