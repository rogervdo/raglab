-- Optional: create a document row; use the returned id as DOCUMENT_ID in the ingest notebook.
INSERT INTO documents (title)
VALUES ('Tearmoon Empire Vol 1')
RETURNING id;
