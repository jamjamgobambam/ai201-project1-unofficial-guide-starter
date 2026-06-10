# The Unofficial Guide — Project 1

A RAG-powered campus dining assistant for UNC Chapel Hill. Ask plain-language questions about dining halls, meal plans, BOLO, Franklin Street, and late-night food — get grounded, cited answers from student-sourced documents.

---

## Domain

UNC Chapel Hill campus dining and food survival guide — Lenoir, Chase, BOLO (Bottom of Lenoir), meal plans, PLUS Swipes, Franklin Street restaurants, late-night options, and dietary restriction tips.

Official Carolina Dining Services sites list hours and menus, but they don't explain that BOLO vendors close at 3 PM (leaving only Chick-fil-A and ice cream for evening PLUS Swipes), that Chase has better food but is inconvenient from North Campus, or that Cosmic Cantina is the real late-night lifeline. This knowledge lives in Daily Tar Heel articles, student forums, and word-of-mouth — scattered and hard to search. The Unofficial Guide makes it queryable.

---

## Document Sources

| # | Source | Type | URL or file path |
|---|--------|------|-----------------|
| 1 | ENGL 105 student research + Daily Tar Heel | Lenoir vs Chase comparison | `documents/01_lenoir_chase_comparison.txt` |
| 2 | Daily Tar Heel + dining.unc.edu | BOLO food court guide | `documents/02_bolo_bottom_of_lenoir.txt` |
| 3 | dining.unc.edu + eatunc.com | Chase Dining Hall guide | `documents/03_chase_dining_hall_guide.txt` |
| 4 | dining.unc.edu Meal Plan 101 | Meal plans explained | `documents/04_meal_plans_explained.txt` |
| 5 | dining.unc.edu + Daily Tar Heel | PLUS Swipes and Flex | `documents/05_plus_swipes_and_flex.txt` |
| 6 | Daily Tar Heel rankings | Mediterranean Deli guide | `documents/06_med_deli_student_favorite.txt` |
| 7 | Daily Tar Heel reviews | Franklin Street restaurants | `documents/07_franklin_street_food_guide.txt` |
| 8 | Daily Tar Heel late-night guide | Late-night eating | `documents/08_late_night_eating_guide.txt` |
| 9 | Daily Tar Heel opinion column | PLUS Swipe evening problem | `documents/09_plus_swipe_evening_problem.txt` |
| 10 | Daily Tar Heel reviews | Cosmic Cantina reviews | `documents/10_cosmic_cantina_reviews.txt` |
| 11 | Student forums + vendor info | Vegan/dietary tips | `documents/11_vegan_dietary_tips.txt` |
| 12 | Daily Tar Heel (2026) | Dining hours limitations | `documents/12_dining_hours_limitations.txt` |

**Original web sources:** [dining.unc.edu](https://dining.unc.edu), [Daily Tar Heel dining coverage](https://dailytarheel.com), ENGL 105 student research blog, Yelp reviews, student forum compilations.

---

## Chunking Strategy

**Chunk size:** 400 characters

**Overlap:** 80 characters

**Why these choices fit your documents:**

Documents mix short student quotes (1–3 sentences) with longer guide sections (meal plan breakdowns, restaurant lists). At 400 characters, individual review paragraphs and BOLO vendor descriptions usually fit in one chunk. Longer sections split at paragraph boundaries first, then at sentence boundaries within a sliding window. 80-character overlap (~20%) prevents losing context when facts span boundaries — e.g., "PLUS Swipes after 3 PM are limited to Chick-fil-A, Alpaca, and The Scoop."

**Preprocessing:** Strip HTML entities (`&amp;`, `&#39;`), remove HTML tags, collapse extra whitespace.

**Final chunk count:** 76 chunks across 12 documents

### Sample Chunks

**Source: `06_med_deli_student_favorite.txt`**
> Must-order items:
> - Spicy Falafel Sandwich — crunchy chickpea patties with tomato, tahini, and green zhug (Israeli salsa). Student consensus: "nothing compares to the flavor explosion."
> - Chicken Shawarma — popular PLUS Swipe combo option

**Source: `01_lenoir_chase_comparison.txt`**
> What students consistently say:
> - Chase has better food options and quality — "the options and quality at Chase are better" was the most common response in student surveys.
> - Lenoir wins on location — it's right in the middle of North Campus, walking distance from most academic buildings and the Pit.

**Source: `09_plus_swipe_evening_problem.txt`**
> The problem: after 3 PM, your PLUS Swipe options collapse to:
> - Chick-fil-A (fried chicken, sandwiches) — until 8 PM
> - Alpaca Peruvian Chicken — until 8 PM
> - The Scoop (ice cream and sorbet ONLY) — until 5 PM

**Source: `04_meal_plans_explained.txt`**
> ALL ACCESS (most popular):
> - UNLIMITED meal swipes at Chase and Top of Lenoir
> - 35 PLUS Swipes for BOLO retail restaurants
> - $100 Flex
> - 10 guest meals per semester

**Source: `10_cosmic_cantina_reviews.txt`**
> Winner of "Best Late Night Food" in Chapel Hill multiple years running.
> - Mini burrito for under $3 — "they're basically handing the burrito to you"
> - Vegan platter under $7 — generous portions, favorite budget meal on Franklin per Daily Tar Heel
> - Open until 4 AM — outlasts every other Franklin Street option except Time-Out (24 hours)

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` via sentence-transformers (runs locally, no API key)

**Production tradeoff reflection:** For a production deployment I'd weigh: (1) accuracy on informal student slang and abbreviations like "BOLO," "Med Deli," and "LDOC" — a larger model like `e5-large-v2` might handle domain jargon better; (2) multilingual support for international students posting in other languages; (3) latency — MiniLM embeds locally in ~20ms with no network hop; (4) cost at scale — local embeddings are free but require GPU for batch ingestion of large corpora; (5) context length — some dining guides have long paragraphs that need models supporting 512+ tokens.

---

## Retrieval Test Results

### Query 1: "Which dining hall has better food, Lenoir or Chase?"

| Rank | Source | Distance | Chunk preview |
|------|--------|----------|---------------|
| 1 | `01_lenoir_chase_comparison.txt` | 0.254 | Lenoir vs Chase Dining Halls — UNC Chapel Hill Student Guide |
| 2 | `01_lenoir_chase_comparison.txt` | 0.340 | Chase has better food options and quality — "the options and quality at Chase are better" |
| 3 | `01_lenoir_chase_comparison.txt` | 0.401 | Lenoir advantages: Central campus location — perfect for lunch between classes |

**Why relevant:** All top results come from the dedicated Lenoir-vs-Chase comparison document. The lowest-distance chunk (0.254) is the document header, and the second chunk (0.340) directly quotes the student consensus that Chase has better food quality.

### Query 2: "What PLUS Swipe options are available after 3 PM?"

| Rank | Source | Distance | Chunk preview |
|------|--------|----------|---------------|
| 1 | `05_plus_swipes_and_flex.txt` | 0.451 | NO vegan or gluten-free PLUS Swipe combo options at evening locations |
| 2 | `09_plus_swipe_evening_problem.txt` | 0.504 | Students who have class until 4–6 PM cannot use PLUS Swipes at preferred restaurants |
| 3 | `09_plus_swipe_evening_problem.txt` | 0.515 | After 3 PM: Chick-fil-A, Alpaca, and The Scoop ice cream only |

**Why relevant:** Retrieved chunks come from both the PLUS Swipes guide and the dedicated evening-problem opinion piece. Together they contain the exact evening vendor list (Chick-fil-A, Alpaca, The Scoop) and the dietary restriction caveat.

### Query 3: "Best vegan food options on campus?"

| Rank | Source | Distance | Chunk preview |
|------|--------|----------|---------------|
| 1 | `11_vegan_dietary_tips.txt` | 0.304 | Use PLUS Swipes at Med Deli or CholaNad for lunch — don't wait until dinner |
| 2 | `11_vegan_dietary_tips.txt` | 0.393 | After 3 PM, NO vegan PLUS Swipe combos exist anywhere on campus |
| 3 | `10_cosmic_cantina_reviews.txt` | 0.408 | Best for late-night hunger — cheap vegan meals on Franklin Street |

**Why relevant:** The top result is from the vegan tips document with actionable BOLO advice. The third result correctly pulls in Cosmic Cantina for late-night vegan options, giving the generator both on-campus and Franklin Street context.

---

## Grounded Generation

**System prompt grounding instruction:**

```
You are The Unofficial Guide, a UNC Chapel Hill campus dining assistant.

Answer the student's question using ONLY the information in the provided document excerpts below.

Rules:
- Do NOT use any knowledge from your training data about UNC Chapel Hill, Chapel Hill, or dining in general.
- If the provided excerpts do not contain enough information to answer, say: "I don't have enough information in my sources to answer that question."
- Do NOT guess, speculate, or fill in gaps.
- Cite the source document filename for every claim you make, using the format [Source: filename.txt].
- If multiple sources support your answer, cite each one.
- Keep answers concise and practical — write like a helpful upperclassman, not a brochure.
```

**Structural enforcement:**
- Retrieved chunks are injected into the user message with explicit `--- Excerpt N [Source: filename] ---` labels
- Chunks with distance > 0.75 are filtered out before generation (`RELEVANCE_THRESHOLD` in `config.py`)
- Temperature set to 0.1 to reduce creative extrapolation
- The Gradio UI separately displays source filenames so users can verify citations

**How source attribution is surfaced in the response:**

The LLM cites sources inline using `[Source: filename.txt]` in every answer. The Gradio UI also shows a separate "Retrieved from" panel listing all source documents used, plus an expandable "Retrieved chunks" debug view.

### Example Responses

**Query:** "What is the most popular restaurant at BOLO?"

**Response:**
> The most popular restaurant at BOLO is the Mediterranean Deli (Med Deli) [Source: 02_bolo_bottom_of_lenoir.txt, Source: 06_med_deli_student_favorite.txt]. It is ranked #1 out of all BOLO restaurants in Daily Tar Heel's campus dining rankings [Source: 06_med_deli_student_favorite.txt].

**Query:** "What is open late on Franklin Street?"

**Response:**
> On Franklin Street, the following options are open late:
> - Time-Out Restaurant is open 24 hours [Source: 07_franklin_street_food_guide.txt]
> - Cosmic Cantina is open until 4 AM daily [Source: 10_cosmic_cantina_reviews.txt]
> - Grk Yeero is open late after bars close [Source: 08_late_night_eating_guide.txt]

### Out-of-Scope Query

**Query:** "What is the best fraternity on campus?"

**Response:**
> I don't have enough information in my sources to answer that question. None of the provided filenames mention fraternities.

---

## Query Interface

**How to run:** `python app.py` → opens Gradio UI at `http://127.0.0.1:7860`

**Input fields:**
- **Your question** — free-text question about UNC dining
- **Use hybrid search** — checkbox to combine semantic + BM25 keyword search (stretch feature)

**Output fields:**
- **Answer** — grounded LLM response with inline source citations
- **Retrieved from** — bullet list of source document filenames
- **Retrieved chunks (debug)** — expandable panel showing chunk text and distance scores

### Sample Interaction

```
User:  How many PLUS Swipes do I get on the All Access plan?

Answer: You get 35 PLUS Swipes on the All Access meal plan
        [Source: 05_plus_swipes_and_flex.txt]
        [Source: 04_meal_plans_explained.txt]

Retrieved from:
• 05_plus_swipes_and_flex.txt
• 04_meal_plans_explained.txt
• 09_plus_swipe_evening_problem.txt
```

---

## Evaluation Report

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | Which dining hall has better food, Lenoir or Chase? | Chase has better food/quality; Lenoir wins on North Campus location | Correctly says Chase has better food and quality per student surveys. Does not mention Lenoir's location advantage. | Relevant | Partially accurate |
| 2 | How many PLUS Swipes on All Access? | 35 PLUS Swipes | Correctly answers 35 PLUS Swipes with citations | Relevant | Accurate |
| 3 | Best vegan food option on campus? | Med Deli spicy falafel, Cosmic Cantina vegan platter, or CholaNad | Mentions Chase vegan rotation and Med Deli/CholaNad PLUS Swipes. Misses Cosmic Cantina and spicy falafel as top picks. | Relevant | Partially accurate |
| 4 | PLUS Swipe options after 3 PM? | Chick-fil-A, Alpaca, The Scoop ice cream only; no vegan combos | Correctly lists all three evening vendors and notes no vegan/gluten-free combos | Relevant | Accurate |
| 5 | Wait times at Chase grill during lunch? | Not in documents — should refuse | Correctly refuses: "I don't have enough information in my sources to answer that question." | Partially relevant | Accurate |

**Retrieval quality:** Relevant / Partially relevant / Off-target
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

**Question that failed:** "What's the best vegan food option on campus?"

**What the system returned:**
> For the best vegan food option, consider Chase dining hall, which has a more diverse daily vegan hot entree rotation. Alternatively, you can use your PLUS Swipes at Med Deli or CholaNad for lunch.

**Root cause (tied to a specific pipeline stage):**

This is a **generation failure**, not a retrieval failure. Retrieval correctly returned `11_vegan_dietary_tips.txt` (dist: 0.304) with Med Deli and CholaNad recommendations, plus `10_cosmic_cantina_reviews.txt` (dist: 0.408) for late-night vegan options. However, the generation step prioritized Chase dining hall's "more diverse daily vegan rotation" — a secondary detail buried in the vegan tips doc — over the document's explicit top recommendations (Med Deli spicy falafel, Cosmic Cantina vegan platter). The LLM also failed to mention Cosmic Cantina despite it being in the retrieved set.

The root cause is prompt-level: the grounding instruction prevents hallucination but doesn't instruct the model to synthesize across multiple retrieved chunks by priority. When several chunks contain partial answers, the model latched onto the first plausible vegan mention (Chase) rather than the student-consensus favorites.

**What you would change to fix it:**
1. Add a prompt instruction: "When multiple sources offer recommendations, prefer sources that explicitly rank or call something a 'favorite' or 'best.'"
2. Include a relevance score in the context formatting so the model weights lower-distance chunks more heavily
3. Post-process retrieved chunks to deduplicate and rank by distance before injection

---

## Spec Reflection

**One way the spec helped you during implementation:**

The chunking strategy section in `planning.md` (400 chars, 80 overlap, paragraph-aware splitting) gave the AI tool enough specificity to generate `chunk_text()` that respected paragraph boundaries instead of blind character splits. When I ran `python ingest.py` and inspected the 5 sample chunks, each was a self-contained thought — no mid-sentence fragments or HTML artifacts. The architecture diagram also made it straightforward to implement each pipeline stage as a separate module (`ingest.py` → `retriever.py` → `generator.py` → `app.py`) without circular imports.

**One way your implementation diverged from the spec, and why:**

The evaluation plan originally included a question about Dining Dollars expiring, but UNC uses "Flex" and "PLUS Swipes" — not Dining Dollars. I replaced eval question 4 with "What PLUS Swipe options are available after 3 PM?" which better matches the actual document content and tests a real student pain point. I also added hybrid search (BM25 + semantic) as a stretch feature, which wasn't in the original spec but improved keyword-heavy queries like "Med Deli spicy falafel" by boosting exact token matches.

---

## AI Usage

**Instance 1 — Pipeline implementation**

- *What I gave the AI:* The full `planning.md` including domain, documents list, chunking strategy (400 chars, 80 overlap), retrieval approach (all-MiniLM-L6-v2, top-k=5), architecture diagram, and grounding requirements.
- *What it produced:* Complete `ingest.py`, `retriever.py`, `generator.py`, `query.py`, and `app.py` with ChromaDB integration and Gradio UI.
- *What I changed or overrode:* Switched the domain from Georgia Tech to UNC Chapel Hill after deciding on my university — rewrote all 12 documents, updated the system prompt, collection name, and eval questions. Verified the `results["documents"][0]` indexing in `retrieve()` matched the spec's nested-list warning. Added `RELEVANCE_THRESHOLD = 0.75` to filter low-quality chunks before generation.

**Instance 2 — Document collection and evaluation**

- *What I gave the AI:* Requests to research UNC dining via web search and compile student-sourced documents from Daily Tar Heel, dining.unc.edu, and student forums. Later asked it to run `eval_run.py` and fill the README from actual outputs.
- *What it produced:* 12 structured `.txt` documents covering Lenoir, Chase, BOLO, meal plans, Franklin Street, and late-night food. Evaluation results for all 5 test questions with retrieval distances and accuracy judgments.
- *What I changed or overrode:* Reviewed each document for factual accuracy against official sources (e.g., confirmed Chase Late Night hours are Sun–Thu only). Chose Question 3 (vegan options) as the failure case because the generation output was partially accurate but missed the top student recommendations — a more interesting failure than a clean refusal.

---

## Stretch Feature: Hybrid Search (+2 pts)

Combines semantic search (ChromaDB cosine similarity, weight 70%) with BM25 keyword search (weight 30%) via `rank-bm25`. Formula: `combined_score = 0.7 × semantic_similarity + 0.3 × bm25_normalized`. Enable via the "Use hybrid search" checkbox in the Gradio UI.

### Query 1: "Med Deli spicy falafel" — Hybrid wins

| Method | Top result | Score |
|--------|-----------|-------|
| Semantic | `06_med_deli_student_favorite.txt` (deli case items) | dist: 0.353 |
| Semantic | `06_med_deli_student_favorite.txt` (spicy falafel sandwich) | dist: 0.472 |
| Hybrid | `06_med_deli_student_favorite.txt` (deli case items) | 0.627 |
| Hybrid | `02_bolo_bottom_of_lenoir.txt` (Bobby Peters "spicy falafel" quote) | 0.594 |

**Winner: Hybrid** — boosts `02_bolo_bottom_of_lenoir.txt` into the top 2 because it contains the exact phrase "spicy falafel." Semantic-only never surfaces that chunk in top results.

### Query 2: "Chase Late Night hours" — Hybrid wins

| Method | Top result | Score |
|--------|-----------|-------|
| Semantic | `12_dining_hours_limitations.txt` (Late Night 9 PM–midnight) | dist: 0.337 |
| Hybrid | `12_dining_hours_limitations.txt` (same chunk) | 0.698 |
| Hybrid | `08_late_night_eating_guide.txt` (Chase Late Night section) | 0.667 |

**Winner: Hybrid** — same top chunk, but hybrid also surfaces the dedicated late-night guide as a second result, giving the LLM more complete context about Chase hours.

### Query 3: "Cosmic Cantina vegan" — Hybrid wins

| Method | Top result | Score |
|--------|-----------|-------|
| Semantic | `07_franklin_street_food_guide.txt` (Cosmic overview) | dist: 0.489 |
| Semantic | `08_late_night_eating_guide.txt` (Cosmic late night) | dist: 0.513 |
| Hybrid | `07_franklin_street_food_guide.txt` (Cosmic overview) | 0.640 |
| Hybrid | `10_cosmic_cantina_reviews.txt` (dedicated Cosmic reviews) | 0.560 |

**Winner: Hybrid** — pulls in `10_cosmic_cantina_reviews.txt` (which mentions the vegan platter) instead of only the generic late-night guide. Better for answering vegan-specific questions about Cosmic.

---

## Stretch Feature: Chunking Strategy Comparison (+1 pt)

Tested three strategies on the query *"What PLUS Swipe options are available after 3 PM?"*:

| Strategy | Chunk count | Top matching chunk | Verdict |
|----------|-------------|-------------------|---------|
| Small (200 chars, 40 overlap) | 148 | `09_plus_swipe_evening_problem.txt` — fragment starting mid-sentence | Too fragmented |
| **Current (400 chars, 80 overlap)** | **76** | `09_plus_swipe_evening_problem.txt` — full evening vendor list with context | **Best balance** |
| Large (800 chars, 100 overlap) | 36 | `05_plus_swipes_and_flex.txt` — merges evening problem with unrelated Flex info | Too diluted |

**Winner: 400/80 (current strategy).** Small chunks (148 total) split the evening vendor list across fragments, losing the self-contained "after 3 PM you only get Chick-fil-A, Alpaca, and The Scoop" thought. Large chunks (36 total) merged the PLUS Swipe evening problem with Flex payment info, making embeddings less precise for targeted queries. The 76-chunk corpus hit the sweet spot between specificity and context.
