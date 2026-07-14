# AlertBot - 智能告警处理系统

## 项目简介

AlertBot 是一个基于 Python 开发的智能告警处理系统，专为运维团队设计，用于高效管理和处理各类监控告警。系统集成了大语言模型（LLM）进行智能分析，提供多渠道通知，并支持远程命令执行，实现了从告警接收到问题解决的全流程自动化管理。

## 主要功能

### 告警处理
- **告警接收**：支持接收 Prometheus 等监控系统发出的告警
- **智能分析**：利用 LLM 分析告警内容，生成可能原因和解决建议
- **告警过滤**：支持自定义规则过滤不需要的告警

### 多渠道通知
- **飞书集成**：支持发送格式化的告警卡片到飞书群组
- **移动办公**：支持发送通知到企业移动办公平台
- **通用支持**：支持 Bark、Webhook 等多种通知方式

### 闭环管理
- **告警恢复**：自动识别告警恢复状态并发送恢复通知
- **远程执行**：支持通过回调接口执行预设的故障处理命令
- **结果反馈**：将命令执行结果通过 LLM 分析后发送给用户

### 技术特性
- **异步处理**：基于 Redis 队列的任务异步处理
- **并发执行**：自动适配 CPU 核心数的多进程并发处理
- **完善日志**：支持日志分级、文件轮转和保留策略
- **灵活配置**：通过 YAML 文件进行集中配置管理

## 系统架构

### 分层架构

```
+-------------------+      +-------------------+      +-------------------+
|    API 层        | +--> |    路由层         | +--> |    任务调度层     |
|  (Flask 服务)    |      |  (hook/callback)  |      |  (worker.py)      |
+-------------------+      +-------------------+      +-------------------+
                                                          |
                                                          v
+-------------------+      +-------------------+      +-------------------+
|    通知服务       | <---- |    服务层         | <---- |    工作器         |
|  (notify.py)     |      |  (services/)      |      |  (alert_worker.py |
|                  |      |                   |      |   exec_worker.py) |
+-------------------+      +-------------------+      +-------------------+
        ^                         ^                         ^
        |                         |                         |
+-------------------+      +-------------------+      +-------------------+
|    外部系统       |      |    LLM 服务       |      |    命令执行       |
|  (飞书/Webhook)  |      |                   |      |  (shell/ansible)  |
+-------------------+      +-------------------+      +-------------------+
```

### 数据流程

1. **告警接入**：监控系统触发告警 → `/hook` 接口 → Redis 队列
2. **告警处理**：worker 进程 → alert_worker → LLM 分析 → 发送通知
3. **命令执行**：用户操作 → `/callback` 接口 → Redis 队列 → exec_worker → 执行命令 → 发送结果

## 安装部署

### 环境要求

- Python 3.8+
- Redis 5.0+
- 安装依赖包：`pip install -r requirements.txt`

### 配置文件

在部署前，需要根据实际环境修改 `config.yaml` 文件：

```yaml
# LLM 配置
llm:
  api_key: "your_api_key"
  base_url: "your_api_base_url"
  model: "your_model_name"

# 通知配置
notify:
  method: "lark"  # 可选: lark, bark, webhook
  
  # 飞书配置
  lark:
    app_id: "your_app_id"
    app_secret: "your_app_secret"
    receive_id: "your_chat_id"
    alert_tempid: "your_alert_template_id"
    # ... 其他配置

  # 移动办公（融云 IM）配置，可选，不使用留空即可
  rc:
    url: ""
    app_key: ""
    # ... 其他配置

# Redis 配置
redis:
  host: "localhost"
  port: 6379
  password: "your_password"
  db: 0

# 服务器配置
server:
  host: "0.0.0.0"
  port: 5000
  token: "your_webhook_token"
```

### 启动服务

1. **启动 Web 服务**：用于接收告警和回调
   ```bash
   python -m gunicorn app:app -c gun_conf.py
   ```

2. **启动 Worker 进程**：用于处理告警任务
   ```bash
   python worker.py
   ```

### Docker 部署

项目提供了 `docker-compose.yml` 文件，支持 Docker 部署：

```bash
docker-compose up -d
```

## 使用说明

### 告警接入

将监控系统的告警 webhook 指向 AlertBot 的 `/hook` 接口：

```
http://your_alertbot_host:5000/hook?token=your_webhook_token
```

告警数据格式示例：
```json
{
  "id": "alert-123",
  "name": "服务器CPU使用率过高",
  "status": "firing",
  "tags_map": {
    "instance": "192.168.1.100",
    "service": "web"
  },
  "group": "生产环境",
  "indent": "prod-web-01",
  "first_trigger_time": 1633046400
}
```

### 远程命令执行

1. 告警通知中会包含可点击的操作按钮
2. 点击按钮后，飞书会向 `/callback` 接口发送事件
3. AlertBot 接收事件并执行对应的命令
4. 执行结果分析后通过通知渠道发送给用户

## 项目结构

```
alertbot/
├── config.py           # 配置加载模块
├── config.yaml         # 主配置文件
├── worker.py           # 任务调度器入口
├── router/             # 路由模块
│   ├── hook.py         # 告警接收接口
│   └── callback.py     # 回调处理接口
├── worker/             # 工作器模块
│   ├── alert_worker.py # 告警处理工作器
│   └── exec_worker.py  # 命令执行工作器
├── services/           # 服务模块
│   ├── llm.py          # LLM 分析服务
│   ├── notify.py       # 通知服务
│   ├── lark_api.py     # 飞书 API 封装
│   └── ansible.py      # Ansible 调用服务
├── utils/              # 工具模块
│   ├── redis.py        # Redis 操作工具
│   ├── logger.py       # 日志工具
│   └── crypto.py       # 加密解密工具
├── templates/          # 模板文件
│   ├── prompt          # 告警分析提示词
│   └── recovery_prompt # 恢复分析提示词
└── requirements.txt    # 依赖列表
```

## 配置说明

### LLM 配置

- `api_key`：大语言模型 API 的密钥
- `base_url`：API 基础地址
- `model`：使用的模型名称（如 "DeepSeek-V3"）

### 通知配置

- `method`：通知方式，可选值：`lark`（飞书）、`bark`、`webhook`
- 根据选择的通知方式配置相应的参数
- `rc`：移动办公（融云 IM）为附加通知渠道，配置了 `url` 才会启用，留空则跳过

### 服务配置

- `host`：Web 服务监听地址
- `port`：Web 服务监听端口
- `token`：API 访问令牌，用于身份验证

### 日志配置

- `to_file`：是否输出到文件
- `file_path`：日志文件路径
- `debug`：是否开启调试模式
- `keep_days`：日志保留天数

## 开发与扩展

### 添加新的通知渠道

1. 在 `services/notify.py` 中添加新的发送函数
2. 在 `send_notification` 函数中添加对新渠道的支持
3. 更新 `config.yaml` 中的通知配置

### 自定义告警分析提示词

1. 修改 `templates/prompt` 文件中的提示词内容
2. 根据需要调整 `templates/recovery_prompt` 和 `templates/ansible_prompt`

## 常见问题

### Q: 告警未收到通知
- A: 检查配置文件中的通知设置
- A: 查看日志文件是否有错误信息
- A: 确认 Redis 服务是否正常运行

### Q: 远程命令执行失败
- A: 检查命令权限设置
- A: 确认系统环境中是否安装了所需的命令工具
- A: 查看日志文件中的执行错误信息

### Q: 系统性能问题
- A: 调整 Worker 进程数量
- A: 优化 Redis 配置
- A: 检查 LLM API 的响应时间

## 许可证

本项目使用 MIT 许可证。详情请参阅 LICENSE 文件。
