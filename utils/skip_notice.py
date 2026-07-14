from utils.rules import rules

class _RuleEngine:
    def __init__(self, ruleset):
        self.ruleset = ruleset

    def _safe_eval(self, expr: str, alert: dict) -> bool:
        try:
            return eval(expr, {"__builtins__": {}}, {"alert": alert})
        except Exception:
            return False

    def should_skip(self, alert: dict) -> (bool, str):
        for rule in self.ruleset:
            if not rule.get("enabled", True):
                continue
            if self._safe_eval(rule.get("expr", ""), alert):
                return True, f"{rule['id']}，原因： {rule['description']}"
        return False, ""

# 模块级单例
_engine = _RuleEngine(rules)

# 暴露给外部的唯一入口函数
def skip_notify(alert: dict) -> (bool, str):
    return _engine.should_skip(alert)