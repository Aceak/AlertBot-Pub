# gunicorn 配置文件
import multiprocessing
from config import BIND_HOST, BIND_PORT, DEBUG_MODE, LOG_TO_FILE, LOG_FILE_PATH, ACCESS_LOG_PATH
from utils.redis import redis_status
from utils.logger import init_logger, log
from utils.addr import get_listen_addresses

init_logger(DEBUG_MODE, LOG_TO_FILE, LOG_FILE_PATH)

errorlog = "/dev/null"

# gunicorn_error_logger = logging.getLogger("gunicorn.error")
# gunicorn_error_logger.handlers.clear()
# for handler in log.handlers:
#     gunicorn_error_logger.addHandler(handler)
# gunicorn_error_logger.setLevel(LogLevel.DEBUG if DEBUG_MODE else LogLevel.INFO)

if redis_status():
    workers = multiprocessing.cpu_count() * 2 + 1
    log.debug("[API] Redis 可用，开启多进程")
else:
    workers = 1
    log.warning("[API] Redis 不可用，降级为单进程")

log.info(f"[API] 监听器启动")
for url in get_listen_addresses(5000):
    log.debug(f"[API] 监听地址: {url}")
bind = f"{BIND_HOST}:{BIND_PORT}"
proxy_protocol = True
proxy_allow_ips = "127.0.0.1"
workers = multiprocessing.cpu_count() * 2 + 1  # 推荐公式
threads = 2

loglevel = "debug"
accesslog = ACCESS_LOG_PATH  # stdout

# 控制日志格式（可选）
access_log_format = '%(t)s [%(h)s] [%(m)s] %(s)s %(U)s%(q)s %(L)s s'

# 可选：自定义进程名、超时等
timeout = 30
proc_name = "alertbot"

def on_exit(_server):
    log.warning("[API] 收到退出信号，正在退出监听器···")
