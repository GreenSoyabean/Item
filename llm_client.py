import requests
import json
import os
from typing import Dict, Any, List

class LLMClient:
    """轨迹流动平台LLM客户端"""
    
    def __init__(self, api_key: str = None, model: str = None):
        """初始化LLM客户端
        
        Args:
            api_key: API密钥
            model: 模型名称
        """
        self.api_url = "https://api.siliconflow.cn/v1/chat/completions"
        self.api_key = api_key or os.getenv("GuiJiLiuDongAPIKEY")
        if not self.api_key:
            # 如果没有提供API密钥且环境变量未设置，使用默认密钥
            self.api_key = "sk-xgzbpdrdwnywiggikllkehfcokafzpnsmkpvtitffzdefsbm"
        self.model = model or "Qwen/Qwen2.5-7B-Instruct"
    
    def call(self, messages: List[Dict[str, str]], tools: List[Dict] = None, stream: bool = False, **kwargs) -> Dict[str, Any]:
        """调用LLM API
        
        Args:
            messages: 消息列表
            tools: 工具定义列表
            stream: 是否使用流式输出
            **kwargs: 其他参数（temperature, max_tokens等）
            
        Returns:
            API响应结果或流式生成器
        """
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 1000),
                "stream": stream
            }
            
            if tools:
                payload["tools"] = tools
                payload["tool_choice"] = kwargs.get("tool_choice", "auto")
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            if stream:
                return self._make_stream_request(payload, headers)
            else:
                # 尝试不同的网络配置
                response = self._make_request(payload, headers)
                return response.json()
            
        except Exception as e:
            return {
                "error": f"LLM调用失败: {str(e)}"
            }
    
    def _make_stream_request(self, payload: Dict[str, Any], headers: Dict[str, str]):
        """发起流式请求"""
        import json
        
        try:
            # 首先尝试直接连接
            response = requests.post(
                self.api_url, 
                json=payload, 
                headers=headers, 
                timeout=30,
                stream=True
            )
            response.raise_for_status()
            return self._parse_stream_response(response)
            
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            try:
                # 尝试使用系统代理
                response = requests.post(
                    self.api_url, 
                    json=payload, 
                    headers=headers, 
                    timeout=30,
                    stream=True,
                    proxies=None
                )
                response.raise_for_status()
                return self._parse_stream_response(response)
                
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                # 最后尝试禁用代理
                response = requests.post(
                    self.api_url, 
                    json=payload, 
                    headers=headers, 
                    timeout=30,
                    stream=True,
                    proxies={'http': None, 'https': None}
                )
                response.raise_for_status()
                return self._parse_stream_response(response)
    
    def _parse_stream_response(self, response):
        """解析流式响应"""
        import json
        
        try:
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data = line[6:]  # 移除 'data: ' 前缀
                        if data.strip() == '[DONE]':
                            break
                        try:
                            chunk = json.loads(data)
                            if 'choices' in chunk and len(chunk['choices']) > 0:
                                delta = chunk['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    yield delta['content']
                                elif 'tool_calls' in delta:
                                    yield chunk  # 返回完整的工具调用信息
                        except json.JSONDecodeError:
                            continue
        except Exception as e:
            yield f"流式解析错误: {str(e)}"
    
    def _make_request(self, payload: Dict, headers: Dict) -> requests.Response:
        """发送HTTP请求，包含网络重试机制"""
        timeout = 30
        
        # 尝试不同的网络配置
        try:
            # 首先尝试直接连接
            response = requests.post(
                self.api_url, 
                json=payload, 
                headers=headers, 
                timeout=timeout
            )
            response.raise_for_status()
            return response
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            # 如果直接连接失败，尝试使用系统代理
            try:
                response = requests.post(
                    self.api_url, 
                    json=payload, 
                    headers=headers, 
                    timeout=timeout,
                    proxies=None
                )
                response.raise_for_status()
                return response
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                # 最后尝试禁用代理
                response = requests.post(
                    self.api_url, 
                    json=payload, 
                    headers=headers, 
                    timeout=timeout,
                    proxies={'http': None, 'https': None}
                )
                response.raise_for_status()
                return response
    
    def chat_completion(self, user_message: str, system_message: str = None, **kwargs) -> str:
        """简化的聊天完成接口
        
        Args:
            user_message: 用户消息
            system_message: 系统消息（可选）
            **kwargs: 其他参数
            
        Returns:
            LLM回复内容
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": user_message})
        
        response = self.call(messages, **kwargs)
        
        if "error" in response:
            return f"抱歉，LLM服务出现问题: {response['error']}"
        
        try:
            return response["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "抱歉，无法解析LLM响应"
    
    def chat_with_tools(self, user_message: str, tools: List[Dict], system_message: str = None) -> Dict[str, Any]:
        """带工具调用的聊天接口
        
        Args:
            user_message: 用户消息
            tools: 工具定义列表
            system_message: 系统消息（可选）
            
        Returns:
            完整的响应结果，包含可能的工具调用
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": user_message})
        
        return self.call(messages, tools=tools)

# 便捷函数
def create_llm_client(api_key: str = None, model: str = None) -> LLMClient:
    """创建LLM客户端实例"""
    return LLMClient(api_key=api_key, model=model)

# 全局默认客户端（可选）
default_client = None

def get_default_client() -> LLMClient:
    """获取默认LLM客户端"""
    global default_client
    if default_client is None:
        default_client = LLMClient()
    return default_client

def quick_chat(message: str, system_message: str = None) -> str:
    """快速聊天接口"""
    client = get_default_client()
    return client.chat_completion(message, system_message)

def interactive_chat():
    """交互式聊天界面"""
    print("🤖 LLM交互式聊天已启动！")
    print("你可以与AI进行自由对话")
    print("输入 'quit', 'exit', '退出' 或 'q' 退出聊天")
    print("输入 'clear' 或 '清空' 清空对话历史")
    print("输入 'help' 或 '帮助' 查看更多命令\n")
    
    client = LLMClient()
    conversation_history = []
    
    # 设置系统消息
    system_message = {
        "role": "system",
        "content": "你是一个友好、有帮助的AI助手。请用自然、亲切的方式与用户对话。"
    }
    conversation_history.append(system_message)
    
    while True:
        try:
            user_input = input("🙋 您: ").strip()
            
            if not user_input:
                continue
            
            # 处理特殊命令
            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("👋 再见！感谢使用LLM聊天！")
                break
            
            if user_input.lower() in ['clear', '清空']:
                conversation_history = [system_message]
                print("🗑️  对话历史已清空")
                continue
            
            if user_input.lower() in ['help', '帮助']:
                print("\n📋 可用命令:")
                print("  quit/exit/退出/q - 退出聊天")
                print("  clear/清空 - 清空对话历史")
                print("  help/帮助 - 显示此帮助信息")
                print("  直接输入消息 - 与AI对话\n")
                continue
            
            # 添加用户消息到历史
            conversation_history.append({"role": "user", "content": user_input})
            
            print("🤔 AI正在思考...")
            
            # 调用LLM
            response = client.call(conversation_history)
            
            if "error" in response:
                print(f"❌ 抱歉，出现了问题: {response['error']}")
                # 移除刚添加的用户消息，因为调用失败了
                conversation_history.pop()
                continue
            
            try:
                ai_response = response["choices"][0]["message"]["content"]
                print(f"🤖 AI: {ai_response}\n")
                
                # 添加AI回复到历史
                conversation_history.append({"role": "assistant", "content": ai_response})
                
                # 限制对话历史长度，避免token过多
                if len(conversation_history) > 21:  # 保留系统消息 + 最近10轮对话
                    conversation_history = [conversation_history[0]] + conversation_history[-20:]
                
            except (KeyError, IndexError):
                print("❌ 抱歉，无法解析AI回复")
                conversation_history.pop()  # 移除用户消息
            
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 发生错误: {str(e)}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "chat":
        # 运行交互式聊天
        interactive_chat()
    else:
        # 测试代码
        print("🧪 测试LLM客户端...")
        print("提示: 运行 'python llm_client.py chat' 开始交互式聊天\n")
        
        client = LLMClient()
        
        # 测试简单聊天
        print("测试1: 简单聊天")
        response = client.chat_completion("你好，请简单介绍一下自己")
        print(f"LLM回复: {response}\n")
        
        # 测试快速聊天接口
        print("测试2: 快速聊天接口")
        response2 = quick_chat("今天天气怎么样？", "你是一个天气助手")
        print(f"快速聊天: {response2}\n")
        
        print("✅ 测试完成！")
        print("💡 要开始交互式聊天，请运行: python llm_client.py chat")