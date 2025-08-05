-- Enable Row Level Security
ALTER SYSTEM SET max_parallel_workers_per_gather = 4;
ALTER SYSTEM SET max_parallel_workers = 8;

-- Create custom types
CREATE TYPE agent_type AS ENUM (
    'SUN', 'MOON', 'MERCURY', 'VENUS', 'MARS',
    'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE', 'PLUTO'
);

-- Users table (extends auth.users)
CREATE TABLE public.profiles (
    id UUID REFERENCES auth.users ON DELETE CASCADE PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    birth_date TIMESTAMP WITH TIME ZONE,
    birth_place TEXT,
    birth_timezone TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Journal Entries
CREATE TABLE public.journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    content TEXT NOT NULL,
    encrypted_content BYTEA,
    sentiment_score FLOAT,
    emotion_type TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Astrology Charts
CREATE TABLE public.astrology_charts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    sun_sign TEXT,
    moon_sign TEXT,
    rising_sign TEXT,
    planetary_positions JSONB,
    aspects JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Numerology Reports
CREATE TABLE public.numerology_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    life_path_number INTEGER,
    destiny_number INTEGER,
    soul_urge_number INTEGER,
    personality_number INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Agent Interactions
CREATE TABLE public.agent_interactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    agent_type AGENT_TYPE NOT NULL,
    query_text TEXT NOT NULL,
    response_text TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Ancient Wisdom (for RAG system)
CREATE TABLE public.ancient_wisdom (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT,
    tags TEXT[],
    embedding VECTOR(1536), -- For semantic search
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_journal_entries_user_id ON public.journal_entries(user_id);
CREATE INDEX idx_agent_interactions_user_id ON public.agent_interactions(user_id);
CREATE INDEX idx_agent_interactions_created_at ON public.agent_interactions(created_at);
CREATE INDEX idx_ancient_wisdom_embedding ON public.ancient_wisdom USING ivfflat (embedding vector_cosine_ops);

-- Row Level Security (RLS) Policies
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.astrology_charts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.numerology_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.agent_interactions ENABLE ROW LEVEL SECURITY;

-- RLS Policies for profiles
CREATE POLICY "Users can view their own profile"
    ON public.profiles FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can update their own profile"
    ON public.profiles FOR UPDATE
    USING (auth.uid() = id);

-- RLS Policies for journal_entries
CREATE POLICY "Users can view their own journal entries"
    ON public.journal_entries FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own journal entries"
    ON public.journal_entries FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own journal entries"
    ON public.journal_entries FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own journal entries"
    ON public.journal_entries FOR DELETE
    USING (auth.uid() = user_id);

-- RLS Policies for astrology_charts and numerology_reports
CREATE POLICY "Users can view their own charts"
    ON public.astrology_charts FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can update their own charts"
    ON public.astrology_charts FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can view their own reports"
    ON public.numerology_reports FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can update their own reports"
    ON public.numerology_reports FOR UPDATE
    USING (auth.uid() = user_id);

-- RLS Policies for agent_interactions
CREATE POLICY "Users can view their own agent interactions"
    ON public.agent_interactions FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own agent interactions"
    ON public.agent_interactions FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Function to update updated_at timestamps automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create triggers for updated_at
CREATE TRIGGER update_profiles_updated_at
    BEFORE UPDATE ON public.profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_journal_entries_updated_at
    BEFORE UPDATE ON public.journal_entries
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_astrology_charts_updated_at
    BEFORE UPDATE ON public.astrology_charts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_numerology_reports_updated_at
    BEFORE UPDATE ON public.numerology_reports
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ancient_wisdom_updated_at
    BEFORE UPDATE ON public.ancient_wisdom
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Enable vector extension for semantic search
CREATE EXTENSION IF NOT EXISTS vector;

-- Create a function to generate embeddings
CREATE OR REPLACE FUNCTION match_ancient_wisdom(
  query_embedding VECTOR(1536),
  match_threshold FLOAT,
  match_count INT
)
RETURNS TABLE (
  id UUID,
  title TEXT,
  content TEXT,
  source TEXT,
  similarity FLOAT
)
LANGUAGE SQL STABLE
AS $$
  SELECT
    id,
    title,
    content,
    source,
    1 - (ancient_wisdom.embedding <=> query_embedding) AS similarity
  FROM ancient_wisdom
  WHERE 1 - (ancient_wisdom.embedding <=> query_embedding) > match_threshold
  ORDER BY similarity DESC
  LIMIT match_count;
$$;
