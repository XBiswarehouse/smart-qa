from langchain.tools import tool

@tool
def get_weather(city: str) -> str:
    """
    查询城市天气
    参数 city: 城市名，如"北京"
    """
    # 这里模拟调用天气API
    weather_data = {
        "北京": "晴天，25度",
        "上海": "下雨，20度",
        "深圳": "多云，28度"
    }
    return weather_data.get(city, f"{city}天气数据暂不可用")