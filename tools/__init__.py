from .weather import get_weather
from .email import send_email
from .todo import create_todo
from .database import query_db

# 所有工具列表
ALL_TOOLS = [get_weather, send_email, create_todo, query_db]