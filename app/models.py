"""
Data models for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class QueryRequest(BaseModel):
    """Request model for /ask-jiji endpoint."""
    query: str = Field(..., min_length=1, max_length=500, description="User's learning query")


class ResourceResponse(BaseModel):
    """Resource model in response."""
    id: int
    title: str
    type: str  # 'ppt' or 'video'
    url: str


class QueryResponse(BaseModel):
    """Response model for /ask-jiji endpoint."""
    answer: str
    resources: List[ResourceResponse]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None

