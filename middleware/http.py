# middleware/logger.py
from flask import request, g
import time
from logger import logger  # 使用你自己的 logger

def log_request_response(app):
    @app.before_request
    def before_request_func():
        g.start_time = time.time()
        g.request_data = request.get_data(as_text=True)
        logger.info(f"[INCOMING] {request.method} {request.url}")
        logger.info(f"Headers: {dict(request.headers)}")
        if g.request_data:
            logger.info(f"Body: {g.request_data}")

    @app.after_request
    def after_request_func(response):
        duration = time.time() - g.get('start_time', time.time())
        logger.info(f"[RESPONSE] {request.method} {request.url} - Status: {response.status_code}")
        logger.info(f"Response Headers: {dict(response.headers)}")
        logger.info(f"Response Body: {response.get_data(as_text=True)}")
        logger.info(f"Duration: {duration:.4f}s")
        return response
