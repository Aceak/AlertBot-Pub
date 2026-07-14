# 处理回调执行，调用 ansible，并通知用户

from flask import Blueprint, request, jsonify, make_response
import json
from utils.crypto import decrypt_lark_callback
from utils.logger import log
from utils.redis import enqueue_task
from config import WEBHOOK_TOKEN

blueprint = Blueprint("callback", __name__)

@blueprint.route("/callback", methods=["POST"])
def callback():
    log.debug("[API] 收到回调任务")
    body = request.get_data().decode()
    log.debug("[API]请求内容:")
    log.plain(json.dumps(json.loads(body), indent=2, ensure_ascii=False))
    token = request.args.get("token")
    if not token or token != WEBHOOK_TOKEN:
        return make_response(jsonify({
            "status": "error", 
            "message": "Unauthorized"}), 401)
    try:
        body = request.get_json(force=True)
        response_data = handle_lark_event(body)
        return jsonify(response_data)
    except Exception as e:
        log.error(f"[API] 飞书回调处理异常: {e}")
        return make_response(jsonify({"code": -1, "msg": str(e)}), 500)

def handle_lark_event(body):
    if "encrypt" in body:
        # 解密飞书数据
        plain = decrypt_lark_callback(body["encrypt"])
        log.debug("[API] 解密后数据:")
        log.plain(json.dumps(plain, indent=2, ensure_ascii=False))

        # URL 验证
        if plain.get("type") == "url_verification":
            return {"challenge": plain["challenge"]}

        # 飞书消息回调事件
        event_type = plain.get("header", {}).get("event_type")
        event_id = plain.get("header", {}).get("event_id")
        log.debug(f"[API] 当前事件类型: {event_type}，事件ID: {event_id}")

        if event_type == "card.action.trigger":
            event = plain["event"]
            log.debug(f"[API] 即将执行命令: {event['action']['value']['action']}")
            log.plain(json.dumps(event, indent=2, ensure_ascii=False))
            
            data = {
                "event_id": event_id,
                "command": event['action']['value']['action'],
                "act_num": event['action']['value']['act_num'],
                "pre_act": event['action']['value']['pre_action']
            }
            
            success, err = enqueue_task(data, "callback")
            if not success:
                log.error(f"[API] 回调任务 {event_id} 入队失败: {err}")
            log.debug(f"[API] 回调任务 {event_id} 已加入队列")
            return {"code": 0, "msg": "命令已入队，将异步执行"}
        
        return {"code": -1, "msg": f"未知事件类型: {event_type}"}

    # 非加密请求兼容处理
    if body.get("type") == "url_verification":
        return {"challenge": body["challenge"]}

    return {"code": 0, "msg": "非加密请求"}


