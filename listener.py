# 注册所有 blueprint，启动 Flask

from flask import Flask
from router import register_blueprints
from utils.logger import init_logger
from config import BIND_HOST, BIND_PORT, DEBUG_MODE, LOG_TO_FILE, LOG_FILE_PATH

init_logger(
    debug=DEBUG_MODE,
    log_to_file=LOG_TO_FILE,
    log_path=LOG_FILE_PATH
)
app = Flask(__name__)
register_blueprints(app)

if __name__ == '__main__':
    app.run(host=BIND_HOST, port=BIND_PORT, debug=DEBUG_MODE)
