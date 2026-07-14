# 使用 subprocess 调用 ansible
import subprocess

def execute_ansible_action(cmd: str) -> dict:
    """
    执行 ansible ad-hoc 命令，并返回结果。
    
    :param cmd: 传入完整命令，如 "ansible 1.1.1.1 -m shell -a 'uptime'"
    :return: dict {code, stdout, stderr}
    """
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=60  # 防止卡住
        )

        return {
            "code": result.returncode,
            "stdout": result.stdout.decode("utf-8"),
            "stderr": result.stderr.decode("utf-8")
        }

    except subprocess.TimeoutExpired:
        return {
            "code": -1,
            "stdout": "",
            "stderr": "命令执行超时（60秒）"
        }

    except Exception as e:
        return {
            "code": -1,
            "stdout": "",
            "stderr": f"执行出错：{str(e)}"
        }
