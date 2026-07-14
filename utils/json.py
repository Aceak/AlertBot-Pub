import json

def decode_json(obj):
    if isinstance(obj, dict):
        new_obj = {}
        for k, v in obj.items():
            if isinstance(v, str):
                try:
                    parsed = json.loads(v)
                    new_obj[k] = decode_json(parsed)
                except (json.JSONDecodeError, TypeError):
                    new_obj[k] = v
            else:
                new_obj[k] = decode_json(v)
        return new_obj
    elif isinstance(obj, list):
        return [decode_json(i) for i in obj]
    else:
        return obj