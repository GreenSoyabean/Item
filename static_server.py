#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
静态文件服务器
用于在8010端口提供前端页面服务

使用方法:
    python static_server.py
"""

import http.server
import socketserver
import os
import webbrowser
import time
from threading import Timer

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义HTTP请求处理器"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    def end_headers(self):
        # 添加CORS头，允许跨域请求
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        # 处理预检请求
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        # 自定义日志格式
        print(f"📄 [{self.address_string()}] {format % args}")

def open_browser():
    """延迟打开浏览器"""
    # 检查是否禁用自动打开浏览器
    if os.environ.get('NO_AUTO_BROWSER'):
        return
        
    time.sleep(2)
    try:
        webbrowser.open('http://localhost:8010')
        print("🌐 浏览器已自动打开前端页面")
    except Exception as e:
        print(f"⚠️  无法自动打开浏览器: {e}")
        print("请手动访问: http://localhost:8010")

def main():
    PORT = 8010
    
    print("🌐 静态文件服务器启动中...")
    print("=" * 50)
    print(f"📱 前端页面: http://localhost:{PORT}")
    print(f"📁 服务目录: {os.getcwd()}")
    print("\n💡 提示:")
    print("   - 前端页面将在端口8010提供服务")
    print("   - 后端API服务需要在端口8009运行")
    print("   - 按 Ctrl+C 停止服务")
    print("   - 服务启动后会自动打开浏览器")
    print("\n" + "=" * 50)
    
    # 检查index.html是否存在
    if not os.path.exists('index.html'):
        print("❌ 错误: 找不到 index.html 文件")
        print("请确保在包含 index.html 的目录中运行此脚本")
        return
    
    # 延迟打开浏览器（如果没有禁用）
    if not os.environ.get('NO_AUTO_BROWSER'):
        Timer(3.0, open_browser).start()
    
    try:
        with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
            print(f"🚀 静态文件服务器已启动在端口 {PORT}")
            print(f"🔗 访问地址: http://localhost:{PORT}")
            print("\n⚠️  重要提醒:")
            print("   请确保后端API服务也在运行（端口8009）")
            print("   可以运行: python app.py")
            print()
            
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 静态文件服务器已停止")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ 端口 {PORT} 已被占用")
            print("请检查是否有其他服务在使用此端口，或尝试使用其他端口")
        else:
            print(f"❌ 启动失败: {e}")
    except Exception as e:
        print(f"❌ 发生错误: {e}")

if __name__ == '__main__':
    main()