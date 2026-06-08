# Planning — UTA Unofficial Guide (RAG System)

---

## Domain

**University of Texas at Arlington — Professor & Course Reviews**

UTA has ~40,000 students but its online student knowledge is scattered: Rate My Professors entries are buried behind a search UI, Reddit threads on r/utarlington are ephemeral and unsearchable, and department-level course advice lives in Discord servers that new students never find. The official catalog tells you what a course _covers_; it tells you nothing about whether the professor curves, how hard the exams are, or whether you can pass without the textbook.

This system makes that informal knowledge — professor teaching style, exam difficulty, workload, grading fairness — searchable via plain-language questions.

---

## Documents

10 source documents covering UTA CS, Engineering, and General Education departments:

| #   | File                         | Source Type               | Dept    |
| --- | ---------------------------- | ------------------------- | ------- |
| 1   | `rmp_kosta_cs3354.txt`       | Rate My Professors export | CS      |
| 2   | `rmp_huang_cs4308.txt`       | Rate My Professors export | CS      |
| 3   | `rmp_tariq_math2425.txt`     | Rate My Professors export | MATH    |
| 4   | `reddit_uta_cs_thread1.txt`  | r/utarlington thread      | CS      |
| 5   | `reddit_uta_cs_thread2.txt`  | r/utarlington thread      | CS      |
| 6   | `rmp_chen_cse4309.txt`       | Rate My Professors export | CSE     |
| 7   | `rmp_patel_engr1250.txt`     | Rate My Professors export | ENGR    |
| 8   | `reddit_uta_engr_thread.txt` | r/utarlington thread      | ENGR    |
| 9   | `rmp_morrison_engl1301.txt`  | Rate My Professors export | ENGL    |
| 10  | `uta_survival_guide.txt`     | Student-written wiki      | General |

All files are plain `.txt` exports. HTML artifacts, nav text, and cookie banners are stripped at ingestion.

---

## Chunking Strategy

**Chunk size:** 400 characters | **Overlap:** 80 characters | **Method:** Sentence-aware sliding window

**Why these numbers:**

Rate My Professors reviews and Reddit posts are short, opinion-dense units. A single review averages 150–300 characters — so 400-character chunks capture roughly 1–2 complete reviews without merging unrelated opinions. Larger chunks (800+) would blend different professors' data into one embedding, destroying semantic precision. Smaller chunks (100–150) would fragment mid-sentence, losing the context needed to judge sentiment.

**Overlap rationale:** 80-character overlap ensures that a sentence straddling a chunk boundary (e.g., "His exams are [chunk boundary] curved generously") appears in at least one complete chunk. Without overlap, boundary sentences become unretrieval orphans.

**Sentence-aware splitting:** We split on sentence boundaries first, then group into ~400-char windows. This prevents chunks ending mid-thought like "Professor Smith's exams are heav—". The `nltk.sent_tokenize` function handles this.

**Validation target:** 50–500 total chunks across 10 documents (given avg doc ~1,500 chars → ~4 chunks/doc → ~40 chunks baseline, with longer Reddit threads pushing higher).

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers`

- Runs locally, no API key, no rate limits
- 384-dimension vectors, fast inference (~1,000 docs/sec on CPU)
- Trained on paraphrase data — strong at semantic similarity for short opinion text

**Top-k:** 5 chunks per query

**Why k=5:** Each chunk is ~400 chars. Five chunks = ~2,000 chars of context — well within llama-3.3-70b's context window and enough to triangulate across multiple reviews without diluting signal with tangential content. k=3 risks missing the one chunk that has the specific fact; k=8 risks pulling in weakly-related material that confuses grounding.

**Production tradeoffs (if cost were no constraint):**

- **`text-embedding-3-large` (OpenAI):** Higher accuracy on domain-specific text, 3,072 dims, but $0.13/1M tokens and API latency
- **`multilingual-e5-large`:** Better for multilingual UTA student population (Spanish/Hindi/Arabic speakers), but 2x inference time
- **`bge-large-en-v1.5`:** SOTA on MTEB benchmarks for English retrieval, free/local, outperforms MiniLM on longer documents
- **Context length:** MiniLM caps at 256 tokens (~1,800 chars) — fine for our 400-char chunks, but would fail on whole-document embedding strategies

**Vector store:** ChromaDB (local persistent store, no server required)

---

## Evaluation Plan

5 specific test questions with verifiable expected answers:

| #   | Question                                               | Expected Answer                                                                                                  |
| --- | ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| 1   | "Does Professor Kosta curve grades in CS 3354?"        | Yes — multiple reviews mention a curve on exams; midterm curves noted specifically                               |
| 2   | "Is the textbook required for CS 4308 with Huang?"     | No — reviewers consistently say lectures are self-contained; textbook rarely opened                              |
| 3   | "How hard are the exams in Math 2425 with Tariq?"      | Difficult but fair — heavy on derivatives/integrals, partial credit given, recommend doing all practice problems |
| 4   | "What do students say about Chen's CSE 4309 workload?" | High workload — 3–4 programming assignments per semester, projects take 10–15 hours each                         |
| 5   | "Is ENGR 1250 a good first engineering course at UTA?" | Generally yes — Patel is organized and approachable, good intro but attendance is tracked                        |

---

## Anticipated Challenges

1. **Chunk boundary splitting reviews:** A review that says "Great professor. [boundary] Exams are hard though" may be split such that sentiment and qualifier land in different chunks. The overlap strategy mitigates this but won't eliminate it entirely.

2. **Synonym / nickname mismatches:** Students may refer to "Dr. Kosta" as "Kosta", "Prof K", or just the course number "3354". Semantic embeddings handle _some_ of this, but a query for "3354 professor" may not retrieve a chunk that only says "Kosta" without the course number.

3. **LLM grounding drift:** llama-3.3-70b has strong priors about CS courses generally. Without a tightly constrained system prompt, it may supplement retrieved context with training knowledge — producing confident answers not traceable to documents.

4. **Small corpus retrieval collisions:** With only 10 documents, a query about one professor may pull the top-5 most semantically similar chunks — which could include adjacent-topic chunks from other professors. Precision will degrade on edge queries.

---

## AI Tool Plan

| Pipeline Component         | What I'll give the AI                                               | What I expect it to produce                                                                  |
| -------------------------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `ingest.py` + `chunk.py`   | This planning.md (Documents + Chunking sections) + pipeline diagram | `load_documents()` and `chunk_text()` functions matching 400-char/80-overlap spec            |
| `embed.py` + `retrieve.py` | Retrieval Approach section + ChromaDB docs pattern                  | `embed_and_store()` with source metadata, `retrieve()` returning top-k chunks + distances    |
| `generate.py`              | Grounding requirement (context-only), Groq API pattern              | System prompt enforcing grounding + `generate_answer()` with programmatic source attribution |
| `app.py`                   | Gradio Blocks skeleton, input/output field spec                     | Runnable `app.py` with query box, answer panel, sources panel                                |
| `evaluate.py`              | 5 test questions + expected answers table                           | Script that runs all 5, records retrieved chunks, prints structured eval report              |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    UTA UNOFFICIAL GUIDE — PIPELINE               │
└─────────────────────────────────────────────────────────────────┘

  ┌──────────────────┐     ┌──────────────────┐     ┌────────────────────┐
  │  1. INGESTION    │────▶│  2. CHUNKING     │────▶│  3. EMBEDDING      │
  │                  │     │                  │     │  + VECTOR STORE    │
  │  src/ingest.py   │     │  src/chunk.py    │     │  src/embed.py      │
  │                  │     │                  │     │                    │
  │  · Load .txt/    │     │  · 400-char      │     │  · all-MiniLM-L6   │
  │    .pdf files    │     │    windows       │     │    -v2 (local)     │
  │  · Strip HTML,   │     │  · 80-char       │     │  · ChromaDB        │
  │    nav, ads      │     │    overlap       │     │    (persistent)    │
  │  · Attach source │     │  · Sentence-     │     │  · Source metadata │
  │    metadata      │     │    aware split   │     │    per chunk       │
  └──────────────────┘     └──────────────────┘     └────────────────────┘
                                                              │
                                                              ▼
  ┌──────────────────┐     ┌──────────────────┐     ┌────────────────────┐
  │  USER QUERY      │────▶│  4. RETRIEVAL    │────▶│  5. GENERATION     │
  │                  │     │                  │     │                    │
  │  app.py          │     │  src/retrieve.py │     │  src/generate.py   │
  │  (Gradio UI)     │     │                  │     │                    │
  │                  │     │  · Embed query   │     │  · Groq            │
  │  · Text input    │     │  · Cosine sim    │     │    llama-3.3-70b   │
  │  · Answer panel  │     │  · Top-5 chunks  │     │  · Context-only    │
  │  · Sources panel │     │  · Return source │     │    system prompt   │
  │                  │     │    metadata      │     │  · Programmatic    │
  └──────────────────┘     └──────────────────┘     │    source cite     │
                                                     └────────────────────┘
```

---

## Stretch Features Considered

- [ ] **Hybrid Search (BM25 + semantic):** Would improve recall on exact professor name queries — a known weakness of pure semantic search on short proper nouns. Will implement if core system is solid.
- [ ] **Metadata filtering:** Filter by department or source type — useful UX improvement for "only show CS reviews."
- [ ] **Conversational memory:** Multi-turn follow-ups ("what about their exams?" after asking about a professor). Lower priority for v1.
