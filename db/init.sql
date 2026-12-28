-- 1. Table principale (les mots anglais)
CREATE TABLE IF NOT EXISTS vocabulary (
    id SERIAL PRIMARY KEY,
    lang_1_word VARCHAR(255) NOT NULL,
    level INT NOT NULL DEFAULT 1 CHECK (level BETWEEN 1 AND 6),
    tag VARCHAR(100) NOT NULL,
    detail VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_reviewed TIMESTAMP NULL
);

-- Index unique insensible à la casse (empêche "Apple" et "apple")
CREATE UNIQUE INDEX IF NOT EXISTS ix_vocabulary_lang_1_word 
CREATE INDEX ix_vocabulary_lang_1_word ON vocabulary (lang_1_word);

-- 2. Table des traductions françaises
CREATE TABLE IF NOT EXISTS translations (
    id SERIAL PRIMARY KEY,
    vocabulary_id INT NOT NULL REFERENCES vocabulary(id) ON DELETE CASCADE,
    lang_2_word VARCHAR(255) NOT NULL
);

-- 3. Quelques données de test pour commencer
WITH inserted_words AS (
    INSERT INTO vocabulary (lang_1_word, level, tag) VALUES
        ('to run', 1, 'Verbes'),
        ('awkward', 1, 'Adjectifs'),
        ('to achieve', 2, 'Verbes'),
        ('deadline', 3, 'Pro')
    RETURNING id, lang_1_word
)
INSERT INTO translations (vocabulary_id, lang_2_word)
SELECT id, unnest(
    CASE lang_1_word
        WHEN 'to run' THEN ARRAY['courir', 'diriger', 'gérer']
        WHEN 'awkward' THEN ARRAY['gênant', 'maladroit', 'bizarre']
        WHEN 'to achieve' THEN ARRAY['accomplir', 'réaliser', 'atteindre']
        WHEN 'deadline' THEN ARRAY['date limite', 'échéance']
    END
)
FROM inserted_words;