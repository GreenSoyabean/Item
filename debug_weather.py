#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
天气API调试脚本
用于诊断天气查询问题
"""

import requests
import json

def test_openweather_api():
    """测试OpenWeather API连接"""
    api_key = "02cad5e3559a540b7797cf67cafb2348"
    base_url = "https://api.openweathermap.org/data/2.5"
    
    print("🔍 开始诊断天气API问题...\n")
    
    # 测试1: 直接查询北京天气
    print("📍 测试1: 直接查询北京天气（使用经纬度）")
    try:
        url = f"{base_url}/weather"
        params = {
            "lat": 39.9042,
            "lon": 116.4074,
            "appid": api_key,
            "units": "metric",
            "lang": "zh_cn"
        }
        
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 成功! 北京温度: {data['main']['temp']}°C")
            print(f"天气描述: {data['weather'][0]['description']}")
        else:
            print(f"❌ 失败! 响应: {response.text}")
            
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试2: 地理编码API
    print("📍 测试2: 地理编码API（北京 -> 坐标）")
    try:
        url = f"{base_url}/geo/1.0/direct"
        params = {
            "q": "Beijing",
            "limit": 1,
            "appid": api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data:
                location = data[0]
                print(f"✅ 成功! 找到坐标: {location['lat']}, {location['lon']}")
                print(f"城市: {location['name']}, 国家: {location['country']}")
            else:
                print("❌ 未找到城市数据")
        else:
            print(f"❌ 失败! 响应: {response.text}")
            
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试3: 中文城市名
    print("📍 测试3: 中文城市名地理编码")
    try:
        url = f"{base_url}/geo/1.0/direct"
        params = {
            "q": "北京",
            "limit": 1,
            "appid": api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data:
                location = data[0]
                print(f"✅ 成功! 中文查询有效")
                print(f"找到: {location['name']}, {location['country']}")
            else:
                print("❌ 中文查询无结果，需要使用英文")
        else:
            print(f"❌ 失败! 响应: {response.text}")
            
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试4: API配额检查
    print("📍 测试4: API配额和限制检查")
    try:
        # 快速连续请求测试
        for i in range(3):
            url = f"{base_url}/weather"
            params = {
                "lat": 39.9042,
                "lon": 116.4074,
                "appid": api_key,
                "units": "metric"
            }
            
            response = requests.get(url, params=params, timeout=5)
            print(f"请求 {i+1}: 状态码 {response.status_code}")
            
            if response.status_code == 429:
                print("❌ API调用频率限制！需要等待")
                break
            elif response.status_code != 200:
                print(f"❌ 其他错误: {response.text}")
                break
        else:
            print("✅ API配额正常")
            
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
    
    print("\n🎯 诊断完成！")
    print("\n💡 解决建议:")
    print("1. 如果测试1成功，说明API正常，问题在地理编码")
    print("2. 如果测试2成功但测试3失败，使用英文城市名")
    print("3. 如果出现429错误，等待几分钟后重试")
    print("4. 如果全部失败，检查网络连接")

if __name__ == "__main__":
    test_openweather_api()