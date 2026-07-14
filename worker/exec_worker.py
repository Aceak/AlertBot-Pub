# worker/exec_worker.py
import json
import os
import subprocess
import traceback
from utils.logger import log
from utils.json import decode_json
from services.llm import analyze_execute_result, clean_markdown_output
from services.notify import send_notification

def handle_exec_task(data: dict):
    try:
        event_id = data.get("event_id", "unknown")
        command = data.get("command", "")
        pre_act = data.get("pre_act", "")
        
        log.info(f"[{event_id}] 修复任务开始: {command}")
        proc = subprocess.run(command, shell=True, capture_output=True, text=True)

        result = {
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "returncode": proc.returncode
        }
        log.debug(f"[{event_id}] 任务执行结果:")
        log.plain(json.dumps(result, indent=2, ensure_ascii=False))

        raw_result = analyze_execute_result(data, result, event_id, pre_act)
        raw_result = clean_markdown_output(raw_result)
        llm_result = json.loads(raw_result)
        log.debug(f"[{event_id}] 分析结果: {json.dumps(llm_result, indent=2, ensure_ascii=False)}")

        success = send_notification(
            content=llm_result,
            type="exec",
            task_id=event_id
        )
        if success:
            log.info(f"[{event_id}] 发送执行结果通知成功")
        else:
            log.error(f"[{event_id}] 发送执行结果通知失败")

    except Exception as e:
        log.error(f"[{event_id}] 执行任务异常: {e}\n{traceback.format_exc()}")
