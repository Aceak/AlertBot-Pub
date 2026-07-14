# 通用 send_notification(title, body) 封装

from typing import Tuple
import requests    
import re
import json
import urllib.parse
from datetime import datetime
from utils.logger import log
from services.lark_api import send_template_card
from config import BARK_TOKEN, BARK_SERVER, WEBHOOK_URL, NOTIFY_METHOD, ALERT_TEMPLATE_ID, ALERT_TEMPLATE_VERSION, EXEC_TEMPLATE_ID, EXEC_TEMPLATE_VERSION, RECOVER_TEMPLATE_ID, RECOVER_TEMPLATE_VERSION
from config import RC_URL, RC_APP_KEY, RC_NONCE, RC_TIMESTAMP, RC_SIGNATURE, RC_FROM_USER_ID, RC_TO_GROUP_ID


def send_notification(content: dict, type: str, task_id: str) -> Tuple[bool, str]:

    if NOTIFY_METHOD == "bark":
        log.debug(f"[WRK] [{task_id}] 发送 Bark 通知")
        return send_bark_notification(content, type)
    elif NOTIFY_METHOD == "webhook":
        log.debug(f"[WRK] [{task_id}] 发送 Webhook 通知")
        return send_webhook_notification(content, type)
    elif NOTIFY_METHOD == "lark":
        log.debug(f"[WRK] [{task_id}] 发送飞书通知")
        return send_lark_notification(content, type)
    else:
        log.error(f"[WRK] [{task_id}] 通知失败] 不支持的通知方式: {NOTIFY_METHOD}")
        return False, f"不支持的通知方式: {NOTIFY_METHOD}"

def send_bark_notification(content: dict, type: str) -> Tuple[bool, str]:
    try:
        url = f"{BARK_SERVER}/{BARK_TOKEN}"
        if type == "exec":
            title = "命令执行结果"
        elif type == "alert":
            title = "告警通知"
        else:
            title = "通知"
        
        json_data = {
            "title": title,
            "body": content,
            "sound": "alarm",
            "group": "AlertBot",
            "isArchive": 1,
            "badge": 1,
            "icon": "https://day.app/assets/images/avatar.jpg",
        }

        response = requests.post(
            url,
            headers={"Content-Type": "application/json; charset=utf-8"},
            json=json_data,
            timeout=5
        )

        return response.status_code == 200, ""

    except Exception as e:
        return False, f"Bark 通知失败, {e}"


def send_webhook_notification(content: dict, type: str) -> Tuple[bool, str]:
    if type == "exec":
        event = "exec"
    elif type == "alert":
        event = "alert"
    else:
        event = "notify"
    try:
        json_data = {
            "event": event,
            "data": content
        }

        response = requests.post(
            WEBHOOK_URL,
            headers={"Content-Type": "application/json; charset=utf-8"},
            json=json_data,
            timeout=5
        )

        return response.status_code == 200, ""

    except Exception as e:
        return False, f"Webhook 通知失败, {e}"

# def send_wecom_notification(body: str, mentioned_list=None, mentioned_mobile_list=None) -> bool:
#     try:
#         data = {
#             "msgtype": "markdown",
#             "markdown": {
#                 "content": body,
#                 "mentioned_list": mentioned_list or [],
#                 "mentioned_mobile_list": mentioned_mobile_list or []
#             }
#         }

#         response = requests.post(
#             WEBHOOK_URL, 
#             headers={"Content-Type": "application/json; charset=utf-8"},
#             json=data, 
#             timeout=5
#         )
#         return response.status_code == 200 and response.json().get("errcode") == 0

#     except Exception as e:
#         print(f"[企业微信通知失败] {e}")
#         return False
    
def send_lark_notification(content: dict, type: str) -> Tuple[bool, str]:
    if type == "alert":
        return send_template_card(
            template_id=ALERT_TEMPLATE_ID,
            version=ALERT_TEMPLATE_VERSION,
            template_vars=content
        )
    elif type == "recovery":
        return send_template_card(
            template_id=RECOVER_TEMPLATE_ID,
            version=RECOVER_TEMPLATE_VERSION,
            template_vars=content
        )
    elif type == "exec":
        return send_template_card(
            template_id=EXEC_TEMPLATE_ID,
            version=EXEC_TEMPLATE_VERSION,
            template_vars=content
        )
    else:
        return False, f"飞书通知失败, 不支持该通知类型: {type}"

def convert_llm_output_to_wecom_markdown(llm_text: str, is_recovered: bool = False) -> str:

    # 标题加粗
    lines = llm_text.strip().splitlines()
    if lines:
        lines[0] = f"**{lines[0]}**"

    # 转换关键字段为 markdown 格式：加粗
    lines = [re.sub(r"^(告警名称|实例/IP|主机标识|资产组|时间|指标状态)：", r"**\1**：", line) for line in lines]

    # 加上阈值颜色提示（通过关键词“已超过阈值”、“已低于阈值”匹配）
    lines = [
        re.sub(r"(已超过阈值)", f"<font color=\"warning\">\\1</font>", line)
        for line in lines
    ]
    lines = [
        re.sub(r"(已低于阈值)", f"<font color=\"info\">\\1</font>", line)
        for line in lines
    ]

    # 加粗“建议/原因/命令”字段（保持段内格式）
    lines = [re.sub(r"^(建议|原因|命令)：", r"**\1**：", line) for line in lines]

    # 附加当前时间
    lines.append("")
    lines.append(f"<font color=\"comment\">发送时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</font>")

    return "\n".join(lines)

def send_rc_msg(message: dict, type: str) -> Tuple[bool, str]:
    # 未配置移动办公通知时直接跳过
    if not RC_URL:
        log.debug("[移动办公] 未配置移动办公通知，跳过发送")
        return True, ""

    if type == "alert":
        msg = make_rc_alert(message)
    elif type == "recovery":
        msg = make_rc_recovery(message)

    content = {"content": msg}
    encoded_content = urllib.parse.quote(json.dumps(content, ensure_ascii=False))
    payload = f"fromUserId={RC_FROM_USER_ID}&toGroupId={RC_TO_GROUP_ID}&objectName=RC:TxtMsg&isIncludeSender=1&content=" + encoded_content

    headers = {
        "RC-App-Key": RC_APP_KEY,
        "RC-Nonce": RC_NONCE,
        "RC-Timestamp": RC_TIMESTAMP,
        "RC-Signature": RC_SIGNATURE,
        "Content-Type": "application/x-www-form-urlencoded"
    }

    # 打印出完整请求体，有请求方法，Header，Body
    log.plain(f"[移动办公] 移动办公请求: POST {RC_URL}")
    log.plain(f"[移动办公] 移动办公请求头:\n {headers}")
    log.plain(f"[移动办公] 移动办公请求体:\n {payload}")

    response = requests.post(RC_URL, data=payload, headers=headers)
    log.debug("[移动办公] 移动办公响应: ")
    log.plain(json.dumps(response.json(), ensure_ascii=False))
    if response.status_code != 200:
        return False, f"移动办公响应失败, 状态码: {response.status_code}, 响应内容: {response.text}"
    return True, ""
        

def make_rc_alert(content: dict) -> str:
    lines = [
        f"【告警名称】{content.get('name', '')}",
        f"【发生时间】{content.get('time', '')}",
        f"【实例地址】{content.get('addr', '')}",
        f"【主机标识】{content.get('indent', '')}",
        f"【资产分组】{content.get('group', '')}",
        f"【指标状态】{content.get('status', '')}",
        "",
        f"可能原因：",
        f"1. {content.get('reason1', '')}",
        f"2. {content.get('reason2', '')}",
        f"3. {content.get('reason3', '')}",
        "",
        f"建议操作：",
        f"1. {content.get('advice1', '')}",
        f"2. {content.get('advice2', '')}",
        f"3. {content.get('advice3', '')}",
    ]
    return "\n".join(lines)

def make_rc_recovery(content: dict) -> str:
    lines = [
        f"服务恢复通知",
        f"【告警名称】{content.get('name', '')}",
        f"【发生时间】{content.get('time', '')}",
        f"【恢复时间】{content.get('recovery_time', '')}",
        f"【实例地址】{content.get('addr', '')}",
        f"【主机标识】{content.get('indent', '')}",
        f"【资产分组】{content.get('group', '')}",
        f"【指标状态】{content.get('status', '')}",
        "",
        f"优化建议：",
        f"1. {content.get('advice1', '')}",
        f"2. {content.get('advice2', '')}",
        f"3. {content.get('advice3', '')}",
    ]
    return "\n".join(lines)
