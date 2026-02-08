"""
FastAPI backend for Learn with Jiji - AI Learning Companion.
Main API endpoint: POST /ask-jiji
"""
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import os
from dotenv import load_dotenv

from app.models import QueryRequest, QueryResponse, ResourceResponse, ErrorResponse
from app.database import search_resources, save_query
from app.auth import get_user_id_from_header, generate_mocked_answer

load_dotenv()

app = FastAPI(
    title="Learn with Jiji API",
    description="Backend API for Learn with Jiji - AI Learning Companion",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Learn with Jiji API is running", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post(
    "/ask-jiji",
    response_model=QueryResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def ask_jiji(
    request: QueryRequest,
    authorization: Optional[str] = Header(None, alias="Authorization")
):
    """
    Main endpoint: Accepts a user query and returns an answer with relevant resources.
    
    **Request:**
    - query: User's learning question (string, 1-500 characters)
    
    **Response:**
    - answer: Mocked AI-generated answer text
    - resources: List of relevant learning resources (PPT/Video URLs)
    
    **Authentication:**
    - Accepts optional Authorization header: "Bearer <user_id>"
    - If not provided, uses default demo user
    """
    try:
        # Extract user ID from authorization header
        user_id = get_user_id_from_header(authorization)
        
        # Validate query
        query_text = request.query.strip()
        if not query_text:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Save query to database
        try:
            save_query(user_id, query_text)
        except Exception as e:
            # Log error but don't fail the request
            print(f"Warning: Failed to save query: {e}")
        
        # Generate mocked answer
        answer = generate_mocked_answer(query_text)
        
        # Search for relevant resources
        try:
            resources_data = search_resources(query_text, user_id)
        except Exception as e:
            # If resource search fails, return empty resources
            print(f"Warning: Failed to fetch resources: {e}")
            resources_data = []
        
        # Format resources
        resources = [
            ResourceResponse(
                id=resource.get("id"),
                title=resource.get("title", "Untitled"),
                type=resource.get("type", "unknown"),
                url=resource.get("url", "")
            )
            for resource in resources_data
        ]
        
        return QueryResponse(answer=answer, resources=resources)
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

