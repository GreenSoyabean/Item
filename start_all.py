#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
前后端分离架构启动脚本
同时启动API服务（8009）和静态文件服务（8010）

使用方法:
    python start_all.py
"""

import subprocess
import sys
import os
import time
import webbrowser
from threading import Timer

def check_dependencies():
    """检查依赖包是否安装"""
    required_packages = ['flask', 'flask_cors', 'requests']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少以下依赖包:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 请运行以下命令安装依赖:")
        print("   pip install -r requirements.txt")
        return False
    
    return True

def check_files():
    """检查必要文件是否存在"""
    required_files = ['app.py', 'static_server.py', 'index.html', 'main.py', 'llm_client.py']
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ 缺少以下必要文件:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    return True

def open_browser():
    """延迟打开浏览器"""
    time.sleep(5)  # 等待服务器启动
    try:
        webbrowser.open('http://localhost:8010')
        print("🌐 浏览器已自动打开前端页面")
    except Exception as e:
        print(f"⚠️  无法自动打开浏览器: {e}")
        print("请手动访问: http://localhost:8010")

def main():
    print("🌤️  天气助手前后端分离架构启动器")
    print("=" * 60)
    
    # 检查依赖
    print("🔍 检查依赖包...")
    if not check_dependencies():
        return
    print("✅ 依赖检查通过")
    
    # 检查文件
    print("📁 检查必要文件...")
    if not check_files():
        return
    print("✅ 文件检查通过")
    
    print("\n🚀 启动服务...")
    print("📡 API服务端口: 8009")
    print("🌐 前端服务端口: 8010")
    print("\n💡 提示:")
    print("   - API服务提供后端接口")
    print("   - 静态服务提供前端页面")
    print("   - 前端会自动连接到API服务")
    print("   - 按 Ctrl+C 停止所有服务")
    print("\n" + "=" * 60)
    
    # 延迟打开浏览器
    Timer(5.0, open_browser).start()
    
    try:
        # 启动API服务（后台）
        print("🔧 启动API服务 (端口8009)...")
        api_process = subprocess.Popen(
            [sys.executable, 'app.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # 等待API服务启动
        time.sleep(2)
        
        # 启动静态文件服务（前台）
        print("🌐 启动静态文件服务 (端口8010)...")
        print("\n" + "=" * 60)
        print("📱 前端页面: http://localhost:8010")
        print("📡 API接口: http://localhost:8009/api/")
        print("=" * 60 + "\n")
        
        # 运行静态服务（这会阻塞主线程）
        # 设置环境变量，告诉static_server.py不要自动打开浏览器
        env = os.environ.copy()
        env['NO_AUTO_BROWSER'] = '1'
        
        static_process = subprocess.run(
            [sys.executable, 'static_server.py'],
            env=env,
            check=False
        )
        
    except KeyboardInterrupt:
        print("\n🛑 正在停止所有服务...")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
    finally:
        # 清理进程
        try:
            if 'api_process' in locals():
                api_process.terminate()
                api_process.wait(timeout=5)
                print("✅ API服务已停止")
        except:
            pass
        
        print("👋 所有服务已停止")

if __name__ == '__main__':
    main()