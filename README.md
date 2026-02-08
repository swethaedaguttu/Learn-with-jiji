# Learn with Jiji - Backend API

Backend service for Learn with Jiji, an AI-driven learning companion that personalizes how professionals learn about AI.

## Overview

This is a minimal FastAPI backend that powers Jiji's search & respond flow. It accepts user queries, retrieves relevant learning content from Supabase, and returns structured responses with mocked AI-generated answers and resource links.

## Tech Stack

- **Backend Framework**: FastAPI (Python 3.8+)
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth (mocked/simplified)
- **Storage**: Supabase Storage
- **Security**: Row Level Security (RLS) policies

## Project Structure

```
learn-with-jiji/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application and routes
│   ├── models.py            # Pydantic models for request/response
│   ├── database.py          # Supabase client and database queries
│   └── auth.py              # Authentication utilities
├── supabase/
│   └── schema.sql           # Database schema and RLS policies
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Supabase account and project
- pip (Python package manager)

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key
PORT=8000
DEFAULT_USER_ID=demo-user-123
```

**Where to find Supabase credentials:**
- Go to your Supabase project dashboard
- Navigate to Settings → API
- Copy the Project URL → `SUPABASE_URL`
- Copy the `anon` public key → `SUPABASE_KEY`
- Copy the `service_role` secret key → `SUPABASE_SERVICE_KEY`

### 4. Set Up Supabase Database

1. Open your Supabase project SQL Editor
2. Copy and execute the contents of `supabase/schema.sql`
3. This will create:
   - `profiles` table
   - `queries` table
   - `resources` table
   - Row Level Security (RLS) policies

### 5. Set Up Supabase Storage

1. Go to Storage in your Supabase dashboard
2. Create a bucket named `resources`
3. Make it public (or configure proper access policies)
4. Upload sample files:
   - At least 1 PPT file (e.g., `intro-to-rag.pptx`)
   - At least 1 video file (e.g., `rag-tutorial.mp4`)
5. Update the sample data URLs in `supabase/schema.sql` with your actual Storage URLs:
   ```
   https://<project-ref>.supabase.co/storage/v1/object/public/resources/<filename>
   ```

### 6. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# Or use Python directly
python -m app.main
```

The API will be available at `http://localhost:8000`

### 7. Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# API documentation
# Visit http://localhost:8000/docs in your browser
```

## API Endpoints

### POST /ask-jiji

Main endpoint for submitting learning queries.

**Request:**
```json
{
  "query": "Explain RAG"
}
```

**Headers (Optional):**
```
Authorization: Bearer <user_id>
```

**Response:**
```json
{
  "answer": "RAG (Retrieval-Augmented Generation) is a technique...",
  "resources": [
    {
      "id": 1,
      "title": "Introduction to RAG",
      "type": "ppt",
      "url": "https://...supabase.co/storage/v1/object/public/resources/intro-to-rag.pptx"
    },
    {
      "id": 2,
      "title": "RAG Explained - Video Tutorial",
      "type": "video",
      "url": "https://...supabase.co/storage/v1/object/public/resources/rag-tutorial.mp4"
    }
  ]
}
```

**Example using curl:**
```bash
curl -X POST http://localhost:8000/ask-jiji \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer demo-user-123" \
  -d '{"query": "Explain RAG"}'
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

### GET /docs

Interactive API documentation (Swagger UI) - available at `http://localhost:8000/docs`

## Authentication & RLS

### Current Implementation

Authentication is simplified:

1. **Request Authentication**: 
   - Accepts optional `Authorization: Bearer <user_id>` header
   - If not provided, uses default demo user ID
   - In production, this would validate JWT tokens from Supabase Auth

2. **Row Level Security (RLS)**:
   - **Profiles**: Users can only read/update their own profile
   - **Queries**: Users can only insert and read their own queries
   - **Resources**: All authenticated users can read learning resources (public learning content)

3. **RLS Policies**:
   - Policies are defined in `supabase/schema.sql`
   - Uses Supabase's `auth.uid()` function to identify users
   - Service role key bypasses RLS (used for admin operations)

### How RLS Works

1. When a user makes a request, Supabase checks the RLS policies
2. Policies use `auth.uid()` to identify the authenticated user
3. Only rows matching the policy conditions are returned/modified
4. This ensures users cannot access other users' data

### Production Considerations

In production, you would:
- Use proper JWT token validation from Supabase Auth
- Implement token refresh mechanisms
- Use anon key for user operations (respects RLS)
- Use service key only for admin/system operations

## Database Schema

### Tables

1. **profiles**
   - Stores user profile information
   - Links to Supabase Auth user IDs

2. **queries**
   - Stores user queries for analytics
   - Foreign key to profiles

3. **resources**
   - Stores learning resources (PPT, Video, etc.)
   - Contains URLs to Supabase Storage

See `supabase/schema.sql` for complete schema definition.

## Error Handling

The API returns appropriate HTTP status codes:

- `200`: Success
- `400`: Bad request (validation errors)
- `500`: Internal server error

Error response format:
```json
{
  "error": "Error message",
  "detail": "Additional details"
}
```

## Testing

### Manual Testing

1. Start the server: `uvicorn app.main:app --reload`
2. Visit `http://localhost:8000/docs` for interactive API docs
3. Test the `/ask-jiji` endpoint with different queries

### Example Test Cases

```bash
# Test with RAG query
curl -X POST http://localhost:8000/ask-jiji \
  -H "Content-Type: application/json" \
  -d '{"query": "What is RAG?"}'

# Test with LLM query
curl -X POST http://localhost:8000/ask-jiji \
  -H "Content-Type: application/json" \
  -d '{"query": "Explain large language models"}'

# Test with empty query (should fail)
curl -X POST http://localhost:8000/ask-jiji \
  -H "Content-Type: application/json" \
  -d '{"query": ""}'
```

## Security Considerations

1. **Environment Variables**: Never commit `.env` file to version control
2. **RLS Policies**: All tables have RLS enabled to prevent unauthorized access
3. **Input Validation**: Query text is validated (length limits, non-empty)
4. **Service Key**: Service key bypasses RLS - use only for admin operations
5. **CORS**: Currently allows all origins - restrict in production

## One Improvement with More Time

**Vector Search Integration**: Currently, the resource search returns all resources. With more time, I would implement:

1. **Embedding Generation**: Convert queries and resource descriptions to embeddings using a model like `text-embedding-ada-002`
2. **Vector Storage**: Store embeddings in Supabase using the `pgvector` extension
3. **Similarity Search**: Use cosine similarity to find the most relevant resources for each query
4. **Ranking**: Return resources sorted by relevance score

This would significantly improve the quality of resource recommendations and make the search more intelligent, moving from a simple keyword match to semantic understanding.

**Additional improvements**:
- Implement proper JWT token validation with Supabase Auth
- Add rate limiting to prevent abuse
- Implement caching for frequently asked queries
- Add logging and monitoring
- Write comprehensive unit and integration tests

## Implementation Notes

- **Mocked AI Responses**: Answers are generated using simple keyword matching. No real AI integration.
- **Simplified Auth**: Uses user IDs directly instead of JWT validation for simplicity.
- **Minimal Implementation**: Focuses on core requirements without over-engineering.

## License

This is a submission for VeidaLabs.

## Contact

For questions about this implementation, please refer to the code comments or reach out through the submission process.

