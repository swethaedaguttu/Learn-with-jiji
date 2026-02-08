-- Learn with Jiji - Supabase Database Schema
-- This file contains all table definitions and Row Level Security (RLS) policies

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- TABLES
-- ============================================================================

-- Profiles table: Store user profile information
CREATE TABLE IF NOT EXISTS profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT UNIQUE NOT NULL, -- Maps to Supabase Auth user ID
    email TEXT,
    full_name TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Queries table: Store user queries for analytics
CREATE TABLE IF NOT EXISTS queries (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL, -- Maps to Supabase Auth user ID
    query_text TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    -- Note: Foreign key removed for flexibility
    -- In production, add: CONSTRAINT queries_user_id_fkey FOREIGN KEY (user_id) REFERENCES profiles(user_id) ON DELETE CASCADE
);

-- Resources table: Store learning resources (PPT, Video, etc.)
CREATE TABLE IF NOT EXISTS resources (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('ppt', 'video', 'image', 'text')),
    url TEXT NOT NULL, -- Supabase Storage URL or external URL
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- INDEXES
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_queries_user_id ON queries(user_id);
CREATE INDEX IF NOT EXISTS idx_queries_created_at ON queries(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_resources_type ON resources(type);

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================================

-- Enable RLS on all tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE queries ENABLE ROW LEVEL SECURITY;
ALTER TABLE resources ENABLE ROW LEVEL SECURITY;

-- ============================================================================
-- PROFILES POLICIES
-- ============================================================================

-- Users can read their own profile
CREATE POLICY "Users can read own profile"
    ON profiles FOR SELECT
    USING (auth.uid()::text = user_id);

-- Users can insert their own profile
CREATE POLICY "Users can insert own profile"
    ON profiles FOR INSERT
    WITH CHECK (auth.uid()::text = user_id);

-- Users can update their own profile
CREATE POLICY "Users can update own profile"
    ON profiles FOR UPDATE
    USING (auth.uid()::text = user_id);

-- ============================================================================
-- QUERIES POLICIES
-- ============================================================================

-- Users can insert their own queries
CREATE POLICY "Users can insert own queries"
    ON queries FOR INSERT
    WITH CHECK (auth.uid()::text = user_id);

-- Users can read their own queries
CREATE POLICY "Users can read own queries"
    ON queries FOR SELECT
    USING (auth.uid()::text = user_id);

-- ============================================================================
-- RESOURCES POLICIES
-- ============================================================================

-- All authenticated users can read learning resources
CREATE POLICY "Authenticated users can read resources"
    ON resources FOR SELECT
    USING (auth.role() = 'authenticated');

-- Service role can manage all resources (for admin operations)
CREATE POLICY "Service role can manage resources"
    ON resources FOR ALL
    USING (auth.role() = 'service_role');

-- ============================================================================
-- SAMPLE DATA (Optional - for testing)
-- ============================================================================

-- Create a demo profile for testing (optional)
INSERT INTO profiles (user_id, email, full_name) VALUES
    ('demo-user-123', 'demo@example.com', 'Demo User')
ON CONFLICT (user_id) DO NOTHING;

-- Insert sample resources
-- Note: Replace URLs with actual Supabase Storage URLs after uploading files
INSERT INTO resources (title, type, url, description) VALUES
    ('Introduction to RAG', 'ppt', 'https://your-project.supabase.co/storage/v1/object/public/resources/intro-to-rag.pptx', 'Presentation explaining Retrieval-Augmented Generation'),
    ('RAG Explained - Video Tutorial', 'video', 'https://your-project.supabase.co/storage/v1/object/public/resources/rag-tutorial.mp4', 'Video tutorial on RAG concepts'),
    ('Understanding LLMs', 'ppt', 'https://your-project.supabase.co/storage/v1/object/public/resources/understanding-llms.pptx', 'Comprehensive guide to Large Language Models'),
    ('AI Fundamentals - Video Series', 'video', 'https://your-project.supabase.co/storage/v1/object/public/resources/ai-fundamentals.mp4', 'Video series covering AI basics')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- NOTES FOR SETUP
-- ============================================================================

-- 1. After running this schema:
--    - Upload sample PPT and video files to Supabase Storage bucket named 'resources'
--    - Update the URLs in the sample data above with actual Storage URLs
--    - Format: https://<project-ref>.supabase.co/storage/v1/object/public/resources/<filename>

-- 2. Storage Bucket Setup:
--    - Create a bucket named 'resources' in Supabase Storage
--    - Set bucket to public (or configure proper policies)
--    - Upload your sample files

-- 3. Authentication:
--    - Ensure Supabase Auth is enabled
--    - For testing, you can use the service role key (bypasses RLS)
--    - For production, use proper JWT tokens from Supabase Auth

