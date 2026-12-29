CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS sections;

CREATE TABLE sections (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guide text NOT NULL,
    path text NOT NULL,
    link text NOT NULL,
    body text NOT NULL,
    embedding vector(384) NOT NULL
);
