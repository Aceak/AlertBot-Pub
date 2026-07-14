# worker/alert_worker.py
import json
import traceback
from datetime import datetime
from services.llm import analyze_alert, analyze_recovery, clean_markdown_output
from services.notify import send_notification, send_rc_msg
from utils.logger import log

QUEUE_NAME = "alertbot:alert:queue"

def handle_alert_task(data: dict):
    try:
        alert_id = data.get("id", "unknown")
        is_recovered = data.get("is_recovered", False)

        # 选择分析函数：恢复 vs 告警
        if is_recovered:
            raw_result = analyze_recovery(data, alert_id)
        else:
            raw_result = analyze_alert(data, alert_id)

        log.debug(f"[WRK] [{alert_id}] LLM 原始返回内容: {repr(raw_result)}")

        raw_result = clean_markdown_output(raw_result)
        llm_data = json.loads(raw_result)

        # 格式化时间
        llm_data["time"] = datetime.fromtimestamp(llm_data.get("time")).strftime("%Y-%m-%d %H:%M:%S")
        
        if is_recovered:
            llm_data["recovery_time"] = datetime.fromtimestamp(llm_data.get("recovery_time")).strftime("%Y-%m-%d %H:%M:%S")

        notify_type = "recovery" if is_recovered else "alert"
        
        log.debug(f"[WRK] [{alert_id}] 通知类型: {notify_type}")
        log.debug(f"[WRK] [{alert_id}] {'恢复' if is_recovered else '告警'}通知内容：")
        log.plain(json.dumps(llm_data, indent=2, ensure_ascii=False))

        success, err = send_notification(llm_data, notify_type, alert_id)
        
        rc_success, rc_err = send_rc_msg(llm_data, notify_type)
        if rc_success:
            log.debug(f"[WRK] [{alert_id}] 移动办公通知发送完成")
        else:
            log.error(f"[WRK] [{alert_id}] 移动办公通知发送失败, {rc_err}")
            
        if success:
            log.debug(f"[WRK] [{alert_id}] {'恢复' if is_recovered else '告警'}通知发送完成")
        else:
            log.error(f"[WRK] [{alert_id}] {'恢复' if is_recovered else '告警'}通知发送失败, {err}")
        


    except Exception as e:
        log.error(f"[WRK] [{data.get('id', 'unknown')}] 告警任务异常：{e}\n{traceback.format_exc()}")

