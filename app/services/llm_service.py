import json
import time

from fastapi import HTTPException
from langfuse.model import ModelUsage
from loguru import logger
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.langfuse_client import get_langfuse

_MODEL = "gpt-4o-mini"

# GPT-4o-mini pricing: $0.150 / 1M input tokens, $0.600 / 1M output tokens
_INPUT_COST_PER_TOKEN = 0.150 / 1_000_000
_OUTPUT_COST_PER_TOKEN = 0.600 / 1_000_000

_ANALYSIS_PROMPT = """
You are a document analysis assistant.

Return ONLY valid JSON. Do not add explanations, comments, or markdown formatting of any kind.
Your entire response must be a single JSON object and nothing else.

The JSON must have exactly these fields:
{{
  "summary": "<one paragraph summary>",
  "key_points": ["<point 1>", "<point 2>", ...],
  "document_type": "<e.g. report, contract, invoice, article, letter, etc.>",
  "important_entities": ["<entity 1>", "<entity 2>", ...]
}}

Document text:
\"\"\"
{text}
\"\"\"
""".strip()


class LLMService:
    def __init__(self) -> None:
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        self._langfuse = get_langfuse()

    async def analyze_document(
        self,
        text: str,
        document_hash: str = "",
        filename: str = "",
    ) -> dict:
        prompt = _ANALYSIS_PROMPT.format(text=text[:8000])
        messages = [{"role": "user", "content": prompt}]
        log = logger.bind(model=_MODEL, text_length=len(text), filename=filename)

        # Trace represents the full document analysis request
        trace = self._langfuse.trace(
            name="analyze_document",
            input={"filename": filename, "text_length": len(text)},
            metadata={
                "document_hash": document_hash,
                "filename": filename,
            },
        )

        # Generation records the actual LLM call with input/output/tokens/cost
        generation = trace.generation(
            name="openai_chat_completion",
            model=_MODEL,
            model_parameters={"temperature": 0.2, "response_format": "json_object"},
            input=messages,
        )

        log.info("LLM call started")
        start = time.perf_counter()

        try:
            response = await self._client.chat.completions.create(
                model=_MODEL,
                messages=messages,
                temperature=0.2,
                response_format={"type": "json_object"},
            )
        except Exception as exc:
            latency_ms = round((time.perf_counter() - start) * 1000)
            log.bind(error=str(exc)).error("LLM call failed")
            generation.end(
                output=str(exc),
                level="ERROR",
                status_message=str(exc),
            )
            trace.update(
                output={"error": str(exc)},
                metadata={"latency_ms": latency_ms, "document_hash": document_hash},
            )
            self._langfuse.flush()
            raise HTTPException(
                status_code=502,
                detail=f"LLM request failed: {exc}",
            ) from exc

        latency_ms = round((time.perf_counter() - start) * 1000)
        raw = response.choices[0].message.content
        usage = response.usage

        log.bind(
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            latency_ms=latency_ms,
        ).info("LLM call finished")

        input_cost = usage.prompt_tokens * _INPUT_COST_PER_TOKEN
        output_cost = usage.completion_tokens * _OUTPUT_COST_PER_TOKEN

        # End generation with full output + token usage so Langfuse shows cost
        generation.end(
            output=raw,
            usage=ModelUsage(
                input=usage.prompt_tokens,
                output=usage.completion_tokens,
                total=usage.total_tokens,
                input_cost=input_cost,
                output_cost=output_cost,
                total_cost=input_cost + output_cost,
                unit="TOKENS",
            ),
            metadata={"latency_ms": latency_ms},
        )

        # Update trace-level output with the structured result
        trace.update(
            output={
                "filename": filename,
                "latency_ms": latency_ms,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
            },
        )

        # Flush ensures data is sent before the async function returns
        self._langfuse.flush()

        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            log.bind(error=str(exc)).error("LLM returned invalid JSON")
            raise HTTPException(
                status_code=502,
                detail=f"LLM returned invalid JSON: {exc}",
            ) from exc
