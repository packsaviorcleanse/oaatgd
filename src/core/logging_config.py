# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from logging import StreamHandler, Filter, Formatter, getLogger, INFO, DEBUG
from src.shared.settings import settings


class RequestIdFilter(Filter):
    def filter(self, record):
        if not getattr(record, "request_id", False):
            record.request_id = "-"
        return True


level = DEBUG if settings.debug else INFO


def setup_logging():
    console = StreamHandler()
    console.setFormatter(Formatter("%(asctime)s : %(request_id)s : %(levelname)s : %(message)s"))

    logger = getLogger("app")
    logger.setLevel(level)
    logger.addHandler(console)
    logger.addFilter(RequestIdFilter())
