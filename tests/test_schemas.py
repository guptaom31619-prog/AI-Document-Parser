"""Tests for Pydantic schema validation."""

import pytest
from pydantic import ValidationError

from app.schemas.document import DocumentAnalysisResponse, LLMAnalysis


def test_llm_analysis_valid():
    analysis = LLMAnalysis(
        summary="A test document",
        key_points=["point 1", "point 2"],
        document_type="report",
        important_entities=["Entity A"],
    )
    assert len(analysis.key_points) == 2
    assert analysis.document_type == "report"


def test_llm_analysis_missing_field():
    with pytest.raises(ValidationError):
        LLMAnalysis(  # type: ignore[call-arg]
            key_points=[],
            document_type="report",
            important_entities=[],
        )


def test_document_analysis_response_valid():
    analysis = LLMAnalysis(
        summary="Summary",
        key_points=[],
        document_type="invoice",
        important_entities=[],
    )
    resp = DocumentAnalysisResponse(
        filename="invoice.pdf",
        text_length=300,
        llm_analysis=analysis,
        cached=False,
    )
    assert resp.cached is False
    assert resp.filename == "invoice.pdf"
    assert resp.text_length == 300


def test_document_analysis_response_cached_flag():
    analysis = LLMAnalysis(
        summary="Cached summary",
        key_points=["p1"],
        document_type="contract",
        important_entities=["Acme Corp"],
    )
    resp = DocumentAnalysisResponse(
        filename="contract.pdf",
        text_length=1500,
        llm_analysis=analysis,
        cached=True,
    )
    assert resp.cached is True
    assert resp.llm_analysis.important_entities == ["Acme Corp"]
