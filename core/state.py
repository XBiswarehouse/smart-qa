"""全局状态管理 - 支持持久化到文件"""
import json
import os
import threading

STATE_FILE = "knowledge_bases.json"

_lock = threading.Lock()
_knowledge_bases = None


def _load_from_file():
    """从文件加载知识库"""
    global _knowledge_bases
    print(f"🔍 尝试加载文件: {STATE_FILE}")
    print(f"文件是否存在: {os.path.exists(STATE_FILE)}")
    
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"📄 文件内容: {data}")
                
                _knowledge_bases = {}
                for kb_id, kb_data in data.items():
                    from core.rag_engine import RAGEngine
                    _knowledge_bases[kb_id] = {
                        "id": kb_data["id"],
                        "name": kb_data["name"],
                        "description": kb_data.get("description", ""),
                        "rag": RAGEngine(kb_id)
                    }
            print(f"✅ 已加载 {len(_knowledge_bases)} 个知识库")
        except Exception as e:
            print(f"❌ 加载知识库失败: {e}")
            _knowledge_bases = {}
    else:
        print("⚠️ 文件不存在，初始化空字典")
        _knowledge_bases = {}

def _save_to_file():
    """保存知识库到文件"""
    try:
        data = {}
        for kb_id, kb in _knowledge_bases.items():
            data[kb_id] = {
                "id": kb["id"],
                "name": kb["name"],
                "description": kb.get("description", "")
            }
        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"保存知识库失败: {e}")


def get_knowledge_bases():
    """获取知识库字典（全局单例）"""
    global _knowledge_bases
    print(f"🔍 get_knowledge_bases 被调用，当前 _knowledge_bases = {_knowledge_bases}")
    
    if _knowledge_bases is None:
        print("🔍 _knowledge_bases 是 None，开始加载...")
        with _lock:
            if _knowledge_bases is None:
                _load_from_file()
    else:
        print(f"🔍 _knowledge_bases 已存在，共 {len(_knowledge_bases)} 个")
    
    return _knowledge_bases

def set_knowledge_bases(kb_dict):
    """设置知识库字典"""
    global _knowledge_bases
    with _lock:
        _knowledge_bases = kb_dict
        _save_to_file()


def add_knowledge_base(kb_id, kb_data):
    """添加知识库"""
    kb_store = get_knowledge_bases()
    with _lock:
        kb_store[kb_id] = kb_data
        _save_to_file()


def remove_knowledge_base(kb_id):
    """删除知识库"""
    kb_store = get_knowledge_bases()
    with _lock:
        if kb_id in kb_store:
            del kb_store[kb_id]
            _save_to_file()


def clear_all():
    """清空所有知识库"""
    global _knowledge_bases
    with _lock:
        _knowledge_bases = {}
        if os.path.exists(STATE_FILE):
            os.remove(STATE_FILE)


def get_kb_count():
    """获取知识库数量"""
    return len(get_knowledge_bases())


def get_kb_ids():
    """获取所有知识库ID"""
    return list(get_knowledge_bases().keys())