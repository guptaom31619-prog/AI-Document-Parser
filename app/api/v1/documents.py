import uuid

from fastapi import APIRouter, HTTPException, UploadFile
from loguru import logger

from app.schemas.document import DocumentAnalysisResponse
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_CONTENT_TYPES = {"application/pdf", "text/plain", "message/rfc822"}
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".eml"}

_service = DocumentService()


@router.post("/upload", response_model=DocumentAnalysisResponse)
async def upload_document(file: UploadFile) -> DocumentAnalysisResponse:
    request_id = str(uuid.uuid4())
    log = logger.bind(request_id=request_id, filename=file.filename)

    log.info("Document upload started")

    _validate_file_type(file)

    content_bytes = await file.read()
    log.bind(size_bytes=len(content_bytes)).info("File received, starting processing")

    result = await _service.process_document(file.filename, content_bytes)

    log.bind(cached=result["cached"]).info("Document processing complete")

    return DocumentAnalysisResponse(**result)


def _validate_file_type(file: UploadFile) -> None:
    content_type_ok = file.content_type in ALLOWED_CONTENT_TYPES
    ext_ok = any(file.filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

    if not (content_type_ok or ext_ok):
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported file type '{file.content_type}'. "
                "Only PDF, TXT, and EML files are allowed."
            ),
        )
