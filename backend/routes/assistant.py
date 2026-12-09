"""API routes for the DiscDockNet AI Research Assistant."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantSourceItem,
    AssistantStatusOut,
)
from services.chatbot_retrieval import SUGGESTED_QUESTIONS, get_dataset_counts
from services.chatbot_service import answer_question
from services.llm_provider import LLMConfigurationError, get_llm_provider

router = APIRouter(prefix="/api/assistant", tags=["Research Assistant"])


@router.get("/status", response_model=AssistantStatusOut, summary="Get Research Assistant configuration and dataset status")
def get_assistant_status(db: Session = Depends(get_db)):
    counts = get_dataset_counts(db)
    try:
        provider = get_llm_provider()
        status = provider.get_status()
    except LLMConfigurationError as exc:
        return AssistantStatusOut(
            provider="unconfigured",
            model="",
            configured=False,
            api_key_env_var="GEMINI_API_KEY",
            status_message=str(exc),
            suggested_questions=SUGGESTED_QUESTIONS,
            dataset_counts=counts,
        )

    return AssistantStatusOut(
        provider=status.provider,
        model=status.model,
        configured=status.configured,
        api_key_env_var=status.api_key_env_var,
        status_message=status.message,
        suggested_questions=SUGGESTED_QUESTIONS,
        dataset_counts=counts,
    )


@router.post("/chat", response_model=AssistantChatResponse, summary="Ask the DiscDockNet Research Assistant a question")
def chat_with_assistant(payload: AssistantChatRequest, db: Session = Depends(get_db)):
    try:
        provider = get_llm_provider()
    except LLMConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    reply = answer_question(
        db=db,
        question=payload.message,
        history=[{"role": turn.role, "content": turn.content} for turn in payload.history],
        provider=provider,
    )
    return AssistantChatResponse(
        answer=reply.answer,
        mode=reply.mode,
        provider=reply.provider,
        model=reply.model,
        configured=reply.configured,
        error=reply.error,
        sources=[
            AssistantSourceItem(
                module=s.module,
                label=s.label,
                record_count=s.record_count,
                provenance=s.provenance,
            )
            for s in reply.sources
        ],
        disclaimer=reply.disclaimer,
    )
