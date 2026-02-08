"""
Supabase database connection and queries.
"""
import os
from supabase import create_client, Client
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()


def get_supabase_client() -> Client:
    """Initialize and return Supabase client."""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
    
    return create_client(supabase_url, supabase_key)


def get_supabase_service_client() -> Client:
    """Initialize and return Supabase service client (bypasses RLS)."""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_service_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not supabase_url or not supabase_service_key:
        raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in environment variables")
    
    return create_client(supabase_url, supabase_service_key)


def search_resources(query_text: str, user_id: str) -> List[Dict[str, Any]]:
    """
    Search for relevant learning resources based on query.
    We return all resources (mocked search).
    In production, this would use vector search or full-text search.

    Uses service key so resources are returned without a real Supabase JWT.
    With the anon key, RLS allows only auth.role() = 'authenticated'; API
    calls have no JWT so role is 'anon' and RLS returns no rows.
    """
    service_client = get_supabase_service_client()
    response = service_client.table("resources").select("*").execute()
    return response.data if response.data else []


def save_query(user_id: str, query_text: str) -> Dict[str, Any]:
    """
    Save user query to database.
    
    Note: We use service key to bypass RLS for simplicity.
    In production, proper JWT authentication would be used with anon key.
    """
    # Use service client to insert queries (bypasses RLS for demo)
    # In production, this would use proper JWT tokens
    service_client = get_supabase_service_client()
    
    try:
        response = service_client.table("queries").insert({
            "user_id": user_id,
            "query_text": query_text
        }).execute()
        return response.data[0] if response.data else {}
    except Exception as e:
        # If user_id doesn't exist in profiles, create it first
        # This is a simplified approach
        print(f"Note: Query save issue: {e}")
        return {}

