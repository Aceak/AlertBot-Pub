# alertbot/config.py

import yaml
import os

# 配置文件路径（支持环境变量覆盖）
CONFIG_PATH = os.getenv("CONFIG_PATH", "config.yaml")

# 加载配置文件
with open(CONFIG_PATH, "r") as f:
    _config = yaml.safe_load(f)

# -----------------------
# LLM 配置
# -----------------------
LLM_CONFIG = _config.get("llm", {})
API_KEY = LLM_CONFIG["api_key"]
BASE_URL = LLM_CONFIG["base_url"]
MODEL = LLM_CONFIG["model"]

# -----------------------
# 通知配置
# -----------------------
NOTIFY_CONFIG = _config.get("notify", {})
NOTIFY_METHOD = NOTIFY_CONFIG.get("method", "").lower()

# Bark
BARK_CONFIG = NOTIFY_CONFIG.get("bark", {})
BARK_TOKEN = BARK_CONFIG.get("token")
BARK_SERVER = BARK_CONFIG.get("server")

# Webhook
WEBHOOK_URL = NOTIFY_CONFIG.get("webhook", {}).get("url")

# Lark
LARK_CONFIG = NOTIFY_CONFIG.get("lark", {})
LARK_WEBHOOK_URL = LARK_CONFIG.get("webhook_url")
LARK_APP_ID = LARK_CONFIG.get("app_id")
LARK_APP_SECRET = LARK_CONFIG.get("app_secret")
LARK_ENCRYPT_KEY = LARK_CONFIG.get("encrypt_key")
LARK_RECEIVE_ID = LARK_CONFIG.get("receive_id")
ALERT_TEMPLATE_ID = LARK_CONFIG.get("alert_tempid")
ALERT_TEMPLATE_VERSION = LARK_CONFIG.get("alert_tempversion")
EXEC_TEMPLATE_ID = LARK_CONFIG.get("exec_tempid")
EXEC_TEMPLATE_VERSION = LARK_CONFIG.get("exec_tempversion")
RECOVER_TEMPLATE_ID = LARK_CONFIG.get("recover_tempid")
RECOVER_TEMPLATE_VERSION = LARK_CONFIG.get("recover_tempversion")

# 移动办公（融云 IM）
RC_CONFIG = NOTIFY_CONFIG.get("rc", {})
RC_URL = RC_CONFIG.get("url")
RC_APP_KEY = RC_CONFIG.get("app_key")
RC_NONCE = RC_CONFIG.get("nonce")
RC_TIMESTAMP = RC_CONFIG.get("timestamp")
RC_SIGNATURE = RC_CONFIG.get("signature")
RC_FROM_USER_ID = RC_CONFIG.get("from_user_id")
RC_TO_GROUP_ID = RC_CONFIG.get("to_group_id")

# -----------------------
# 服务配置
# -----------------------
SERVER_CONFIG = _config.get("server", {})
BIND_HOST = SERVER_CONFIG.get("host", "0.0.0.0")
BIND_PORT = int(SERVER_CONFIG.get("port", 5000))
WEBHOOK_TOKEN = SERVER_CONFIG.get("token")

# -----------------------
# 日志配置
# -----------------------
LOG_CONFIG = _config.get("log", {})
LOG_TO_FILE = bool(LOG_CONFIG.get("to_file", True))
LOG_FILE_PATH = LOG_CONFIG.get("file_path")
ACCESS_LOG_PATH = LOG_CONFIG.get("access_log_path")
DEBUG_MODE = bool(LOG_CONFIG.get("debug", False))
KEEP_DAYS = int(LOG_CONFIG.get("keep_days", 7))

# -----------------------
# Redis 配置
# -----------------------
REDIS_CONFIG = _config.get("redis", {})
REDIS_HOST = REDIS_CONFIG.get("host", "localhost")
REDIS_PORT = int(REDIS_CONFIG.get("port", 6379))
REDIS_PASSWORD = REDIS_CONFIG.get("password", None)
REDIS_DB = int(REDIS_CONFIG.get("db", 0))
