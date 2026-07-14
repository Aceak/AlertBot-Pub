# alertbot/utils/logger.py

import logging
import sys
from typing import Optional
from config import KEEP_DAYS
from logging.handlers import TimedRotatingFileHandler

_logger: Optional[logging.Logger] = None
log: logging.Logger = logging.getLogger("AlertBot")

class LogLevel:
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    PLAIN = logging.DEBUG  # 与 DEBUG 同级
    
LEVEL_SHORT_NAMES = {
    logging.DEBUG: "DEBG",
    logging.INFO: "INFO",
    logging.WARNING: "WARN",
    logging.ERROR: "ERRO",
    logging.CRITICAL: "CRIT",
}

class LevelShortNameFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.level4 = LEVEL_SHORT_NAMES.get(record.levelno, record.levelname[:4])
        return True

def init_logger(debug: bool, log_to_file: bool, log_path: str):
    global _logger, log
    if _logger is not None:
        return

    level = LogLevel.DEBUG if debug else LogLevel.INFO
    logger = logging.getLogger("AlertBot")
    logger.setLevel(level)

    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(process)d] [%(level4)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    short_name = LevelShortNameFilter()
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(short_name)
    logger.addHandler(stream_handler)

    if log_to_file:
        from os import makedirs
        from os.path import dirname, exists
        dir_path = dirname(log_path)
        if dir_path and not exists(dir_path):
            makedirs(dir_path, exist_ok=True)
        file_handler = TimedRotatingFileHandler(
            filename=log_path,
            when="midnight",
            interval=1,
            backupCount=KEEP_DAYS,
            encoding="utf-8",
            delay=False,
            utc=False
        )
        file_handler.setFormatter(formatter)
        file_handler.addFilter(short_name)

        logger.addHandler(file_handler)

    logger.propagate = False
    _logger = logger
    log = logger

    def plain(msg: str):
        if not debug:
            return  # 非调试模式下不输出
        record = logger.makeRecord(
            name=logger.name,
            level=LogLevel.PLAIN,
            fn="", lno=0, msg=msg, args=None, exc_info=None
        )
        for handler in logger.handlers:
            original_formatter = handler.formatter
            handler.setFormatter(logging.Formatter("%(message)s"))
            handler.handle(record)
            handler.setFormatter(original_formatter)

    logger.plain = plain