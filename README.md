# What does Peru's personal data protection law say about my case?

*[Español más abajo](#español)*

A retrieval assistant (RAG) over **Law 29733 on Personal Data Protection** and its **2024 Regulation (Supreme Decree 016-2024-JUS)**. It takes a compliance question in business language ("how many hours do we have to report a hack?") and returns the articles that answer it. With an Anthropic API key it also drafts a short answer that may only use, and must cite, those articles.

**Project page:** [ricardodulanto.com/en/projects/data-protection-assistant](https://ricardodulanto.com/en/projects/data-protection-assistant/)

![Ask tab](docs/app-preguntar.png)

## The business question

Business, risk and data teams ask about compliance in their own words, and the law uses others: "delete my data" is *erasure* (*supresión*), "we got hacked" is a *security incident*, "a server in another country" is a *cross-border data flow*. How well can a search tool bridge that vocabulary gap, and how do we know with numbers rather than intuition?

## Result

I wrote 45 compliance questions in business language and labeled the correct article(s) for each by hand. 30 were used to build and tune the system (development) and 15 were held out only to measure it (test).

| System | Hit@1 (test) | Hit@3 (test) | Hit@5 (test) | MRR (test) | MRR (dev) |
|---|---|---|---|---|---|
| 1. BM25, exact words | 0.27 | 0.33 | 0.47 | 0.34 | 0.60 |
| 2. BM25 + Spanish stemming | 0.33 | 0.53 | 0.67 | 0.46 | 0.53 |
| 3. BM25 + stemming + business glossary | 0.47 | 0.60 | 0.73 | 0.56 | 0.75 |
| 4. Embeddings, `multilingual-e5-large` | 0.40 | **0.73** | **0.87** | 0.58 | 0.78 |
| **5. Hybrid (3 + 4, Reciprocal Rank Fusion)** | **0.60** | 0.67 | 0.80 | **0.67** | **0.80** |

**How each metric is defined**

- **Hit@k:** share of questions where at least one hand-labeled correct article appears among the top k results.
- **MRR (mean reciprocal rank):** average of 1 / position of the first correct article within the top 10 (1.0 if always first, 0 if not in the top 10).

**Findings**

- The hybrid system ranks the correct article first for 60% of unseen questions, against 27% for exact-word search. It is the one the app uses.
- The business glossary lifts development results a lot (MRR 0.53 → 0.75) but test results much less (0.46 → 0.56). It was built by looking at development failures, so that gap is exactly the overfitting signal the held-out set is there to catch. A first glossary that included terms from the test questions was discarded so as not to inflate the result.
- Embeddings generalize better than the glossary: they place the correct article in the top 5 for 87% of unseen questions, though less often in first place. Fusing both rankings gets the best of each.
- With 15 test questions, each question is worth about 7 percentage points. Small differences between systems are not conclusive.
- `paraphrase-multilingual-mpnet-base-v2` was also tested and scored below e5-large (test Hit@3 0.53).

![How it was evaluated tab](docs/app-evaluacion.png)

## The data governance angle

- **Business glossary:** [`src/glossary.py`](src/glossary.py) maps business terms to legal terms, like the glossary of a data governance program.
- **Input data quality:** the official gazette prints in two columns, and PDF extraction scrambles paragraphs and mixes in page headers. [`src/ingest.py`](src/ingest.py) assigns each numbered paragraph ("18.1 …") to its article, removes headers and footers, fixes ligatures and **reports** what it could not recover instead of hiding it (article 33 of the Regulation has no recoverable text in the official PDF).
- **Measurement before intuition:** every change is measured with [`src/evaluate.py`](src/evaluate.py) against labeled questions, with a separate test set.
- **Traceability:** every answer shows the full article and its official source on gob.pe; the AI-drafted answer may only use those articles and must cite them.

## How to run it

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

- `data/articulos.jsonl` is included (174 articles). To rebuild it from the official PDFs: `python src/ingest.py` (needs `pdftotext` from poppler).
- The first run downloads `intfloat/multilingual-e5-large` (~2.2 GB) from Hugging Face. Article embeddings are precomputed in `data/embeddings/`. The Docker image used for Hugging Face Spaces already includes the model.
- Optional AI-drafted answer: set the `ANTHROPIC_API_KEY` environment variable (as a Space secret on Hugging Face). The key is never stored in the repository. Without it, the app shows the articles, which are the verifiable source.
- Evaluation: `python src/evaluate.py` · Tests: `pip install -r requirements-dev.txt && pytest`

Code, comments and the app interface are in Spanish, because the law and its users are.

## Limits

- 45 questions written and labeled by one person. A wider set, labeled by a lawyer and by real business users, would give a firmer estimate.
- The evaluation measures retrieval (finding the right article), not the quality of the AI-drafted answer.
- It covers the Law and its Regulation only, not ANPD guidelines or rulings.

## Sources

- Law 29733 — [gob.pe](https://www.gob.pe/institucion/anpd/normas-legales/2018427-29733-2011)
- Regulation, Supreme Decree 016-2024-JUS — [gob.pe](https://www.gob.pe/institucion/anpd/normas-legales/6554453-16-2024-jus)

Stack: Python, rank-bm25, multilingual-e5-large, fastembed, Claude API, Streamlit, Docker, pytest.

**Educational tool. Not legal advice.**

---

## Español

### ¿Qué dice la ley peruana de datos personales sobre mi caso?

Asistente de búsqueda (RAG) sobre la **Ley N.º 29733 de Protección de Datos Personales** y su **Reglamento (DS 016-2024-JUS)**. Recibe una pregunta escrita como la haría un equipo de negocio ("¿en cuántas horas debo avisar si nos hackean?") y devuelve los artículos que la responden. Con una API key de Anthropic, además redacta una respuesta corta que solo puede usar esos artículos y debe citarlos.

**Página del proyecto:** [ricardodulanto.com/proyectos/asistente-ley-datos-personales](https://ricardodulanto.com/proyectos/asistente-ley-datos-personales/)

**La pregunta de negocio.** Las áreas comerciales, de riesgos y de datos preguntan con sus propias palabras, y la norma usa otras: "borrar" es *supresión*, "nos hackearon" es *incidente de seguridad*, "un servidor en otro país" es *flujo transfronterizo*. ¿Qué tan bien puede un buscador cerrar esa brecha, medido con números y no por intuición?

**Resultado.** 45 preguntas de cumplimiento en lenguaje de negocio, con el artículo correcto marcado a mano: 30 para ajustar el sistema (desarrollo) y 15 guardadas solo para medirlo (prueba). El sistema híbrido (BM25 con raíces en español y glosario de negocio, fusionado con embeddings `multilingual-e5-large` mediante Reciprocal Rank Fusion) pone el artículo correcto en primer lugar en el **60%** de las preguntas nuevas, frente al 27% de la búsqueda por palabras exactas (MRR de prueba 0.67 frente a 0.34). La tabla completa está en la sección en inglés.

- **Acierto@k:** proporción de preguntas en que al menos un artículo correcto aparece entre los primeros k resultados.
- **MRR:** promedio de 1 / posición del primer artículo correcto dentro de los 10 primeros.
- El glosario sube mucho el resultado en desarrollo (0.53 → 0.75) y bastante menos en prueba (0.46 → 0.56): esa brecha es la señal de sobreajuste que el conjunto de prueba debe detectar. Un primer glosario con términos de las preguntas de prueba se descartó para no inflar el resultado.
- Con 15 preguntas de prueba, cada una vale ~7 puntos porcentuales. Las diferencias pequeñas no son concluyentes.

**Gobierno de datos.** Glosario de negocio enlazado a términos legales; extracción del PDF a dos columnas del Diario Oficial que reasigna párrafos por número, quita cabeceras y **reporta** lo que no pudo recuperar (el artículo 33 del Reglamento); cada cambio medido contra preguntas etiquetadas; cada respuesta enlazada al artículo completo y a su fuente en gob.pe.

**Cómo ejecutarlo.** `pip install -r requirements.txt && streamlit run app/app.py`. La primera ejecución descarga el modelo e5 (~2.2 GB). La respuesta con IA es opcional y usa la variable de entorno `ANTHROPIC_API_KEY`, que nunca se guarda en el repositorio. Evaluación: `python src/evaluate.py`. Tests: `pytest`.

**Límites.** Las 45 preguntas las escribió y etiquetó una sola persona; la evaluación mide la búsqueda, no la calidad de la respuesta redactada con IA; cubre solo la Ley y su Reglamento, no directivas ni resoluciones de la ANPD.

**Herramienta educativa. No es asesoría legal.**

---

Ricardo Dulanto · [ricardodulanto.com](https://ricardodulanto.com) · [LinkedIn](https://www.linkedin.com/in/rdulanto/) · MIT License
