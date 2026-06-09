# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

This guide covers **Georgia Tech's Online Master of Science in Computer Science (OMSCS)** — specifically the gap between what the program *officially* documents (degree requirements, specialization tracks, admissions rules) and what *students actually experience* (which courses are brutal, how heavy the real workload is, which professors and lectures are worth your time).

This knowledge is valuable because the two halves live in completely different places and rarely meet. The official Georgia Tech pages tell you a specialization needs 30 credit hours but say nothing about the fact that Graduate Algorithms is a notorious weed-out course that derails many students. Conversely, the student forums (Reddit, OMSCentral, OMSHub, Discord) are rich in workload data and opinion but scattered, anonymous, and inconsistent — there's no single place that answers "given the official rules, which courses should I actually take and in what order?" A prospective or current OMSCS student has to manually cross-reference an official catalog page against hundreds of crowd-sourced reviews. This system makes that cross-reference a single query.

---

## Documents

<!-- 11 sources spanning official Georgia Tech pages and student-generated content.
     Official sources give authoritative structure; community sources give lived experience.
     Coverage is deliberately overlapping so no single question relies on one source. -->

| #  | Source | Description | URL or location |
|----|--------|-------------|-----------------|
| 1  | OMSCS Home | Program overview, structure, specializations | https://omscs.gatech.edu/ |
| 2  | OMSCS Degree Requirements | Credit hours, graduation requirements | https://omscs.gatech.edu/program-info/degree-requirements |
| 3  | OMSCS Specializations | Course-to-specialization mapping (key structural source) | https://omscs.gatech.edu/specializations |
| 4  | r/OMSCS subreddit | Student opinions, struggle points, course chatter | https://www.reddit.com/r/OMSCS/ |
| 5  | RateMyProfessors (GT) | Student opinions on professor/teaching quality | https://www.ratemyprofessors.com/school/361 |
| 6  | OMSCentral | Crowd-sourced course workload & difficulty ratings | https://www.omscentral.com/ |
| 7  | OMSHub | Course workload data & grade distributions | https://omshub.org/ |
| 8  | OMSCS Notes | Course content & structure summaries | https://www.omscs-notes.com/ |
| 9  | OMSCS Discord | Student opinions & informal advice | https://discord.gg/6wwdAq7e |
| 10 | GT Grad — Online CS | Credit hours, admissions requirements | https://grad.gatech.edu/degree-programs/computer-science-online |
| 11 | GT Professional Education — CS | Official program structure & overview | https://pe.gatech.edu/degrees/computer-science |

**Coverage map** (every question is backed by ≥2 sources, so no question has a single point of failure):

- Specializations & program structure → 1, 3, 11
- Credit hours & graduation requirements → 2, 10
- Course-to-specialization mapping → 3 (the dedicated, most important single source)
- Course workload & difficulty → 6, 7, 8
- Student opinions & struggle points → 4, 5, 9

**Structural note (informs chunking below):** this is a *mixed corpus*. Sources 1–3, 10, 11 are long-form official pages where key facts are concentrated in short, factual passages ("30 credit hours," a bulleted specialization list). Sources 4–9 are short, opinion-dense review/comment text where a single review (1–4 sentences) is often a complete, self-contained thought. These two shapes pull chunking in opposite directions, which the strategy below has to reconcile.

---

## Chunking Strategy

**Chunk size:** ~512 characters target (≈100–130 tokens), hard cap ~800 characters.

**Overlap:** ~80 characters (~15%).

**Reasoning:**

I'm using **recursive, boundary-aware splitting** (split on paragraph breaks first, then sentence boundaries, then fall back to character count only if a single sentence exceeds the cap) rather than a blind fixed-width split. Here's why these numbers fit *this* corpus:

- **The embedding model caps the upper bound.** `all-MiniLM-L6-v2` truncates input at **256 tokens** — anything longer is silently cut, so its meaning never reaches the embedding. My ~800-character hard cap (~200 tokens) keeps every chunk comfortably under that ceiling so no content is lost at embed time. This alone rules out the "split every 500 *words*" style of large chunk.
- **Reviews are naturally short and self-contained**, so I want chunks small enough that one review ≈ one chunk. If I merged ten OMSCentral reviews into a 2,000-character chunk, the embedding would average across ten opinions and match no specific query well (the "too large / too diluted" failure). A ~512-char target means a typical 2–3 sentence review stays whole and distinct.
- **But not so small that facts fragment.** Official pages state things like "Each specialization requires 30 credit hours" — if I chunked at ~200 chars, that fact could split from the specialization it modifies and become unretrievable in context (the "too small / fragment" failure). ~512 chars holds a complete factual paragraph.
- **Overlap of ~80 chars** is a cheap insurance policy against facts that straddle a boundary — e.g., a sentence naming a course at the end of one paragraph and its workload hours at the start of the next. 15% is enough to stitch adjacent context without bloating the chunk count with near-duplicates.

**Expected chunk count:** with 11 sources of mixed length, I expect roughly **150–500 chunks**. That sits inside the project's sanity band (>50, <2,000): low enough that each embedding carries real meaning, high enough that specific queries can match precisely. I'll record the actual count after building and revisit these numbers if I land outside that band.

**Metadata per chunk:** `source` (which of the 11 documents), `source_type` (`official` | `community`), and `chunk_index` (position within the document). `source_type` is groundwork for the Metadata Filtering stretch feature and lets me reason later about whether a wrong answer came from official vs. community text.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers` — runs locally, no API key, no rate limits. It's a strong default for short English passages, which is most of this corpus.

**Top-k:** **5**. Rationale: many of my questions (e.g., "which courses are highest workload?") are *aggregate opinion* questions where the answer is the consensus across several reviews, not a single sentence. k=5 gives the LLM enough corroborating chunks to see a pattern without diluting the context with loosely-related material that pulls the answer off-target. I'll start at 5 and tune down toward 3–4 if I see off-topic chunks creeping into results, or up if relevant content is consistently missing.

**Production tradeoff reflection:** If I were deploying this for real users and cost weren't the constraint, I'd weigh:

- **Accuracy on domain-specific text** — MiniLM is general-purpose. A larger model (`all-mpnet-base-v2`) or an API embedding model (OpenAI `text-embedding-3-large`, Voyage, Cohere) would likely match course-code aliases and jargon better, at higher latency/cost.
- **Context length** — MiniLM's 256-token cap forces small chunks. A model with a longer window (many API models handle 8k+ tokens) would let me keep whole long-form sections intact and chunk more coarsely, simplifying the pipeline.
- **Local vs. API** — local means free, private (relevant since some content is from anonymous students), and offline-capable, but bounded by my hardware. An API removes the hardware ceiling and usually improves accuracy but adds per-query cost, network latency, rate limits, and a privacy question about sending user queries off-box.
- **Multilingual support** — not a real need here (OMSCS content is English), so I wouldn't pay the accuracy/size cost of a multilingual model for this domain.

---

## Evaluation Plan

<!-- 5 specific, verifiable questions spanning official facts and community-opinion synthesis.
     Q1, Q2, Q4 are checkable against authoritative sources. Q3 and Q5 require synthesizing
     opinion across many short review chunks — these are the likely failure cases. -->

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | How many credit hours are required to complete the OMSCS degree? | 30 credit hours total — equivalent to 10 three-credit courses. (Sources 2, 10) |
| 2 | What specializations does OMSCS offer? | The specialization tracks listed on the official specializations page — Computing Systems, Interactive Intelligence, and Machine Learning. (Sources 1, 3, 11) |
| 3 | Which OMSCS courses do students report as having the highest workload? | Courses repeatedly cited on OMSCentral/OMSHub as the heaviest weekly hours — e.g., Graduate Algorithms (CS 6515), Compilers, High Performance Computing. (Sources 6, 7, 4) |
| 4 | Is an undergraduate degree in Computer Science required to be admitted to OMSCS? | No — a CS bachelor's is not strictly required, but applicants are expected to have a strong background in programming and relevant math/CS preparation. (Sources 10, 1) |
| 5 | What do students say about Graduate Algorithms (CS 6515)? | Widely described as one of the hardest, most stressful, theory-heavy courses and a common stumbling block; students recommend not pairing it with another hard course. (Sources 4, 5, 6) |

---

## Anticipated Challenges

1. **Aggregate-opinion questions may under-retrieve.** Q3 ("highest workload") and Q5 (course sentiment) have answers that are a *consensus across many short reviews*, not a single sentence. Top-k=5 retrieves only 5 chunks — if the heavy-workload reviews are spread across dozens of near-identical short chunks, semantic search may return five reviews about one course and miss the broader distribution, producing a confident but partial answer. This is my most likely failure case to document.

2. **Course-code / nickname aliasing.** Students call the same course "GA," "Graduate Algorithms," and "CS 6515" interchangeably; official pages use only the formal title and code. The embedding model may not treat these as equivalent, so a query using one alias could fail to retrieve chunks that use another. This is a classic out-of-vocabulary retrieval gap.

3. **Mixed-corpus noise & inconsistency.** Official pages carry heavy boilerplate (nav menus, footers, cookie banners) that must be cleaned, while community text carries off-topic chatter and contradictory opinions. Leftover boilerplate would create junk chunks that pollute retrieval; un-reconciled contradictions could surface as confidently-stated but one-sided answers.

---

## Architecture

```mermaid
flowchart LR
    A["Document Ingestion<br/>11 sources → raw .txt<br/>(requests / manual copy,<br/>pdfplumber if PDF)"]
      --> B["Cleaning + Chunking<br/>strip boilerplate, then<br/>recursive boundary-aware split<br/>~512 chars / ~80 overlap"]
    B --> C["Embedding + Vector Store<br/>all-MiniLM-L6-v2<br/>(sentence-transformers)<br/>→ ChromaDB + metadata"]
    C --> D["Retrieval<br/>semantic similarity<br/>top-k = 5"]
    D --> E["Generation<br/>Groq llama-3.3-70b-versatile<br/>grounded prompt + source citation"]
    E --> F["Query Interface<br/>Gradio web UI"]
```

Stages: **Document Ingestion → Chunking → Embedding + Vector Store → Retrieval → Generation**, each labeled with its tool. Metadata (`source`, `source_type`, `chunk_index`) flows from chunking through the vector store so retrieval can return source names for attribution at generation time.

---

## AI Tool Plan

I'll use **Claude (Claude Code)** as the primary code-generation tool, feeding it specific sections of this `planning.md` as the spec for each stage and verifying every output against the spec before relying on it downstream.

**Milestone 3 — Ingestion and chunking:**
I'll give Claude the *Documents* table (source types: official HTML pages + community text), the *Chunking Strategy* section (recursive boundary-aware, ~512 chars, ~80 overlap, the ~150–500 chunk target), and the metadata fields. I'll ask it to implement `load_documents()` (load raw text per source into `documents/`, save a consistent format), `clean_document()` (strip nav/footers/cookie banners/HTML entities), and `chunk_text()` matching my exact size/overlap with paragraph→sentence→char fallback. **Verification:** print one cleaned document and read it for leftover boilerplate; print 5 chunks and confirm each is self-contained; assert total chunk count lands in 150–500 and no zero-length chunks.

**Milestone 4 — Embedding and retrieval:**
I'll give Claude the *Retrieval Approach* section and the architecture diagram, and ask it to implement embedding with `SentenceTransformer("all-MiniLM-L6-v2")`, loading into ChromaDB with my three metadata fields, and a `retrieve(query, k=5)` returning chunks + source + distance. **Verification:** run 3 of my 5 eval questions, print returned chunks with distance scores, confirm top results are on-topic and distances are below ~0.5; check that the `source` metadata matches where the chunk actually came from.

**Milestone 5 — Generation and interface:**
I'll give Claude my grounding requirement (answer *only* from retrieved chunks; say "I don't have enough information on that" otherwise), the desired output format (answer + cited source list), and the Gradio skeleton. I'll ask it to wire `ask(question)` → retrieve → grounded Groq call → response with programmatically-appended source names. **Verification:** read the generated system prompt to confirm grounding is *enforced*, not suggested; test an in-scope query (answer must be traceable to a retrieved chunk), and an out-of-scope query (must refuse rather than answer from general knowledge).
