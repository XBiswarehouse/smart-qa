from langchain.tools import tool

@tool
def query_db(sql: str) -> str:
    """
    查询数据库
    参数 sql: SQL查询语句
    """
    # 这里模拟查询数据库
    return f"查询结果：模拟数据"