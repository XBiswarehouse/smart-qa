from langchain.tools import tool

@tool
def send_email(recipient: str, subject: str, content: str) -> str:
    """
    发送邮件
    参数 recipient: 收件人邮箱
    参数 subject: 邮件主题
    参数 content: 邮件内容
    """
    # 这里模拟发送邮件
    return f"已发送邮件给 {recipient}，主题：{subject}"