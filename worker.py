# worker.py
from multiprocessing import Process, Semaphore
import json, time, traceback, os, signal, sys
from utils.redis import rediscli
from utils.logger import log, init_logger
from config import DEBUG_MODE, LOG_TO_FILE, LOG_FILE_PATH
from worker.alert_worker import handle_alert_task
from worker.exec_worker import handle_exec_task

QUEUE_NAME = "alertbot:queue"

TASK_HANDLER_MAP = {
    "alert": handle_alert_task,
    "callback": handle_exec_task,
}

CPU_CORES = os.cpu_count() or 2
DEFAULT_CONCURRENCY = CPU_CORES * 2
sem = Semaphore(DEFAULT_CONCURRENCY)

init_logger(
    debug=DEBUG_MODE,
    log_to_file=LOG_TO_FILE,
    log_path=LOG_FILE_PATH
)

log.debug(f"[WRK] 任务调度器最大并发数已设置为: {DEFAULT_CONCURRENCY}（CPU 核心数: {CPU_CORES}）")
log.info(f"[WRK] 任务调度器启动，监听队列: {QUEUE_NAME}")

def main_worker():
    while True:
        try:
            task = rediscli._redis.blpop(QUEUE_NAME, timeout=0)
            if not task:
                log.debug("[WRK] 无任务，等待中...")
                continue

            _, value = task
            task_obj = json.loads(value)
            task_id = task_obj.get("data", {}).get("id") or task_obj.get("data", {}).get("event_id")
            log.debug(f"[WRK] 从队列中获取到任务: {task_id}")
            log.debug(f"[WRK] [{task_id}] 任务数据:")
            log.plain(json.dumps(task_obj, indent=2, ensure_ascii=False))
            task_type = task_obj.get("type")
            data = task_obj.get("data", {})
            log.debug(f"[WRK] [{task_id}] 任务类型：{task_type}")
            handler = TASK_HANDLER_MAP.get(task_type)
            if not handler:
                log.warning(f"[WRK] [{task_id}] 未知任务类型: {task_type}")
                continue
            log.info(f"[WRK] [{task_id}] 任务开始处理...")
            Process(target=handler, args=(data,)).start()

        except Exception as e:
            log.error(f"[WRK] [{task_id}] 主调度器异常: {e}\n{traceback.format_exc()}")
            time.sleep(2)

def exit_handler(_signum, _frame):
    log.warning("[WRK] 收到退出信号，正在退出任务调度器···")
    sys.exit(0)

def run_with_release(handler, data):
    try:
        handler(data)
    finally:
        sem.release()

signal.signal(signal.SIGTERM, exit_handler)  # Supervisor
signal.signal(signal.SIGINT, exit_handler) 

if __name__ == "__main__":
        main_worker()
