import shutil
import uuid
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    # 仅用于类型标注；避免在未安装 fastapi 时导入失败
    from fastapi import UploadFile
else:
    UploadFile = Any

from app.config import settings


def ensure_directories() -> None:
    """
    确保项目运行所需的静态文件目录存在：
    - static/
    - static/uploads/
    - static/results/
    """
    for d in (settings.STATIC_DIR, settings.UPLOAD_DIR, settings.RESULT_DIR):
        Path(d).mkdir(parents=True, exist_ok=True)


async def save_upload_file(upload_file: UploadFile, upload_dir: str) -> str:
    """
    保存 FastAPI 上传的文件到指定目录，返回保存后的文件名（仅文件名，不含目录）。
    - 文件名使用 UUID 避免冲突
    - 保留原始扩展名（若有）
    """
    ensure_directories()

    suffix = Path(upload_file.filename or "").suffix
    filename = f"{uuid.uuid4().hex}{suffix}"
    dest_path = Path(upload_dir) / filename

    try:
        with dest_path.open("wb") as f:
            shutil.copyfileobj(upload_file.file, f)
    finally:
        # Starlette/FastAPI 的 UploadFile.close 是 async
        await upload_file.close()

    return filename


def get_file_url(filename: str, directory: str) -> str:
    """
    将本地目录 + 文件名转为前端可访问的静态资源 URL。

    约定：FastAPI 通过 app.mount("/static", StaticFiles(directory="static"), ...) 提供静态文件，
    因此形如：
      - directory="static/uploads", filename="a.jpg"  -> "/static/uploads/a.jpg"
      - directory="static/results", filename="b.jpg"  -> "/static/results/b.jpg"
    """
    dir_posix = (directory or "").replace("\\", "/").lstrip("./")

    # 去掉磁盘上的 static/ 前缀，转成 URL 的 /static/ 前缀
    if dir_posix == "static":
        relative = ""
    elif dir_posix.startswith("static/"):
        relative = dir_posix[len("static/") :]
    else:
        # 兼容传入 "uploads" / "results" 等情况
        relative = dir_posix

    if relative:
        return f"/static/{relative.rstrip('/')}/{filename}"
    return f"/static/{filename}"
