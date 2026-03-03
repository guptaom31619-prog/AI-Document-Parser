import email
import hashlib
import io
import re
from email.message import Message

from fastapi import HTTPException
from loguru import logger
from pypdf import PdfReader

from app.core.redis_client import RedisClient
from app.services.llm_service import LLMService


class DocumentService:
    """
    Handles document ingestion, text extraction, Redis caching, and LLM analysis.
    """

    def __init__(self) -> None:
        self._llm = LLMService()
        self._cache = RedisClient()

    async def process_document(self, filename: str, content: bytes) -> dict:
        log = logger.bind(filename=filename)
        name = filename.lower()

        if name.endswith(".pdf"):
            text = self._extract_pdf(content, filename)
        elif name.endswith(".eml"):
            text = self._extract_eml(content, filename)
        else:
            text = self._extract_txt(content, filename)

        log.info(
            "Text extraction complete",
        )
        log.bind(text_length=len(text)).debug("Extracted text length")

        cache_key = self._hash(text)
        cached = await self._cache.get(cache_key)

        if cached is not None:
            log.bind(cache_key=cache_key).info(
                "Cache hit — returning cached LLM result"
            )
            return {
                "filename": filename,
                "text_length": len(text),
                "llm_analysis": cached,
                "cached": True,
            }

        log.bind(cache_key=cache_key).info("Cache miss — calling LLM")
        llm_analysis = await self._llm.analyze_document(
            text,
            document_hash=cache_key,
            filename=filename,
        )
        await self._cache.set(cache_key, llm_analysis)

        return {
            "filename": filename,
            "text_length": len(text),
            "llm_analysis": llm_analysis,
            "cached": False,
        }

    def _hash(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _extract_pdf(self, content: bytes, filename: str) -> str:
        try:
            reader = PdfReader(io.BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages).strip()
        except Exception as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Failed to parse PDF '{filename}': {exc}",
            ) from exc

    def _extract_txt(self, content: bytes, filename: str) -> str:
        try:
            return content.decode("utf-8").strip()
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=422,
                detail=f"File '{filename}' is not valid UTF-8 text.",
            )

    def _extract_eml(self, content: bytes, filename: str) -> str:
        try:
            msg = email.message_from_bytes(content)
        except Exception as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Failed to parse email '{filename}': {exc}",
            ) from exc

        subject = msg.get("Subject", "").strip()
        body = self._extract_email_body(msg)

        return f"Subject: {subject}\n\n{body}".strip()

    def _extract_email_body(self, msg: Message) -> str:
        plain_parts: list[str] = []
        fallback_parts: list[str] = []

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = part.get("Content-Disposition", "")

                # Skip attachments
                if "attachment" in disposition:
                    continue

                payload = part.get_payload(decode=True)
                if payload is None:
                    continue

                charset = part.get_content_charset() or "utf-8"
                text = payload.decode(charset, errors="replace").strip()

                if content_type == "text/plain":
                    plain_parts.append(text)
                elif content_type == "text/html":
                    fallback_parts.append(text)
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or "utf-8"
                text = payload.decode(charset, errors="replace").strip()
                if msg.get_content_type() == "text/plain":
                    plain_parts.append(text)
                else:
                    fallback_parts.append(text)

        if plain_parts:
            return "\n\n".join(plain_parts)

        # Fallback: strip HTML tags crudely for readability
        raw = "\n\n".join(fallback_parts)
        return re.sub(r"<[^>]+>", " ", raw).strip()
