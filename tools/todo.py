from langchain.tools import tool

@tool
def create_todo(task: str, priority: str = "普通") -> str:
    """
    创建待办事项
    参数 task: 待办内容
    参数 priority: 优先级（高/中/普通）
    """
    # 这里模拟保存待办
    return f"已创建待办：{task}，优先级：{priority}"