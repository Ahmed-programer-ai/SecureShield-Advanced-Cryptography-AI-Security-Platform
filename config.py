import os


class Config:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE = os.path.join(BASE_DIR, "secureshield.db")
    FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
    MAX_CONTENT_LENGTH = 25 * 1024 * 1024
