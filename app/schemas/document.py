from pydantic import BaseModel, Field


class LLMAnalysis(BaseModel):
    summary: str
    key_points: list[str]
    document_type: str
    important_entities: list[str]


class DocumentAnalysisResponse(BaseModel):
    filename: str = Field(..., description="Original name of the uploaded file")
    text_length: int = Field(..., description="Total number of characters extracted")
    llm_analysis: LLMAnalysis
    cached: bool = Field(
        ..., description="Whether the result was served from Redis cache"
    )
