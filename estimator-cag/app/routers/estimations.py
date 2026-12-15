"""HTTP endpoints for typed software project estimates."""

import asyncio
from collections.abc import AsyncIterator

import structlog
from fastapi import APIRouter, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.dependencies import get_llm_wrapper
from app.prompts.loader import render_estimation_prompt
from app.schemas.estimation import EstimationRequest, EstimationResponse
from app.services.llm_wrapper import LLMWrapper

log = structlog.get_logger()
router = APIRouter(prefix="/api/v1", tags=["estimations"])
PROMPT_VERSION = "v1"


@router.post("/estimate", response_model=EstimationResponse)
async def create_estimation(
    request: EstimationRequest, wrapper: LLMWrapper = Depends(get_llm_wrapper)
) -> EstimationResponse:
    """Render a versioned prompt and return the model's free-text estimate."""
    system, user = render_estimation_prompt(request, version=PROMPT_VERSION)
    try:
        result = await asyncio.to_thread(wrapper.complete, system_prompt=system, user_message=user)
    except Exception as exc:
        log.error("estimation_endpoint_error", error=str(exc), error_type=type(exc).__name__)
        raise HTTPException(status_code=502, detail="Estimation provider failed") from exc
    return EstimationResponse(text=result["estimation"], prompt_version=PROMPT_VERSION)


@router.post("/estimate/stream")
async def create_estimation_stream(
    request: EstimationRequest, wrapper: LLMWrapper = Depends(get_llm_wrapper)
) -> EventSourceResponse:
    """Stream the same typed estimate over Server-Sent Events."""
    system, user = render_estimation_prompt(request, version=PROMPT_VERSION)

    async def event_generator() -> AsyncIterator[dict]:
        loop = asyncio.get_running_loop()
        chunks = wrapper.complete_stream(system_prompt=system, user_message=user)

        def next_chunk() -> str | None:
            try:
                return next(chunks)
            except StopIteration:
                return None

        try:
            while True:
                chunk = await loop.run_in_executor(None, next_chunk)
                if chunk is None:
                    break
                if chunk:
                    yield {"event": "token", "data": chunk}
            yield {"event": "done", "data": "[DONE]"}
        except Exception as exc:
            log.error("estimate_stream_failed", error=str(exc), error_type=type(exc).__name__)
            yield {"event": "error", "data": str(exc)}

    return EventSourceResponse(event_generator())
