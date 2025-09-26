from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from main import WeatherAgent
from llm_client import LLMClient
import json

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化天气代理和LLM客户端
weather_agent = WeatherAgent()
llm_client = LLMClient()

@app.route('/api/weather', methods=['POST'])
def get_weather():
    """获取天气信息API"""
    try:
        data = request.get_json()
        city = data.get('city', '').strip()
        
        if not city:
            return jsonify({
                'success': False,
                'error': '请提供城市名称'
            }), 400
        
        # 调用天气代理获取天气信息
        result = weather_agent.get_weather(location=city)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """智能对话API"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({
                'success': False,
                'error': '请提供消息内容'
            }), 400
        
        # 使用天气代理的聊天功能
        response = weather_agent.chat(message)
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'对话服务错误: {str(e)}'
        }), 500

@app.route('/api/llm', methods=['POST'])
def llm_chat():
    """纯LLM对话API"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        system_message = data.get('system_message', '你是一个友好的AI助手')
        
        if not message:
            return jsonify({
                'success': False,
                'error': '请提供消息内容'
            }), 400
        
        # 使用LLM客户端进行对话
        response = llm_client.chat_completion(message, system_message)
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'LLM服务错误: {str(e)}'
        }), 500

@app.route('/api/status', methods=['GET'])
def status():
    """服务状态检查"""
    return jsonify({
        'status': 'running',
        'services': {
            'weather_agent': 'active',
            'llm_client': 'active'
        },
        'version': '1.0.0'
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': '接口不存在'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500

if __name__ == '__main__':
    print("🌤️  天气助手API服务启动中...")
    print("🔗 API服务端口: 8009")
    print("📡 API接口文档:")
    print("   POST /api/weather - 获取天气信息")
    print("   POST /api/chat - 智能对话")
    print("   POST /api/llm - 纯LLM对话")
    print("   GET  /api/status - 服务状态")
    print("\n💡 提示:")
    print("   - 这是纯API服务，不提供前端页面")
    print("   - 前端页面请运行: python static_server.py (端口8010)")
    print("   - API服务地址: http://localhost:8009")
    print("\n🚀 API服务已启动")
    
    app.run(debug=True, host='0.0.0.0', port=8009)