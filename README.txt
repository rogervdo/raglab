RAG Lab — Notas de mi flujo (Atomic Habits / PDF → PostgreSQL + pgvector)
=========================================================================

Yo armé este repo para experimentar con RAG sobre un libro en PDF. Abajo dejo
cómo lo hice yo, en orden, para que el día de mañana me acuerde o para
compartirlo con alguien del equipo.


1. Archivos que necesité para CREAR los chunks
----------------------------------------------

  a) Entrada (de dónde sale todo)
     - Mi PDF original (en mi caso Atomic.pdf / Atomic Habits). Ese archivo es lo
       que yo considero la base si algo no cuadra con el texto extraído.

     - La carpeta de páginas en texto la generé yo con el exportador del proyecto:
       data/<nombre_carpeta>/1.txt, 2.txt, … N.txt
       Comando que uso:
         .venv/bin/python -m raglab.pdf_pages /ruta/a/mi/archivo.pdf data/<nombre_carpeta>
       Para Atomic dejé la salida en data/atomic.

     - En PostgreSQL creé un renglón en documents y guardé el UUID que me devolvió
       el INSERT. Ese valor lo puse como DOCUMENT_ID en el notebook: todos los
       chunks de esa corrida quedan ligados a ese documento.

  b) Notebook notebooks/rag_ingest_v2.ipynb
     - Yo ejecuto ahí el flujo: lee mis .txt por página, intenta agrupar por
       “estructura” (capítulos, etc.), parte el texto en chunks con solape,
       calcula embeddings solo para texto y al final me genera un .sql enorme de
       INSERT.

  c) Archivos intermedios que me fueron apareciendo (nombres por defecto del notebook)
     - book_structure2.json   → cómo el código vio la estructura del libro.
     - chunks2.json           → lista de chunks antes de embeddar.
     - chunks_embedded2.json → mismos chunks con el vector de 768 números por renglón.

  d) Base de datos
     - sql/schema.sql fue lo primero que apliqué (extensión vector + tablas).
     - chunks_insert2.sql (o el nombre que puse en generate_insert_sql) lo cargué
       con psql contra mi base rag_t.

  e) Modelo de embeddings
     - Uso SentenceTransformer "BAAI/bge-base-en-v1.5": me da vectores de 768
       dimensiones, que es lo que definí en la columna embedding de PostgreSQL.


2. Mi “source of truth”
---------------------

  Para mí la fuente de verdad sigue siendo el PDF que tengo en disco: es el texto
  del libro tal como viene en ese archivo. Lo demás son derivados: yo pasé el PDF
  a un .txt por página para poder alimentar el notebook sin pelearme con el PDF
  adentro de pandas o del chunker.

  Si un PDF fuera solo escaneo (sin texto seleccionable), mi exportador me podría
  dejar páginas casi vacías; ahí el PDF “sigue siendo la verdad” visualmente, pero
  yo tendría que meter OCR u otro paso antes de confiar en el RAG.

  Los embeddings y los chunks no reemplazan al PDF para mí: son una capa para
  buscar por similitud y armar contexto para Ollama o para revisar resultados a
  mano.


3. Cómo se ve guardado el formato (ejemplo mío)
-----------------------------------------------

  En mi máquina, una página quedó así (ruta real de mi export, extracto del texto):

    Ruta:  data/atomic/20.txt

    repeat.
    If you want to predict where you’ll end up in life, all you have to do is follow
    the curve of tiny gains or tiny losses...

  Yo sigo la convención de renombrar solo por número de página más .txt; el código
  ignora nombres que no sean puramente numéricos. Si en otro libro tuviera PNG por
  página, también entrarían en el mismo esquema (1.png, etc.); con mi pdf_pages
  solo me generó .txt.

  En PostgreSQL cada chunk es una fila: yo le pongo mi document_id, el tipo de
  sección que detectó el script, índices de chunk y página, el trozo en content y
  el vector embedding.


4. La pregunta que hago, el embedding y la consulta
---------------------------------------------------

  Yo uso esto para ver si lo que recupera la base sirve para contestar.

  - Escribo una pregunta en lenguaje natural, por ejemplo:
      "¿Cómo se acumulan las pequeñas mejoras a lo largo de muchos años?"

  - Esa misma frase la paso por el mismo modelo bge-base-en-v1.5 (en el notebook
    la función embed_query me arma el vector de 768 valores).

  - Con ese vector armo en SQL una búsqueda por cercanía coseno. El notebook me
    genera algo equivalente a:

    SELECT
        content,
        section_title,
        section_type
    FROM chunks
    ORDER BY embedding <=> '[v0, v1, v2, ... v767]'::vector
    LIMIT 5;

    Los números entre corchetes son literalmente los floats del embedding de MI
    pregunta (en la práctica es un chorro largo). El operador <=> en pgvector es
    distancia coseno: mientras más bajo el valor, más parecido al embedding de lo
    que pregunté.

  - Yo interpreto la “respuesta” en dos niveles:
    (1) Lo primero que miro son esas filas: cinco trozos de content ordenados por
        qué tan cerca quedaron del embedding de mi pregunta. Si hablan del tema,
        el índice vectorial me está sirviendo.
    (2) Si quiero una respuesta redactada, corro las celdas que llaman a Ollama;
        en mi .env definí OLLAMA_MODEL con el modelo que sí tengo bajado localmente.

  Si la pregunta es sobre hábitos y los chunks me devuelven páginas sobre
  identidad o hábitos compuestos, doy por buena la corrida; si me salen pedazos
  fuera de lugar, yo revisaría ingestión, tamaño de chunk o reformularía la
  pregunta.
