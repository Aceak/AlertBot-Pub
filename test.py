import requests
import json
from typing import Tuple
from config import RC_URL, RC_APP_KEY, RC_NONCE, RC_TIMESTAMP, RC_SIGNATURE, RC_FROM_USER_ID, RC_TO_GROUP_ID

def send_rc_msg(message: dict) -> Tuple[bool, str]:
    if not RC_URL:
        return False, "未配置移动办公通知（config.yaml 中 notify.rc）"

    # 不要对message做unicode编码,但还是要有{"content": "Hello"}这样的格式
    # content = {"content": message}
    content = json.dumps(message, ensure_ascii=False)

    payload = f"fromUserId={RC_FROM_USER_ID}&toGroupId={RC_TO_GROUP_ID}&objectName=RC:TxtMsg&isIncludeSender=1&content=" + json.dumps(content)

    headers = {
        "RC-App-Key": RC_APP_KEY,
        "RC-Nonce": RC_NONCE,
        "RC-Timestamp": RC_TIMESTAMP,
        "RC-Signature": RC_SIGNATURE,
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(RC_URL, data=payload, headers=headers)
    print("[移动办公] 移动办公响应: ")
    print(json.dumps(response.json(), ensure_ascii=False))
    # 如果响应码不是 200，打印错误信息
    if response.status_code != 200:
        return False, f"移动办公响应失败, 状态码: {response.status_code}, 响应内容: {response.text}"
    return True, ""

if __name__ == "__main__":
    success, err = send_rc_msg("API测试")
    if success:
        print("发送成功")
    else:
        print("发送失败，报错信息：", err)
