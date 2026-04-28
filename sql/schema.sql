-- Requires PostgreSQL with https://github.com/pgvector/pgvector
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents (id),

    section_type TEXT NOT NULL, -- chapter | side_story | short_story | bonus_short_story | epilogue | afterword

    chapter_number INT,
    content_type TEXT NOT NULL, -- 'text' | 'image'

    chunk_index INT NOT NULL,
    page_num INT NOT NULL,

    section_title TEXT,

    content TEXT,        -- only for text
    image_path TEXT,     -- only for images

    embedding VECTOR(768)
);
