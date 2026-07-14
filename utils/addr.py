import socket

def get_listen_addresses(port: int) -> list[str]:
    try:
        hostname = socket.gethostname()
        ips = socket.gethostbyname_ex(hostname)[2]

        # 加上回环地址（放前面）
        if '127.0.0.1' not in ips:
            ips.append('127.0.0.1')

        # 去重
        ips = list(set(ips))

        # 排序：回环地址优先，其它按字符串长度排序
        ips.sort(key=lambda ip: (0 if ip.startswith('127.') else 1, len(ip)))

        return [f"http://{ip}:{port}" for ip in ips]
    except socket.gaierror:
        return [f"http://127.0.0.1:{port}"]