# 调用大模型分析告警内容

from typing import Tuple
import json
from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL
from utils.logger import log

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def load_prompt_template(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def cal_llm(payload: dict) -> Tuple[bool, str]:
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一个负责分析监控告警的 SRE 工程师"},
                {"role": "user", "content": payload},
            ],
            temperature=0.3,
            stream=False
        )
        log.debug(f"[WRK] 大模型分析请求成功")
        return True, response.choices[0].message.content
    except Exception as e:
        log.error(f"[WRK] 大模型分析请求失败", e)
        return False, str(e)
        


def analyze_alert(alert: dict, task_id: str) -> str:
    log.debug(f"[WRK] [{task_id}] 进入 LLM 请求")
    try:
        formatted_alert = json.dumps(alert, ensure_ascii=False, indent=2)
    except Exception as e:
        log.error(f"[WRK] [{task_id}] 格式化告警信息失败", e)
        formatted_alert = str(alert)

    prompt_template = load_prompt_template("templates/prompt")

    prompt = f"{prompt_template}\n\n以下是告警信息 JSON：\n\n{formatted_alert}"

    # 初始化 LLM 客户端
    log.debug(f"[WRK] [{task_id}] 已发起分析请求，请稍等···")
    success, resp = cal_llm(prompt)
    if not success:
        log.error(f"[WRK] [{task_id}] 调用大模型分析失败", resp)
        return resp
    return resp

def analyze_recovery(alert: dict, task_id: str) -> str:
    log.debug(f"[WRK] [{task_id}] 进入 LLM 请求")
    try:
        formatted_alert = json.dumps(alert, ensure_ascii=False, indent=2)
    except Exception as e:
        log.error(f"[WRK] [{task_id}] 格式化恢复信息失败", e)
        formatted_alert = str(alert)

    prompt_template = load_prompt_template("templates/recovery_prompt")

    prompt = f"{prompt_template}\n\n以下是恢复信息 JSON：\n\n{formatted_alert}"

    # 初始化 LLM 客户端
    log.debug(f"[WRK] [{task_id}] 已发起分析请求，请稍等···")
    success, resp = cal_llm(prompt)
    if not success:
        log.error(f"[WRK] [{task_id}] 调用大模型分析失败", resp)
        return resp
    return resp

def analyze_execute_result(action: str, result: str, task_id: str, pre_act: str) -> str:
    prompt_template = load_prompt_template("templates/ansible_prompt")
# 尝试解析 action 字典或 JSON 字符串
    try:
        action_data = action if isinstance(action, dict) else json.loads(action)
        act_num = action_data.get("act_num", "未知")
        action_cmd = action_data.get("action", "")
    except Exception as e:
        log.warning(f"[WRK] [{task_id}] action 解析失败，使用原始值：%s", e)
        act_num = "未知"
        action_cmd = action if isinstance(action, str) else str(action)

    # 解析 ansible 执行结果
    try:
        parsed_result = result if isinstance(result, dict) else json.loads(result)
        stdout = parsed_result.get("stdout", "").strip()
        stderr = parsed_result.get("stderr", "").strip()
    except Exception as e:
        log.error(f"[WRK] [{task_id}] 解析 Ansible 执行结果失败：%s", e)
        stdout = ""
        stderr = result.strip() if isinstance(result, str) else ""
        parsed_result = {"stdout": stdout, "stderr": stderr}

    prompt = prompt_template.format(
        act_num=act_num,
        action=action_cmd,
        pre_act=pre_act,
        ansible_result_json=json.dumps(parsed_result, ensure_ascii=False, indent=2)
    )

    # 请求分析
    log.debug(f"[WRK] [{task_id}] 已发起分析请求，请稍等···")
    success, resp = cal_llm(prompt)
    if not success:
        log.error(f"[WRK] [{task_id}] 调用大模型分析失败", resp)
        return resp
    return resp

def clean_markdown_output(raw_result: str) -> str:
    if raw_result.startswith("```"):
        lines = raw_result.strip().splitlines()
        if lines[0].startswith("```") and lines[-1].startswith("```"):
            return "\n".join(lines[1:-1])
    return raw_result.strip()
