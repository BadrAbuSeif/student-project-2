import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from app import schemas, crud

router = APIRouter(prefix="/posts", tags=["posts"])

UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
# امتدادات ممكن تتنفذ في المتصفح لما تتفتح من /uploads (خطر XSS)، فبنمنعها
IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
BLOCKED_EXTENSIONS = {".html", ".htm", ".svg", ".js", ".php", ".exe", ".bat", ".sh"}
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def save_file(file: UploadFile, images_only: bool = False) -> str:
    if images_only and file.content_type not in IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="الصورة لازم تكون jpg, png, webp أو gif")
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext in BLOCKED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"نوع الملف {ext} غير مسموح")
    filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, filename)
    size = 0
    with open(path, "wb") as buffer:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_FILE_SIZE:
                buffer.close()
                os.remove(path)
                raise HTTPException(status_code=413, detail="الملف أكبر من 10MB")
            buffer.write(chunk)
    return f"/uploads/{filename}"


@router.post("/", response_model=schemas.PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    title: str = Form(...),
    content: str = Form(...),
    image: Optional[UploadFile] = File(None),
    file: Optional[UploadFile] = File(None),
):
    image_url = await save_file(image, images_only=True) if image and image.filename else None
    file_url = await save_file(file) if file and file.filename else None
    return await crud.create_post(
        {"title": title, "content": content, "image": image_url, "file": file_url}
    )


@router.get("/", response_model=List[schemas.PostResponse])
async def list_posts(skip: int = 0, limit: int = 100):
    return await crud.get_posts(skip, limit)


@router.get("/{post_id}", response_model=schemas.PostResponse)
async def read_post(post_id: str):
    post = await crud.get_post(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@router.put("/{post_id}", response_model=schemas.PostResponse)
async def update_post(post_id: str, data: schemas.PostUpdate):
    post = await crud.update_post(post_id, data.model_dump(exclude_unset=True))
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: str):
    if not await crud.delete_post(post_id):
        raise HTTPException(status_code=404, detail="Post not found")