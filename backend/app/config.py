from pydantic import BaseModel
from typing import Optional
import os


class Settings(BaseModel):
    APP_NAME: str = "RSOD Detection Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    STATIC_DIR: str = "static"
    UPLOAD_DIR: str = "static/uploads"
    RESULT_DIR: str = "static/results"
    
    YOLO_MODEL_PATH: str = "yolo11n.pt"
    CONFIDENCE_THRESHOLD: float = 0.5
    IOU_THRESHOLD: float = 0.45
    
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000"]


def get_settings() -> Settings:
    settings = Settings()
    
    env_file = ".env"
    if os.path.exists(env_file):
        # Windows 下默认编码可能是 gbk，而 .env 往往是 UTF-8（或带 BOM），
        # 这里做一个多编码兜底，避免因解码失败导致服务无法启动。
        content = None
        for enc in ("utf-8-sig", "utf-8", "gbk"):
            try:
                with open(env_file, "r", encoding=enc) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue

        if content is None:
            # 最后的兜底：忽略非法字符，保证应用至少能启动
            with open(env_file, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

        for raw_line in content.splitlines():
            line = raw_line.strip()
            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                if hasattr(settings, key):
                    try:
                        setattr(settings, key, type(getattr(settings, key))(value))
                    except ValueError:
                        pass
    
    return settings


settings = get_settings()
