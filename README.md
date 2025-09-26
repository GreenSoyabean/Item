# 🌤️ 智能天气助手

一个集成了LLM和天气API的智能天气查询系统，提供命令行界面和Web界面两种使用方式。

## ✨ 功能特性

- 🌍 **实时天气查询**: 支持全球城市天气信息查询
- 🤖 **智能对话**: 基于轨迹流动平台的Qwen模型，提供自然语言交互
- 🌐 **Web界面**: 现代化的响应式Web界面
- 💬 **命令行界面**: 传统的命令行交互方式
- 🔄 **网络重试**: 智能网络配置，适应不同网络环境
- 🏙️ **中文支持**: 完美支持中文城市名称查询

## 📁 项目结构

```
agent_weather/
├── main.py              # 主程序（命令行界面）
├── llm_client.py        # LLM客户端模块
├── app.py              # Flask Web服务
├── index.html          # 前端页面
├── start_web.py        # Web服务启动器
├── requirements.txt    # 依赖包列表
├── test_network.py     # 网络测试工具
├── simple_test.py      # 功能测试工具
└── README.md          # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 使用方式

#### 方式一：Web界面（推荐）

**前后端分离架构**：

```bash
# 方式1：一键启动前后端服务
python start_all.py

# 方式2：分别启动服务
# 启动API服务（端口8009）
python app.py

# 启动静态文件服务（端口8010）
python static_server.py
```

然后在浏览器中访问：
- 前端页面：`http://localhost:8010`
- API接口：`http://localhost:8009/api/`

#### 方式二：命令行界面

```bash
# 启动命令行天气助手
python main.py
```

#### 方式三：纯LLM对话

```bash
# 启动LLM交互式聊天
python llm_client.py chat
```

## 🏗️ 架构说明

### 前后端分离架构
- **API服务**（端口8009）：提供RESTful API接口
- **静态服务**（端口8010）：提供前端页面和静态资源
- **跨域支持**：前端可以正常调用后端API

## 🌐 Web界面功能

### 天气查询
- 输入城市名称（支持中英文）
- 快速城市按钮
- 实时天气信息显示
- 详细气象数据（温度、湿度、风速等）

### 智能对话
- 与AI助手自由对话
- 天气相关问题解答
- 生活建议和出行提醒

## 🔧 API接口

### 天气查询 API
```http
POST /api/weather
Content-Type: application/json

{
    "city": "北京"
}
```

### 智能对话 API
```http
POST /api/chat
Content-Type: application/json

{
    "message": "今天适合出门吗？"
}
```

### 纯LLM对话 API
```http
POST /api/llm
Content-Type: application/json

{
    "message": "你好",
    "system_message": "你是一个友好的AI助手"
}
```

### 服务状态 API
```http
GET /api/status
```

## ⚙️ 配置说明

### API密钥配置

项目中使用的API密钥：
- **轨迹流动平台**: `sk-xgzbpdrdwnywiggikllkehfcokafzpnsmkpvtitffzdefsbm`
- **OpenWeather**: `02cad5e3559a540b7797cf67cafb2348`

如需更换，请修改相应文件中的配置。

### 网络配置

系统内置了智能网络重试机制，会自动尝试：
1. 直接连接
2. 使用系统代理
3. 禁用代理连接

## 🛠️ 开发和测试

### 网络连接测试
```bash
python test_network.py
```

### 功能模块测试
```bash
python simple_test.py
```

### LLM客户端测试
```bash
python llm_client.py
```

## 📱 使用示例

### 命令行界面
```
🌤️  天气助手已启动！
你可以询问任何城市的天气，比如：
- 北京的天气怎么样？
- 上海今天天气如何？
- 查询纽约的天气

🙋 请输入您的问题: 北京的天气怎么样？
🤔 正在查询...
🤖 北京现在的天气状况是阴天，多云。当前的温度是29.71℃...
```

### Web界面
- 直观的图形界面
- 实时天气卡片显示
- 智能对话窗口
- 响应式设计，支持移动设备

## 🔍 故障排除

### 常见问题

1. **网络连接失败**
   - 检查网络连接
   - 确认代理设置
   - 运行网络测试工具

2. **API调用失败**
   - 验证API密钥有效性
   - 检查API服务状态
   - 查看错误日志

3. **Web服务启动失败**
   - 检查端口8009（API）和8010（前端）是否被占用
   - 确认Flask依赖已安装
   - 查看详细错误信息
   - 确保前后端服务都已启动

### 调试模式

启用调试模式获取更多信息：
```bash
# 启用Flask调试模式
export FLASK_DEBUG=1
python app.py
```

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📄 许可证

本项目采用MIT许可证。

## 🙏 致谢

- [轨迹流动平台](https://siliconflow.cn/) - 提供LLM服务
- [OpenWeatherMap](https://openweathermap.org/) - 提供天气数据API
- [Flask](https://flask.palletsprojects.com/) - Web框架