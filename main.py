import requests
import json
import re
import os
from typing import Dict, Any, List, Optional
from llm_client import LLMClient

class WeatherAgent:
    def __init__(self):
        # 初始化LLM客户端
        llm_api_key = os.getenv("GuiJiLiuDongAPIKEY")
        if not llm_api_key:
            # 如果环境变量未设置，使用默认密钥
            llm_api_key = "sk-xgzbpdrdwnywiggikllkehfcokafzpnsmkpvtitffzdefsbm"
            print("⚠️  警告: 未设置环境变量 GuiJiLiuDongAPIKEY，使用默认密钥")
        
        self.llm_client = LLMClient(
            api_key=llm_api_key,
            model="Qwen/Qwen2.5-7B-Instruct"
        )
        
        # OpenWeather API配置
        self.weather_api_key = "02cad5e3559a540b7797cf67cafb2348"
        self.weather_base_url = "https://api.openweathermap.org/data/2.5"
        
        # 工具定义
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "获取指定城市或经纬度的当前天气信息。注意：只能查询当前天气，不支持历史日期或未来特定日期的天气查询。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "location": {
                                "type": "string",
                                "description": "城市名称，如'北京'或'Beijing'"
                            },
                            "lat": {
                                "type": "number",
                                "description": "纬度"
                            },
                            "lon": {
                                "type": "number",
                                "description": "经度"
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_coordinates",
                    "description": "根据城市名称获取经纬度坐标",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {
                                "type": "string",
                                "description": "城市名称，如：北京、上海、New York"
                            }
                        },
                        "required": ["city"]
                    }
                }
            }
        ]
    
    def get_coordinates(self, city: str) -> Dict[str, Any]:
        """根据城市名称获取经纬度"""
        try:
            # 预设城市坐标（绕过地理编码API的网络问题）
            city_coordinates = {
                '北京': {'lat': 39.9042, 'lon': 116.4074, 'name': 'Beijing', 'country': 'CN'},
                'beijing': {'lat': 39.9042, 'lon': 116.4074, 'name': 'Beijing', 'country': 'CN'},
                '上海': {'lat': 31.2304, 'lon': 121.4737, 'name': 'Shanghai', 'country': 'CN'},
                'shanghai': {'lat': 31.2304, 'lon': 121.4737, 'name': 'Shanghai', 'country': 'CN'},
                '广州': {'lat': 23.1291, 'lon': 113.2644, 'name': 'Guangzhou', 'country': 'CN'},
                'guangzhou': {'lat': 23.1291, 'lon': 113.2644, 'name': 'Guangzhou', 'country': 'CN'},
                '深圳': {'lat': 22.5431, 'lon': 114.0579, 'name': 'Shenzhen', 'country': 'CN'},
                'shenzhen': {'lat': 22.5431, 'lon': 114.0579, 'name': 'Shenzhen', 'country': 'CN'},
                '杭州': {'lat': 30.2741, 'lon': 120.1551, 'name': 'Hangzhou', 'country': 'CN'},
                'hangzhou': {'lat': 30.2741, 'lon': 120.1551, 'name': 'Hangzhou', 'country': 'CN'},
                '南京': {'lat': 32.0603, 'lon': 118.7969, 'name': 'Nanjing', 'country': 'CN'},
                'nanjing': {'lat': 32.0603, 'lon': 118.7969, 'name': 'Nanjing', 'country': 'CN'},
                '武汉': {'lat': 30.5928, 'lon': 114.3055, 'name': 'Wuhan', 'country': 'CN'},
                'wuhan': {'lat': 30.5928, 'lon': 114.3055, 'name': 'Wuhan', 'country': 'CN'},
                '成都': {'lat': 30.6624, 'lon': 104.0633, 'name': 'Chengdu', 'country': 'CN'},
                'chengdu': {'lat': 30.6624, 'lon': 104.0633, 'name': 'Chengdu', 'country': 'CN'},
                '西安': {'lat': 34.3416, 'lon': 108.9398, 'name': 'Xian', 'country': 'CN'},
                'xian': {'lat': 34.3416, 'lon': 108.9398, 'name': 'Xian', 'country': 'CN'},
                '重庆': {'lat': 29.5630, 'lon': 106.5516, 'name': 'Chongqing', 'country': 'CN'},
                'chongqing': {'lat': 29.5630, 'lon': 106.5516, 'name': 'Chongqing', 'country': 'CN'},
                '天津': {'lat': 39.3434, 'lon': 117.3616, 'name': 'Tianjin', 'country': 'CN'},
                'tianjin': {'lat': 39.3434, 'lon': 117.3616, 'name': 'Tianjin', 'country': 'CN'},
                '苏州': {'lat': 31.2989, 'lon': 120.5853, 'name': 'Suzhou', 'country': 'CN'},
                'suzhou': {'lat': 31.2989, 'lon': 120.5853, 'name': 'Suzhou', 'country': 'CN'},
                # 国外主要城市
                'new york': {'lat': 40.7128, 'lon': -74.0060, 'name': 'New York', 'country': 'US'},
                'london': {'lat': 51.5074, 'lon': -0.1278, 'name': 'London', 'country': 'GB'},
                'paris': {'lat': 48.8566, 'lon': 2.3522, 'name': 'Paris', 'country': 'FR'},
                'tokyo': {'lat': 35.6762, 'lon': 139.6503, 'name': 'Tokyo', 'country': 'JP'},
                'sydney': {'lat': -33.8688, 'lon': 151.2093, 'name': 'Sydney', 'country': 'AU'},
                'moscow': {'lat': 55.7558, 'lon': 37.6176, 'name': 'Moscow', 'country': 'RU'},
                'seoul': {'lat': 37.5665, 'lon': 126.9780, 'name': 'Seoul', 'country': 'KR'},
                'singapore': {'lat': 1.3521, 'lon': 103.8198, 'name': 'Singapore', 'country': 'SG'}
            }
            
            # 标准化城市名（转小写）
            city_key = city.lower().strip()
            
            # 首先检查预设坐标
            if city_key in city_coordinates:
                coord = city_coordinates[city_key]
                return {
                    "success": True,
                    "lat": coord["lat"],
                    "lon": coord["lon"],
                    "city": coord["name"],
                    "country": coord["country"]
                }
            
            # 如果预设中没有，尝试API查询（作为备用）
            try:
                url = f"{self.weather_base_url}/geo/1.0/direct"
                params = {
                    "q": city,
                    "limit": 1,
                    "appid": self.weather_api_key
                }
                
                response = requests.get(url, params=params, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        location = data[0]
                        return {
                            "success": True,
                            "lat": location["lat"],
                            "lon": location["lon"],
                            "city": location["name"],
                            "country": location["country"]
                        }
            except:
                pass  # 忽略API错误，使用预设数据
            
            # 如果都没找到
            return {
                "success": False,
                "error": f"未找到城市: {city}。支持的城市: 北京、上海、广州、深圳、杭州、南京、武汉、成都、西安、重庆、天津、苏州、New York、London、Paris、Tokyo、Sydney、Moscow、Seoul、Singapore"
            }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"获取坐标失败: {str(e)}"
            }
    
    def get_weather(self, location: str = None, lat: float = None, lon: float = None) -> Dict[str, Any]:
        """获取当前天气信息
        
        注意：只提供当前天气数据，不支持历史日期或未来特定日期的查询。
        如果用户询问特定日期的天气，请告知只能提供当前天气信息。
        """
        try:
            location_id = None
            location_name = None
            
            # 如果提供了城市名称，先获取坐标
            if location and not (lat and lon):
                coord_result = self.get_coordinates(location)
                if not coord_result["success"]:
                    return coord_result
                lat = coord_result["lat"]
                lon = coord_result["lon"]
                location_name = f"{coord_result['city']}, {coord_result['country']}"
            elif lat is not None and lon is not None:
                location_name = f"({lat}, {lon})"
            else:
                return {
                    "success": False,
                    "error": "需要提供城市名称或经纬度坐标"
                }
            
            # 获取当前天气
            url = f"{self.weather_base_url}/weather"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": self.weather_api_key,
                "units": "metric",
                "lang": "zh_cn"
            }
            
            # 尝试不同的网络配置
            try:
                # 首先尝试直接连接
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                # 如果直接连接失败，尝试使用系统代理
                try:
                    response = requests.get(url, params=params, timeout=30, proxies=None)
                    response.raise_for_status()
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                    # 最后尝试禁用代理
                    response = requests.get(url, params=params, timeout=30, proxies={'http': None, 'https': None})
                    response.raise_for_status()
            
            data = response.json()
            
            # 格式化天气信息
            weather_info = {
                "success": True,
                "location": location_name,
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "description": data["weather"][0]["description"],
                "wind_speed": data["wind"]["speed"],
                "visibility": data.get("visibility", "N/A"),
                "coordinates": {"lat": lat, "lon": lon}
            }
            
            return weather_info
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "网络连接超时，请检查网络设置"
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"网络请求失败: {str(e)}"
            }
        except KeyError as e:
            return {
                "success": False,
                "error": f"天气数据解析失败: 缺少字段 {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"获取天气信息失败: {str(e)}"
            }
    

    
    def execute_tool_call(self, tool_call: Dict[str, Any]) -> str:
        """执行工具调用"""
        function_name = tool_call["function"]["name"]
        arguments = json.loads(tool_call["function"]["arguments"])
        
        if function_name == "get_weather":
            result = self.get_weather(**arguments)
        elif function_name == "get_coordinates":
            result = self.get_coordinates(**arguments)
        else:
            result = {"error": f"未知的工具: {function_name}"}
        
        return json.dumps(result, ensure_ascii=False)
    
    def chat(self, user_input: str, stream: bool = False):
        """处理用户输入并返回响应
        
        Args:
            user_input: 用户输入
            stream: 是否使用流式输出
            
        Returns:
            str: 普通模式下返回完整响应
            generator: 流式模式下返回生成器
        """
        # 系统提示词
        system_message = {
            "role": "system",
            "content": "你是一个天气助手，可以帮助用户查询当前天气信息。重要限制：\n1. 只能查询当前天气，不支持历史日期或未来特定日期的天气查询\n2. 调用get_weather工具时，只能使用location、lat、lon参数，不要添加date或其他时间参数\n3. 如果用户询问特定日期的天气，请礼貌地告知只能提供当前天气信息\n4. 使用工具获取准确的天气数据，并用友好、自然的方式回复用户。"
        }
        
        messages = [system_message, {"role": "user", "content": user_input}]
        
        # 第一次调用LLM
        response = self.llm_client.call(messages, tools=self.tools, stream=False)
        
        if "error" in response:
            if stream:
                def error_generator():
                    yield f"抱歉，服务出现问题: {response['error']}"
                return error_generator()
            else:
                return f"抱歉，服务出现问题: {response['error']}"
        
        message = response["choices"][0]["message"]
        
        # 检查是否需要调用工具
        if message.get("tool_calls"):
            messages.append(message)
            
            # 执行所有工具调用
            for tool_call in message["tool_calls"]:
                tool_result = self.execute_tool_call(tool_call)
                messages.append({
                    "role": "tool",
                    "content": tool_result,
                    "tool_call_id": tool_call["id"]
                })
            
            # 再次调用LLM获取最终回复
            if stream:
                return self.llm_client.call(messages, stream=True)
            else:
                final_response = self.llm_client.call(messages)
                
                if "error" in final_response:
                    return f"抱歉，处理请求时出现问题: {final_response['error']}"
                
                return final_response["choices"][0]["message"]["content"]
        else:
            if stream:
                # 对于不需要工具调用的情况，重新进行流式调用
                return self.llm_client.call(messages, stream=True)
            else:
                return message["content"]

def main():
    """主函数"""
    agent = WeatherAgent()
    
    print("🌤️  天气助手已启动！")
    print("你可以询问任何城市的天气，比如：")
    print("- 北京的天气怎么样？")
    print("- 上海今天天气如何？")
    print("- 查询纽约的天气")
    print("输入 'quit' 或 'exit' 退出\n")
    
    while True:
        try:
            user_input = input("🙋 请输入您的问题: ").strip()
            
            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("👋 再见！")
                break
            
            if not user_input:
                continue
            
            print("🤔 正在查询...")
            
            # 检查是否需要流式输出（简单的天气查询使用流式，工具调用使用普通模式）
            if any(keyword in user_input.lower() for keyword in ['天气', 'weather', '温度', '气温']):
                # 使用流式输出
                print("🤖 ", end="", flush=True)
                response_generator = agent.chat(user_input, stream=True)
                
                try:
                    full_response = ""
                    for chunk in response_generator:
                        if isinstance(chunk, str):
                            print(chunk, end="", flush=True)
                            full_response += chunk
                        elif isinstance(chunk, dict) and 'choices' in chunk:
                            # 处理工具调用的情况，回退到普通模式
                            print("\n🤖 ", end="")
                            response = agent.chat(user_input, stream=False)
                            print(response)
                            break
                    else:
                        print("\n")
                except Exception as e:
                    print(f"\n❌ 流式输出错误: {str(e)}")
                    # 回退到普通模式
                    response = agent.chat(user_input, stream=False)
                    print(f"🤖 {response}")
            else:
                # 使用普通输出
                response = agent.chat(user_input)
                print(f"🤖 {response}\n")
            
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 发生错误: {str(e)}\n")

if __name__ == "__main__":
    main()