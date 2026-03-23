from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import uuid
import os
from typing import Optional

import config
from core.rag_engine import RAGEngine
from core.state import get_knowledge_bases, add_knowledge_base, remove_knowledge_base,clear_all

router = APIRouter(prefix="/kb", tags=["知识库"])

# 不要在这里获取！删掉下面这行
# kb_store = get_knowledge_bases()


class CreateKBRequest(BaseModel):
    name: str
    description: Optional[str] = None


@router.post("/create")
async def create_knowledge_base(req: CreateKBRequest):
    """创建知识库"""
    kb_id = str(uuid.uuid4())
    
    print(f"📝 创建知识库: {req.name}, ID: {kb_id}")
    
    # 每次使用时获取最新状态
    kb_store = get_knowledge_bases()
    print(f"创建前知识库数量: {len(kb_store)}")
    
    # 创建知识库文件夹
    kb_dir = os.path.join(config.UPLOAD_DIR, kb_id)
    os.makedirs(kb_dir, exist_ok=True)
    
    kb_data = {
        "id": kb_id,
        "name": req.name,
        "description": req.description,
        "rag": RAGEngine(kb_id)
    }
    
    add_knowledge_base(kb_id, kb_data)
    
    print(f"创建后知识库数量: {len(get_knowledge_bases())}")
    
    return {
        "kb_id": kb_id,
        "name": req.name,
        "description": req.description,
        "message": "知识库创建成功"
    }


@router.get("/list")
async def list_knowledge_bases():
    """获取所有知识库列表"""
    # 每次使用时获取最新状态
    kb_store = get_knowledge_bases()
    # clear_all()
    print(f"📋 获取知识库列表，当前数量: {len(kb_store)}")
    
    result = []
    for kb_id, kb in kb_store.items():
        upload_dir = os.path.join(config.UPLOAD_DIR, kb_id)
        documents = os.listdir(upload_dir) if os.path.exists(upload_dir) else []
        result.append({
            "kb_id": kb_id,
            "name": kb["name"],
            "description": kb.get("description", ""),
            "documents_count": len(documents)
        })
    
    return {"knowledge_bases": result}


@router.post("/{kb_id}/upload")
async def upload_document(kb_id: str, file: UploadFile = File(...)):
    """上传文档"""
    # 每次使用时获取最新状态
    kb_store = get_knowledge_bases()
    
    if kb_id not in kb_store:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    print(f"📄 上传文档到知识库: {kb_id}, 文件: {file.filename}")
    
    # 读取文件内容
    content = await file.read()
    
    # 解析文件
    filename = file.filename
    ext = filename.split(".")[-1].lower()
    
    if ext in ["txt", "md"]:
        try:
            text = content.decode("utf-8")
        except:
            text = content.decode("gbk", errors="ignore")
    elif ext == "pdf":
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(content))
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except ImportError:
            raise HTTPException(400, "请安装 pypdf: pip install pypdf")
    else:
        raise HTTPException(400, f"不支持的文件类型: {ext}")
    
    if not text.strip():
        raise HTTPException(400, "文件内容为空或无法解析")
    
    # 切分并存储
    kb = kb_store[kb_id]["rag"]
    chunks = kb.split_text(text)
    chunk_count = kb.add_texts(chunks)
    
    # 保存原始文件
    file_path = os.path.join(config.UPLOAD_DIR, kb_id, filename)
    with open(file_path, "wb") as f:
        f.write(content)
    
    print(f"✅ 上传完成: {filename}, 切分成 {chunk_count} 个文档块")
    
    return {
        "filename": filename,
        "chunks": chunk_count,
        "message": "上传成功"
    }


@router.get("/{kb_id}/info")
async def get_kb_info(kb_id: str):
    """知识库信息"""
    kb_store = get_knowledge_bases()
    
    if kb_id not in kb_store:
        raise HTTPException(404, "知识库不存在")
    
    upload_dir = os.path.join(config.UPLOAD_DIR, kb_id)
    documents = os.listdir(upload_dir) if os.path.exists(upload_dir) else []
    
    return {
        "kb_id": kb_id,
        "name": kb_store[kb_id]["name"],
        "description": kb_store[kb_id]["description"],
        "documents": documents,
        "documents_count": len(documents)
    }


@router.delete("/{kb_id}")
async def delete_knowledge_base(kb_id: str):
    """删除知识库"""
    kb_store = get_knowledge_bases()
    
    if kb_id not in kb_store:
        raise HTTPException(404, "知识库不存在")
    
    import shutil
    upload_dir = os.path.join(config.UPLOAD_DIR, kb_id)
    vector_dir = os.path.join(config.VECTOR_DB_DIR, kb_id)
    
    if os.path.exists(upload_dir):
        shutil.rmtree(upload_dir)
    if os.path.exists(vector_dir):
        shutil.rmtree(vector_dir)
    
    remove_knowledge_base(kb_id)
    
    return {"message": f"知识库 {kb_id} 已删除"}