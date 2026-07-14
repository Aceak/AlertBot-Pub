# utils/skip_rules.py

rules = [
    {
        "id": "忽略 Docker 容器的磁盘只读告警",
        "description": "只读磁盘挂载路径为 Docker runtime，忽略该类容器告警",
        "enabled": True,
        "expr": (
            "('只读' in alert.get('rule_name', '') or '磁盘只读' in alert.get('rule_name', '')) "
            "and alert.get('tags_map', {}).get('path', '').startswith('/run/docker')"
        )
    }
]
