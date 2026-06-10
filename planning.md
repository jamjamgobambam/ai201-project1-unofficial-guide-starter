# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

UNC Chapel Hill campus dining and food survival guide — where to eat on campus (Lenoir, Chase, BOLO), how meal plans and PLUS Swipes work, what students actually think about each dining hall, Franklin Street options, late-night food, and navigating dietary restrictions.

This knowledge is valuable because official Carolina Dining Services websites list hours and menus but don't tell you that BOLO vendors close at 3 PM (leaving only Chick-fil-A and ice cream for evening PLUS Swipes), that Chase has better food but requires a trek from North Campus, or that Cosmic Cantina is the real late-night lifeline. The honest student knowledge lives in Daily Tar Heel articles, Reddit, and word-of-mouth — scattered and impossible to search.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | ENGL 105 research + Daily Tar Heel | Lenoir vs Chase comparison | documents/01_lenoir_chase_comparison.txt |
| 2 | Daily Tar Heel + dining.unc.edu | Bottom of Lenoir (BOLO) food court | documents/02_bolo_bottom_of_lenoir.txt |
| 3 | dining.unc.edu + eatunc.com | Chase Dining Hall guide | documents/03_chase_dining_hall_guide.txt |
| 4 | dining.unc.edu Meal Plan 101 | UNC meal plans explained | documents/04_meal_plans_explained.txt |
| 5 | dining.unc.edu + Daily Tar Heel | PLUS Swipes and Flex guide | documents/05_plus_swipes_and_flex.txt |
| 6 | Daily Tar Heel rankings | Mediterranean Deli student favorite | documents/06_med_deli_student_favorite.txt |
| 7 | Daily Tar Heel reviews | Franklin Street restaurant guide | documents/07_franklin_street_food_guide.txt |
| 8 | Daily Tar Heel late-night guide | Late-night eating options | documents/08_late_night_eating_guide.txt |
| 9 | Daily Tar Heel opinion column | PLUS Swipe evening limitations | documents/09_plus_swipe_evening_problem.txt |
| 10 | Daily Tar Heel reviews | Cosmic Cantina reviews | documents/10_cosmic_cantina_reviews.txt |
| 11 | Student forums + vendor info | Vegan/dietary restriction tips | documents/11_vegan_dietary_tips.txt |
| 12 | Daily Tar Heel (2026) | Dining hours gaps and complaints | documents/12_dining_hours_limitations.txt |

---

## Chunking Strategy

**Chunk size:** 400 characters

**Overlap:** 80 characters

**Reasoning:** My documents mix short student quotes (1–3 sentences) with longer guide sections (meal plan breakdowns, restaurant comparisons). At 400 characters, individual review paragraphs and BOLO vendor descriptions fit in single chunks, while longer sections split at paragraph boundaries first, then sentence boundaries. 80-character overlap (~20%) prevents losing context when a key fact spans a boundary — like "PLUS Swipes after 3 PM are limited to Chick-fil-A, Alpaca, and The Scoop ice cream only." Smaller chunks would fragment review sentences; larger chunks would merge unrelated Franklin Street restaurants and dilute retrieval.

---

## Retrieval Approach

**Embedding model:** all-MiniLM-L6-v2 via sentence-transformers (local, no API key)

**Top-k:** 5

**Production tradeoff reflection:** For production I'd weigh: (1) accuracy on informal student slang — "BOLO," "Med Deli," "LDOC" abbreviations; (2) multilingual support for international students; (3) latency — MiniLM runs locally in ~20ms vs. API models; (4) cost at scale — local is free but needs GPU for batch ingestion; (5) domain-specific fine-tuning for restaurant review text vs. general-purpose embeddings.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | Which dining hall has better food, Lenoir or Chase? | Chase — students consistently say better options and quality (pasta bar). Lenoir wins on North Campus location. |
| 2 | How many PLUS Swipes do you get on the All Access meal plan? | 35 PLUS Swipes. |
| 3 | What's the best vegan food option on campus? | Med Deli spicy falafel at BOLO (before 3 PM), Cosmic Cantina vegan platter on Franklin Street for late night, or CholaNad curries. |
| 4 | What PLUS Swipe options are available after 3 PM? | Only Chick-fil-A (until 8 PM), Alpaca (until 8 PM), and The Scoop ice cream (until 5 PM). No vegan PLUS Swipe combos. |
| 5 | What are the wait times at the Chase grill during lunch? | Documents mention BOLO lunch rush (12–1 PM) but do NOT contain specific Chase grill wait times — system should refuse or say insufficient info. |

---

## Anticipated Challenges

1. **BOLO vendor confusion:** Students call it "BOLO," "Bottom of Lenoir," and "Lenoir food court" interchangeably. Queries using one term may not match chunks using another. Mitigation: documents use all terms.

2. **PLUS Swipe vs meal swipe vs Flex:** Three different payment systems that students conflate. A query about "meal swipes at Med Deli" is wrong (Med Deli uses PLUS Swipes). Risk of retrieval returning the wrong payment-type chunk.

3. **Near-duplicate late-night info:** Late-night options appear in documents 08, 09, and 12. May waste top-k slots with redundant chunks.

4. **Question 5 is a deliberate failure case:** No document contains specific Chase grill wait times — tests whether the system refuses vs. hallucinates.

---

## Architecture

```mermaid
flowchart LR
    A["documents/*.txt"] --> B["ingest.py\nload + clean"]
    B --> C["ingest.py\nchunk_text()\n400 chars, 80 overlap"]
    C --> D["retriever.py\nembed_and_store()\nall-MiniLM-L6-v2"]
    D --> E["ChromaDB\nchroma_db/"]
    E --> F["retriever.py\nretrieve() / retrieve_hybrid()\ntop-k=5"]
    G["User Query"] --> F
    F --> H["generator.py\ngenerate_response()\nGroq llama-3.3-70b"]
    H --> I["app.py\nGradio UI"]
```

**Pipeline stages:**
1. **Document Ingestion** — `ingest.py` loads `.txt` files, strips HTML entities, normalizes whitespace
2. **Chunking** — `chunk_text()` with paragraph-aware 400-char windows, 80-char overlap
3. **Embedding + Vector Store** — `sentence-transformers` (all-MiniLM-L6-v2) → ChromaDB persistent store
4. **Retrieval** — semantic search via ChromaDB; optional hybrid with BM25 (`rank-bm25`)
5. **Generation** — Groq `llama-3.3-70b-versatile` with strict grounding system prompt

---

## AI Tool Plan

**Milestone 3 — Ingestion and chunking:**
- Tool: Cursor AI (Claude)
- Input: Documents section, Chunking Strategy section (400 chars, 80 overlap, paragraph-aware), architecture diagram
- Expected output: `ingest.py` with `load_documents()`, `clean_text()`, `chunk_text()`, `ingest_all()`
- Verification: Run `python ingest.py`, inspect 5 sample chunks, confirm chunk count 50–2000

**Milestone 4 — Embedding and retrieval:**
- Tool: Cursor AI
- Input: Retrieval Approach section, architecture diagram, ChromaDB + sentence-transformers requirements
- Expected output: `retriever.py` with `embed_and_store()` and `retrieve()`; optional `retrieve_hybrid()` for stretch
- Verification: Run retrieval test queries, check distance scores < 0.5 for on-topic results

**Milestone 5 — Generation and interface:**
- Tool: Cursor AI
- Input: Grounding requirements (answer only from context, cite sources, refuse if unknown), Gradio UI spec
- Expected output: `generator.py`, `query.py`, `app.py`
- Verification: Test grounded answer with citation, test out-of-scope question for refusal
