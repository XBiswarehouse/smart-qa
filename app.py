from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from routers import routers
from core.state import set_knowledge_bases, get_kb_ids, get_kb_count

app = FastAPI(title="智能企业知识库助手")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化全局状态
set_knowledge_bases({})

print(f"🚀 服务启动，当前知识库数量: {get_kb_count()}")
print(f"知识库列表: {get_kb_ids()}")

# 注册所有路由
for router in routers:
    app.include_router(router)

# 静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    print(f"✅ 静态文件目录已挂载: {static_dir}")
else:
    print(f"❌ 静态文件目录不存在: {static_dir}")

# 获取 index.html 的绝对路径
index_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
print(f"📄 index.html 路径: {index_path}")
print(f"📄 文件是否存在: {os.path.exists(index_path)}")

@app.get("/")
async def index():
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"error": "index.html 不存在", "path": index_path}