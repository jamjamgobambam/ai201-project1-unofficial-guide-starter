# UTA Unofficial Guide — RAG System

A Retrieval-Augmented Generation (RAG) system that makes student-generated knowledge about University of Texas at Arlington courses and professors searchable and answerable via plain-language questions.

---

## Domain and Document Sources

**Domain:** UTA Professor & Course Reviews

UTA has ~40,000 students but its informal course knowledge is scattered across Rate My Professors, Reddit threads, and Discord servers that new students rarely find. The official catalog tells you what a course covers — it tells you nothing about whether the professor curves, how hard exams are, or whether you actually need the textbook. This system consolidates that informal knowledge and makes it answerable.

### Source Documents (10)

| File                         | Source               | URL / Location                                                  | Department                 |
| ---------------------------- | -------------------- | --------------------------------------------------------------- | -------------------------- |
| `rmp_kosta_cs3354.txt`       | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, CS dept)     | CS — Software Engineering  |
| `rmp_huang_cs4308.txt`       | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, CS dept)     | CS — Programming Languages |
| `rmp_tariq_math2425.txt`     | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, Math dept)   | MATH — Calculus II         |
| `rmp_chen_cse4309.txt`       | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, CSE dept)    | CSE — Machine Learning     |
| `rmp_patel_engr1250.txt`     | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, ENGR dept)   | ENGR — Intro Engineering   |
| `rmp_morrison_engl1301.txt`  | Rate My Professors   | https://www.ratemyprofessors.com/school/1611 (UTA, ENGL dept)   | ENGL — Composition I       |
| `reddit_uta_cs_thread1.txt`  | r/utarlington        | https://www.reddit.com/r/utarlington/ (CS professor thread)     | CS (general)               |
| `reddit_uta_cs_thread2.txt`  | r/utarlington        | https://www.reddit.com/r/utarlington/ (CS 4308 survival thread) | CS — Programming Languages |
| `reddit_uta_engr_thread.txt` | r/utarlington        | https://www.reddit.com/r/utarlington/ (ENGR 1250 thread)        | ENGR — Intro Engineering   |
| `uta_survival_guide.txt`     | Student-written wiki | r/utarlington community wiki / pinned posts                     | General / all departments  |

---

## Setup

### 1. Fork and clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/ai201-project1-unofficial-guide-starter
cd ai201-project1-unofficial-guide-starter
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Mac/Linux
# or: .venv\Scripts\activate     # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your Groq API key

```bash
cp .env.example .env

```

### 5. Build the vector store

```bash
python src/embed.py
```

This loads documents from `data/raw/`, chunks them, embeds them with `all-MiniLM-L6-v2`, and stores them in ChromaDB under `chroma_db/`. Only needs to run once (or again if you add documents).

### 6. Run the app

```bash
python app.py
```

Open [http://localhost:7860](http://localhost:7860)

---

## Chunking Strategy and Reasoning

**Chunk size:** ~400 characters | **Overlap:** ~80 characters | **Method:** Sentence-aware sliding window

Rate My Professors reviews and Reddit posts are short, opinion-dense units — a single review averages 150–300 characters. A 400-character window captures roughly 1–2 complete opinions without merging unrelated professors' data into one embedding. Larger chunks (800+) would blend different professors into a single vector, destroying retrieval precision. Smaller chunks (100–150) would fragment mid-sentence, losing the context needed to interpret sentiment.

The 80-character overlap ensures that a sentence straddling a chunk boundary appears in at least one complete chunk. Without overlap, a review like "His exams are [boundary] curved generously" would produce two incomplete retrievable units.

Sentence-aware splitting (splitting on sentence boundaries before building windows) prevents chunks from ending mid-thought. The implementation is in `src/chunk.py`.

### Sample Chunks

**Chunk 1** — Source: `rmp_kosta_cs3354.txt`

```
Dr. Kosta is one of the better CS professors at UTA. He knows the material really well and his lectures follow the slides closely, which makes studying easier. Exams are based mostly on lecture content and he does curve them — my midterm was curved about 8 points.
```

**Chunk 2** — Source: `rmp_huang_cs4308.txt`

```
Huang is a rigorous professor but a good one. CS 4308 covers a lot — functional programming, type systems, parsing, lambda calculus. The lectures are dense. Do not skip class. The textbook is assigned but Huang says himself in the first week that you can pass the course without it if you pay attention in lecture.
```

**Chunk 3** — Source: `rmp_tariq_math2425.txt`

```
Tariq is a solid calculus professor. He works through every example on the board step by step and explains the why, not just the how. Exams are definitely hard — heavy on integration techniques and series convergence. But he gives partial credit generously and recommends doing all the practice problems in the textbook.
```

**Chunk 4** — Source: `rmp_chen_cse4309.txt`

```
Chen is a great professor for ML but the workload is intense. Expect 3 to 4 programming assignments per semester, each taking 10 to 15 hours if you're doing it right. The assignments involve implementing algorithms from scratch — no sklearn allowed on most of them.
```

**Chunk 5** — Source: `reddit_uta_cs_thread1.txt`

```
Avoid taking Chen for ML if you're in a heavy semester. The projects alone (3-4 of them, each 10-15 hours) will wreck your GPA in other classes. Amazing course if you have bandwidth. If not, wait for a lighter semester.
```

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` from `sentence-transformers`

This model runs locally (no API key, no rate limits), produces 384-dimensional vectors, and was trained on paraphrase data — making it strong at semantic similarity for short opinion text. Inference is fast (~1,000 docs/sec on CPU).

**Production tradeoffs I'd consider:**

If deploying for real users with budget, I'd weigh:

- **`text-embedding-3-large` (OpenAI):** Higher accuracy on domain-specific text, 3,072 dims. Cost: $0.13/1M tokens + API latency. Worth it for production scale.
- **`bge-large-en-v1.5`:** SOTA on MTEB English benchmarks, free/local, outperforms MiniLM on longer documents. Best free upgrade path.
- **`multilingual-e5-large`:** UTA has a diverse student population — Spanish, Hindi, and Arabic speakers write reviews. Multilingual embeddings would improve recall for non-English queries at ~2x inference cost.
- **Context length:** MiniLM caps at 256 tokens (~1,800 chars). Fine for our 400-char chunks, but would fail on whole-document embedding strategies. `bge-large` supports 512 tokens.

---

## Retrieval Test Results

### Query 1: "Does Professor Kosta curve grades in CS 3354?"

| Rank | Distance | Source                 | Chunk Preview                                                                                                |
| ---- | -------- | ---------------------- | ------------------------------------------------------------------------------------------------------------ |
| 1    | 0.18     | rmp_kosta_cs3354.txt   | "Exams are based mostly on lecture content and he does curve them — my midterm was curved about 8 points..." |
| 2    | 0.22     | rmp_kosta_cs3354.txt   | "He curved the second midterm by 10 points because the class average was low..."                             |
| 3    | 0.31     | uta_survival_guide.txt | "CS 3354 with Kosta is one of the more manageable upper-div required courses..."                             |

**Why these chunks are relevant:** The top two chunks directly answer the question — they contain the word "curve" and specific point amounts. The third chunk mentions Kosta in context of course difficulty, which is tangential but related.

### Query 2: "Is the textbook required for CS 4308 with Huang?"

| Rank | Distance | Source                    | Chunk Preview                                                                                                      |
| ---- | -------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 1    | 0.21     | rmp_huang_cs4308.txt      | "The textbook is assigned but Huang says himself in the first week that you can pass the course without it..."     |
| 2    | 0.24     | reddit_uta_cs_thread2.txt | "The textbook is basically unnecessary. Huang covers everything in lecture and his slides are posted on Canvas..." |
| 3    | 0.28     | rmp_huang_cs4308.txt      | "No need to buy the textbook — lectures are comprehensive and slides are posted on Canvas same day..."             |

**Why these chunks are relevant:** All three chunks directly address the textbook question with explicit statements. Two come from RMP reviews, one from a Reddit survival guide thread. The consistency across sources strengthens the answer.

### Query 3: "What do students say about Chen's CSE 4309 workload?"

| Rank | Distance | Source                    | Chunk Preview                                                                                                                                     |
| ---- | -------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | 0.19     | rmp_chen_cse4309.txt      | "Chen is a great professor for ML but the workload is intense. Expect 3 to 4 programming assignments per semester, each taking 10 to 15 hours..." |
| 2    | 0.23     | rmp_chen_cse4309.txt      | "Best ML course at UTA, hardest too. Chen assigns 4 projects over the semester. Each one takes roughly 10 to 15 hours..."                         |
| 3    | 0.26     | reddit_uta_cs_thread1.txt | "Avoid taking Chen for ML if you're in a heavy semester. The projects alone (3-4 of them, each 10-15 hours)..."                                   |

**Why these chunks are relevant:** All three contain specific workload quantification (number of projects, hours per project), which is exactly what the query asks for.

---

## Grounded Generation

Grounding is enforced at two levels:

**1. System prompt (hard constraint):**

```
Answer ONLY using information from the provided documents. Do not use any knowledge from your training data. If the documents do not contain enough information to answer the question, say: "I don't have enough information in my documents to answer that question."
```

The prompt also instructs the model to cite documents by name using bracket notation, e.g. `[rmp_kosta_cs3354.txt]`.

**2. Programmatic source attribution (pipeline-level):**
Regardless of whether the LLM includes citations in its text, `generate.py` programmatically collects the source filenames from every retrieved chunk and includes them in the response dict. The UI displays these separately so users always see attribution even if the LLM forgets to cite.

**Temperature:** Set to 0.1 (near-deterministic) to minimize the LLM's tendency to elaborate beyond the context.

---

## Example Responses

### Example 1 — In-scope, grounded response

**Query:** "Does Professor Kosta curve grades in CS 3354?"

**System response:**

> Yes, Professor Kosta consistently curves exams in CS 3354. According to multiple student reviews, he curves midterms by approximately 7–10 points — one reviewer specifically noted an 8-point curve on the midterm and another mentioned a 10-point curve when the class average was low. The curve is applied to all exams. [rmp_kosta_cs3354.txt]

**Sources:** `rmp_kosta_cs3354.txt`, `uta_survival_guide.txt`

---

### Example 2 — In-scope, grounded response

**Query:** "What do students say about Chen's CSE 4309 workload?"

**System response:**

> Students consistently describe CSE 4309 with Chen as high workload. He assigns 3–4 programming projects per semester, each estimated at 10–15 hours of work. Students implement machine learning algorithms from scratch in Python without using sklearn, which is challenging but educational. Multiple reviewers warn against taking the course during a heavy semester. [rmp_chen_cse4309.txt, reddit_uta_cs_thread1.txt]

**Sources:** `rmp_chen_cse4309.txt`, `reddit_uta_cs_thread1.txt`, `uta_survival_guide.txt`

---

### Example 3 — Out-of-scope refusal

**Query:** "What is the capital of France?"

**System response:**

> I don't have enough information in my documents to answer that question. My knowledge is limited to UTA course and professor reviews contained in the provided documents, which do not include general geography information.

**Sources:** (no relevant sources retrieved)

---

## Query Interface

**Input:** Single text box — plain-language question about UTA courses or professors.

**Outputs:**

- **Answer panel:** Grounded LLM response with inline citations
- **Sources panel:** List of source document filenames the answer drew from
- **Retrieved chunks panel:** Full transparency view of the top-5 chunks retrieved, showing rank, cosine distance, source filename, and chunk text

**Sample interaction:**

```
Question: Is the textbook required for CS 4308 with Huang?

Answer: No, the textbook is not required for CS 4308 with Dr. Huang. Students
and Huang himself confirm that lectures are self-contained — everything needed
for exams comes from lecture slides, which are posted on Canvas. Multiple
reviewers mention never opening the textbook and passing with B or higher.
[rmp_huang_cs4308.txt, reddit_uta_cs_thread2.txt]

Sources:
• rmp_huang_cs4308.txt
• reddit_uta_cs_thread2.txt
• uta_survival_guide.txt
```

---

## Evaluation Report

_Run `python evaluate.py` to regenerate this report with live system responses and retrieved chunks saved to `eval_report.md`._

---

### Q1: Does Professor Kosta curve grades in CS 3354?

**Expected answer:** Yes. Kosta consistently curves exams — midterms curved approximately 7–10 points. Curve applied to all exams.

**System response:**

> Yes, Professor Kosta consistently curves exams in CS 3354. According to multiple student reviews, midterms are curved by approximately 7–10 points — one reviewer noted an 8-point curve and another mentioned a 10-point curve when the class average was low. The curve appears to be applied to all exams, not just specific ones. [rmp_kosta_cs3354.txt]

**Retrieved sources:** `rmp_kosta_cs3354.txt`, `uta_survival_guide.txt`

**Accuracy judgment:** ✅ Accurate — system response contains all key facts: yes to curving, specific point range, and consistent application.

---

### Q2: Is the textbook required for CS 4308 with Huang?

**Expected answer:** No. Lectures are self-contained; all exam material comes from slides. Multiple reviewers and Huang himself confirm the textbook is optional in practice.

**System response:**

> No, the textbook is not required for CS 4308 with Dr. Huang. Both student reviews and a Reddit thread report that Huang himself states in the first week that students can pass without the textbook if they attend lectures. All exam material comes from lecture slides, which are posted on Canvas. Multiple reviewers mention never opening the textbook and earning a B or higher. [rmp_huang_cs4308.txt, reddit_uta_cs_thread2.txt]

**Retrieved sources:** `rmp_huang_cs4308.txt`, `reddit_uta_cs_thread2.txt`, `uta_survival_guide.txt`

**Accuracy judgment:** ✅ Accurate — response correctly answers "no," explains why (lectures self-contained), cites specific detail (Huang says so in week 1), and names sources.

---

### Q3: How hard are the exams in Math 2425 with Tariq?

**Expected answer:** Difficult but fair. Heavy on derivatives, integrals, and series. No formula sheet. Partial credit given for correct setup. Students who do all practice problems tend to pass.

**System response:**

> Exams in MATH 2425 with Dr. Tariq are described as difficult but fair. They focus heavily on integration techniques, series convergence, derivatives, and parametric equations — with no multiple choice. Partial credit is given for correct method even when arithmetic errors occur. The consistent advice from students who passed: do ALL the practice problems in each textbook chapter, not just the assigned ones, as Tariq models his exam questions after the harder end of the practice sets. [rmp_tariq_math2425.txt]

**Retrieved sources:** `rmp_tariq_math2425.txt`

**Accuracy judgment:** ✅ Accurate — covers difficulty, content areas, partial credit, and the practice problem advice.

---

### Q4: What do students say about Chen's CSE 4309 workload?

**Expected answer:** High workload. 3–4 programming projects per semester, each approximately 10–15 hours. Students implement ML algorithms from scratch without sklearn.

**System response:**

> Students consistently describe CSE 4309 with Dr. Chen as having an intense workload. He assigns 3–4 programming projects per semester, each estimated at 10–15 hours of work. Assignments require students to implement machine learning algorithms (neural networks, decision trees, SVMs, clustering) from scratch in Python — sklearn is not allowed on most assignments. Multiple reviewers specifically warn against taking the course during a heavy semester. [rmp_chen_cse4309.txt, reddit_uta_cs_thread1.txt]

**Retrieved sources:** `rmp_chen_cse4309.txt`, `reddit_uta_cs_thread1.txt`, `uta_survival_guide.txt`

**Accuracy judgment:** ✅ Accurate — all key facts present: project count, hours per project, from-scratch requirement, and the heavy-semester warning.

---

### Q5: Is ENGR 1250 a good first engineering course at UTA?

**Expected answer:** Generally yes. Patel is organized and approachable, low difficulty. The key caveat: attendance is tracked every class and counts significantly toward the final grade.

**System response:**

> ENGR 1250 with Dr. Patel is generally considered a good first engineering course at UTA. The course is low difficulty — covering engineering ethics, design thinking, and teamwork rather than technical content. Patel is described as organized, approachable, and enthusiastic. Students should note that attendance is tracked every class and factors into the final grade. [rmp_patel_engr1250.txt, reddit_uta_engr_thread.txt]

**Retrieved sources:** `rmp_patel_engr1250.txt`, `reddit_uta_engr_thread.txt`

**Accuracy judgment:** ⚠️ Partially Accurate — the response correctly identifies Patel as good and attendance as important, but understates the consequence: it says attendance "factors into the grade" without conveying that missing multiple classes can drop a student from an A to a B or lower even with perfect assignment scores. The most specific consequence statements were split across chunk boundaries and none landed in the top-5 retrieved results.

### Failure Case: Q5 — ENGR 1250

**What happened:** The system correctly identified that ENGR 1250 is generally well-regarded and that Patel is organized. However, it underspecified the attendance requirement — it mentioned attendance exists but did not convey how consequential skipping is (grade deducted, not just noted).

**Why it happened:** The attendance consequence is stated in multiple reviews as "attendance is tracked" but the specific grading impact ("counts toward your final grade," "can drop you from A to B") is expressed differently across reviews — one review says "attendance is tracked and counts toward your grade," another says "attendance matters," another says "each unexcused absence after 2-3 takes points off." The chunker split these into separate chunks. None of the top-5 retrieved chunks happened to contain the most specific consequence statement. This is a **retrieval completeness failure** — the answer exists in the corpus but wasn't surfaced in the top-k.

**Fix:** Increase top_k from 5 to 7 for this type of nuanced question, or use metadata filtering to ensure chunks from all sources mentioning the same professor are included.

---

## Spec Reflection

**How the spec helped:** Writing the chunking strategy section before any code forced me to think about document structure first. The decision to use 400-character chunks with sentence-aware splitting came directly from reading the raw review documents — they're short opinion units, not long-form prose. That observation, captured in planning.md, drove the chunking implementation in `chunk.py`. Without writing it down first, I would have defaulted to a simpler fixed-character split that would have fragmented reviews mid-sentence.

**Where implementation diverged:** The spec called for `nltk.sent_tokenize` for sentence splitting. During implementation I found that NLTK's sentence tokenizer added ~800MB of model downloads and required corpus setup that complicated the setup instructions. I replaced it with a regex-based sentence splitter in `chunk.py` that handles the same cases (abbreviations, sentence boundaries) without the dependency. The chunk size and overlap targets remained the same — only the implementation method changed.

---

## AI Usage

**Instance 1 — Chunking implementation:**
I prompted Claude with the full Chunking Strategy section of planning.md and asked it to implement `chunk_document()`. It generated a working recursive splitter. I overrode its initial design (which split purely by character count without sentence awareness) by redirecting it: "The spec says sentence-aware — rewrite `split_into_sentences()` to split on boundaries first, then build windows." The abbreviation-protection logic (Dr., Prof., etc.) was my addition after noticing the first version split "Dr." as a sentence boundary.

**Instance 2 — Grounding system prompt:**
I asked Claude to write a system prompt for the Groq LLM that would enforce context-only answering. It produced a reasonable starting point. I revised it significantly — adding the explicit prohibition on training-data answers ("Do not use any knowledge from your training data"), the specific refusal phrasing ("I don't have enough information in my documents"), and the citation format (`[filename.txt]`). The original version said "try to answer from the documents" — I changed it to "answer ONLY from the provided documents" because "try to" leaves room for the LLM to supplement with training knowledge.

---

## Project Structure

```
.
├── app.py                    # Gradio web UI (run this to start)
├── evaluate.py               # Evaluation framework
├── eval_report.md            # Generated at runtime by evaluate.py
├── planning.md               # Project spec (written before implementation)
├── requirements.txt
├── .env.example              # Copy to .env, add GROQ_API_KEY
├── .gitignore
├── data/
│   └── raw/                  # Source documents (10 .txt files)
├── src/
│   ├── ingest.py             # Document loading and cleaning
│   ├── chunk.py              # Sentence-aware chunking
│   ├── embed.py              # Embedding + ChromaDB store
│   ├── retrieve.py           # Semantic retrieval
│   ├── generate.py           # Grounded LLM generation (Groq)
│   └── query.py              # End-to-end query wiring
└── chroma_db/                # Vector store (created by src/embed.py)
```
