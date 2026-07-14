# 接收 Prometheus 等告警，入队到 Redis

import json
from flask import Blueprint, request, jsonify, make_response
from config import WEBHOOK_TOKEN
from utils.logger import log
from utils.redis import enqueue_task
from utils.skip_notice import skip_notify

blueprint = Blueprint("hook", __name__)

@blueprint.route("/hook", methods=["POST"])
def hook():
    log.debug("[API] 收到告警任务")
    log.debug("[API] 告警内容:")
    log.plain(json.dumps(request.get_json(force=True), indent=2, ensure_ascii=False))
    token = request.args.get("token")
    if not token or token != WEBHOOK_TOKEN:
        return make_response(jsonify({
            "status": "error", 
            "message": "Unauthorized"}), 401)
    
    try:
        alert_json = request.get_json(force=True)
        alert_id = str(alert_json["id"])
    except Exception as e:
        log.error(f"[API] 解析请求参数失败: {e}")
        return make_response(jsonify({
            "status": "error", 
            "message": "Invalid request body"}), 400)
    
    skip, reason = skip_notify(alert_json)
    if skip:
        log.debug(f"[API] 告警 {alert_id} 已被跳过，命中规则: {reason}")
        return make_response(jsonify({
            "status": "ok", 
            "message": "Skipped"}), 200)
    
    success, err = enqueue_task(alert_json, "alert")
    
    if not success:
        log.error(f"[API] 告警 {alert_id} 入队失败: {err}")
        return make_response(jsonify({
            "status": "error", 
            "message": "Internal server error"}), 500)
    log.debug(f"[API] 告警 {alert_id} 已加入队列")
    return make_response(jsonify({"status": "ok"}), 200)
