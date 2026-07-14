# 具体实现飞书发送逻辑

from config import LARK_APP_ID, LARK_APP_SECRET, LARK_RECEIVE_ID
from utils.redis import rediscli
from utils.logger import log
from utils.json import decode_json
from typing import TypedDict, Optional, Tuple
import requests
import json


class TokenInfo(TypedDict):
    token: str
    expire: int

def get_token() -> Tuple[bool, str]:
    token = rediscli.get('lark_token')
    if token:
        return True, token
    token_info, err = fetch_token()
    if err:
        return False, err
    rediscli.set('lark_token', token_info["token"], token_info["expire"])
    return True, token_info["token"]

def fetch_token() -> Tuple[Optional[TokenInfo], Optional[str]]:
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal?receive_id_type=chat_id"
    payload = {
        "app_id": LARK_APP_ID,
        "app_secret": LARK_APP_SECRET
    }

    try:
        resp = requests.post(url, json=payload, timeout=5)
        resp.raise_for_status()
    except (Timeout, ConnectionError, RequestException) as e:
        msg = f"请求飞书 Token 接口异常: {str(e)}"
        return None, msg

    try:
        data = resp.json()
    except ValueError:
        msg = f"解析飞书响应 JSON 失败，响应内容: {resp.text}"
        return None, msg

    if "tenant_access_token" not in data or "expire" not in data:
        msg = f"飞书返回缺失字段: {data}"
        return None, msg

    return {
        "token": data["tenant_access_token"],
        "expire": data["expire"]
    }, None

def send_template_card(template_id: str, template_vars: dict, version: str ) -> Tuple[bool, str]:
    url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id"
    success, access_token = get_token()
    if not success:
        return False, f"获取飞书 Token 失败: {access_token}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    card_content = {
        "type": "template",
        "data": {
            "template_id": template_id,
            "template_version_name": version,
            "template_variable": template_vars
        }
    }

    payload = {
        "receive_id": LARK_RECEIVE_ID,
        "msg_type": "interactive",
        "content": json.dumps(card_content, ensure_ascii=False)
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=5)
        resp.raise_for_status()
        resp_json = resp.json()

        if resp_json.get("code", 1) != 0:
            msg = resp_json.get("msg", "unknown error")
            return False, f"飞书接口返回错误: {msg}"

        return True, ""

    except requests.RequestException as e:
        try:
            err_text = resp.text
        except:
            err_text = "(无响应体)"
        return False, f"请求异常: {e}，响应内容: {err_text}"

    except Exception as e:
        return False, f"未知异常: {e}"