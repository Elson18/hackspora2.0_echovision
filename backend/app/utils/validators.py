from typing import List
from fastapi import UploadFile
from core.exceptions import PortalException

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_ATTACHMENTS = 5

def validate_uploaded_file(file: UploadFile):
    filename = file.filename or ""
    ext = filename.split(".")[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise PortalException(
            code="INVALID_FILE_TYPE",
            message=f"File extension '.{ext}' is not supported. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # We can't always check size without reading, so we'll read chunk or size if available.
    # Note: FastAPI/Starlette UploadFile has a size property in newer versions, or we can check via spooled file.
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    
    if size > MAX_FILE_SIZE:
        raise PortalException(
            code="FILE_TOO_LARGE",
            message=f"File '{filename}' exceeds the maximum allowed size of 5MB."
        )

def validate_attachments_count(existing_count: int, new_count: int):
    if existing_count + new_count > MAX_ATTACHMENTS:
        raise PortalException(
            code="MAX_ATTACHMENTS_EXCEEDED",
            message=f"Maximum allowed attachments is {MAX_ATTACHMENTS}. Currently has {existing_count}, trying to add {new_count}."
        )
