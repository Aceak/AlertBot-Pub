# alertbot/services/recovery.py

from datetime import datetime

def render_recovery_message(alert: dict) -> str:
    """
    构造告警恢复提示信息。
    """

    rule = alert.get("rule_name", "未知告警")
    instance = alert.get("tags_map", {}).get("instance", "-")
    cluster = alert.get("cluster", "-")
    group = alert.get("group_name", "-")
    verb = alert.get("tags_map", {}).get("verb", "-")
    resource = alert.get("tags_map", {}).get("resource", "-")

    # 获取恢复时间戳（优先使用最后评估时间）
    ts = alert.get("last_eval_time") or alert.get("first_trigger_time")
    if ts:
        time_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
    else:
        time_str = "未知时间"

    return f"""告警恢复通知

- 告警名称：{rule}
- 实例：{instance}
- 所属集群：{cluster}
- 所属业务组：{group}
- 操作类型：{verb} /{resource}
- 恢复时间：{time_str}
- 恢复结果：系统指标恢复正常
"""
