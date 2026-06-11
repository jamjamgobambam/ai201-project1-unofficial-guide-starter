# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

**Internship & career recruiting** covers the unwritten rules of how students actually land
internships — the real timelines by industry, what application volume is normal, how to network
beyond job boards, and whether (and how) to negotiate an offer.

This knowledge is hard to find in one place because official career center advice is generic and
sanitized for mass audiences, while the candid peer intelligence (forum threads, student blog
posts, practitioner debates) is scattered across dozens of platforms with no shared structure.
Career centers publish *what you should do*; students and professionals on forums argue *what
actually works*. The gap between those two is precisely where this guide lives. A first-year
student who misses October recruiting for finance may not realize their mistake until spring —
because no single official source spells out industry-specific deadlines plainly.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Cornell Career Services | Long structured article breaking down recruiting start dates by industry (finance, consulting, tech, government). Key facts spread across industry-specific subsections. | `https://career.cornell.edu/resources/recruiting-timeline-by-career-pathways/` |
| 2 | Tippie Career Services (Iowa) PDF | Dense one-pager. Key data in a visual timeline chart (industry rows × month columns) + short prose defining "structured" vs. "just-in-time" hiring. Chart requires manual transcription before ingestion. | `https://students.tippie.uiowa.edu/sites/students.tippie.uiowa.edu/files/2025-08/TCS-Recruiting-Timelines.pdf` |
| 3 | University of Florida Career Center | Medium-length prose guide. Explains early structured corporate recruiting (offers before Thanksgiving) vs. rolling/small-firm hiring. No headers — prose-heavy. | `https://career.ufl.edu/recruitment-timeline-and-what-should-i-know-before-i-start-to-apply/` |
| 4 | Berkeley Life — Internship Success Tips | ~700-word student-written essay (sophomore author). 3–4 sections; key facts concentrated in 1–2 sentences each (e.g., "applying to 40 internships per cycle is pretty common"). Easy to chunk by section. | `https://life.berkeley.edu/internship-success-tips/` |
| 5 | University of Colorado — Finding Internships Pt. 1 | Short bullet-point advisor guide. Recommends ~50 applications; tips on Handshake saved searches and LinkedIn inbound. Facts live in bullet headers, not prose. | `https://www.colorado.edu/artssciences-advising/resource-library/career-development/finding-keeping-internships-part-one` |
| 6 | UW-Madison MediaFluency — No Experience? | Short (~400-word) 3-tip listicle for freshmen with no experience. Very high signal density — each paragraph contains one discrete, actionable claim. | `https://mediafluency.sjmc.wisc.edu/?p=6879` |
| 7 | Amherst Career Center — How to Cold Email | Medium-length numbered how-to (~600 words). Key facts in step headers; body paragraphs elaborate with examples. Natural chunk boundary = one step. | `https://careers.amherst.edu/blog/2024/04/25/how-to-cold-call-email/` |
| 8 | Mizzou Career Center — Cold Emailing Guide | Similar structure to #7 — numbered steps with prose elaboration. Covers researching companies, writing subject lines, and tailoring emails. | `https://career.missouri.edu/career-scoop/cold-emailing-a-great-way-to-find-hot-job-leads/` |
| 9 | Teamblind — Career Fair vs. Cold Emailing | Forum thread, ~15 replies, 1–4 sentences each. Signal distributed across multiple replies; no single post is authoritative. Requires grouping replies into coherent chunks. | `https://www.teamblind.com/post/speaking-to-recruiters-at-career-fair-vs-cold-emailing-wvcgv3mn` |
| 10 | Codepath Student Career Handbook (GitHub) | Long markdown guide with headers. Data-driven: median SWE intern pay ~$6,800/month; when to negotiate and how to frame the ask. Must use raw GitHub URL to get actual content. | `https://raw.githubusercontent.com/codepath/student-career-handbook/master/offer-and-salary-negotiation/negotiating-on-internship-salary.md` |
| 11 | Teamblind — "Should I Negotiate My SWE Internship Offer?" | Short forum thread (~15 replies). One poster nearly had offer rescinded; another negotiated up 25% with a competing offer. Contradictory peer advice — that's the point. | `https://www.teamblind.com/post/should-i-negotiate-swe-internship-offer-j3djjxpn` |
| 12 | Teamblind — "Negotiations as an Intern" | Similar forum format to #11. Mixed practitioner debate: most say intern pay is non-negotiable; a few successfully pushed back. Useful for representing genuine disagreement. | `https://www.teamblind.com/post/negotiations-as-an-intern-q4dphsen` |

---

## Chunking Strategy

**Chunk size:** 120 words (~160 tokens) — revised down from 450 tokens after corpus measurement. Total corpus is ~6,500 words across 12 documents; 450-token chunks produced only 26 chunks (below the 50-chunk floor). 120-word chunks produce 74 chunks, with average chunk size of ~99 words — fine-grained enough for precise retrieval on this corpus size.

**Overlap:** 30 words (~40 tokens) — scaled down proportionally from 75 tokens to match the reduced chunk size.

**Reasoning:**

My corpus has three structurally distinct document types; the chunking strategy has to work across all three:

**Long structured guides** (Cornell, Codepath, UF, Amherst, Mizzou): Key information is spread across paragraphs and subsections. 450 tokens captures one full "thought unit" — typically one step, one industry's timeline, or one piece of advice with its explanation. Smaller chunks (e.g., 200 tokens) would split a step header from its body, making individual chunks too thin to answer questions on their own. Larger chunks (e.g., 1,000 tokens) would cram multiple unrelated tips together, hurting retrieval precision.

**Short listicles and blog posts** (Berkeley, UW-Madison, Colorado): These documents are 400–700 words total. Each tip or section naturally becomes one chunk. Overlap is less critical here but still protects against a tip's closing sentence setting up the next tip's context.

**Forum threads** (Teamblind ×3): Each reply is 1–4 sentences (50–150 tokens). A 450-token chunk groups 3–6 related replies — enough to capture a coherent sub-debate ("is negotiating safe?") without losing conversational thread. Chunking individual replies would be too sparse to retrieve meaningfully; chunking an entire thread at once dilutes retrieval.

**Why 75-token overlap?** The primary risk is a key fact bridging two chunks — e.g., a negotiation tactic's setup at the end of one chunk, with the payoff sentence starting the next. 75 tokens (roughly 2–4 sentences) catches most such bridge cases without meaningfully bloating the vector store.

**Signals of too-small chunks:** Retrieved fragments can't stand alone — e.g., "This is important because..." with no antecedent. The LLM hallucinates context to fill the gap.

**Signals of too-large chunks:** Retrieval scores drop because a query matches only one sentence in a 1,000-token block; the LLM answer wanders into off-topic content embedded in the same chunk.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers`

**Top-k:** 5

**Production tradeoff reflection:**

`all-MiniLM-L6-v2` maps semantically similar passages to nearby vectors even when surface vocabulary differs — so a query like "when should I start applying?" correctly retrieves chunks using language like "fall recruiting season opens in September" without exact word overlap. That's the core value of semantic search over keyword search for this domain.

Top-k = 5 gives the LLM enough context to synthesize across 2–3 sources (useful for questions where official advice and peer experience diverge) without flooding the prompt with tangentially related content. Fewer than 3 risks missing a key source; more than 8 starts diluting the context window.

If cost were no constraint, I'd evaluate `text-embedding-3-large` (OpenAI) for higher accuracy on domain-specific phrasing ("return offer," "LDP program," "on-cycle recruiting"), and `multilingual-e5-large` if the guide needed to serve international students asking in other languages. Both improve retrieval precision at the cost of latency and per-query compute.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | When does investment banking internship recruiting typically open, and how are most full-time roles filled in that industry? | Applications often open 12–18 months in advance and are reviewed on a rolling basis. Most full-time roles are filled via return offers extended to previous interns — not through separate FTE recruiting cycles. (Sources: #2, #1) |
| 2 | How many internship applications should a student realistically submit in one recruiting cycle? | 40–50 applications is commonly cited as a realistic target volume; applying to fewer is described as undershooting by both advisors and students. (Sources: #4, #5) |
| 3 | What is the difference between "structured hiring" and "just-in-time hiring"? | Structured hiring is proactive: employers anticipate roles months ahead and recruit on a fixed calendar timeline. Just-in-time hiring is reactive: roles are posted and filled quickly in response to immediate needs, with no fixed schedule. (Source: #2) |
| 4 | Is it possible to negotiate an internship salary, and what is the documented risk of trying? | Opinions split sharply: most large tech companies have standardized, non-negotiable intern bands. However, at least one Teamblind poster successfully negotiated 25% higher using a competing offer, while another reported their offer was nearly rescinded after attempting to negotiate. (Sources: #11, #12) |
| 5 | Which is more effective for getting a recruiter's attention — a career fair conversation or a cold email — and why? | Career fair in-person contact is consistently rated higher: a recruiter who travels to your school has already signaled willingness to hire from it, and in-person conversation is harder to dismiss than a cold email. Cold email remains a valid supplement for companies not attending your fair. (Source: #9) |

---

## Anticipated Challenges

1. **Forum thread noise and contradiction.** Teamblind replies vary wildly in quality — thoughtful practitioner advice sits next to dismissive one-liners. A chunk grouping a sarcastic reply with a genuine answer may mislead retrieval or confuse the LLM. Mitigation: during ingestion, strip replies under 15 tokens (noise, not signal) and tag forum chunks with `doc_type: "peer_opinion"` metadata so the generation prompt can instruct the LLM to flag uncertainty when answers come primarily from peer sources rather than official ones.

2. **Timeline data stranded in a visual chart.** The Tippie PDF's most valuable content — the industry-by-month recruiting grid — is a visual table, not prose. Raw PDF text extraction turns it into a jumbled sequence of month names and industry labels with no relational structure. Mitigation: manually transcribe the chart into structured prose sentences ("Accounting internship applications typically open in August–September and close by November...") before ingestion. This is the one document that cannot be processed programmatically without loss.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     DOCUMENT INGESTION                           │
│  Tools: requests + BeautifulSoup (HTML), PyMuPDF (PDF)           │
│  Input:  12 source URLs / files                                  │
│  Output: .txt files, one per source, with metadata header        │
│  Special: Tippie chart → manual prose transcription              │
│           Codepath → raw.githubusercontent.com URL               │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                         CHUNKING                                 │
│  chunk_size: 450 tokens  │  overlap: 75 tokens                   │
│  Long guides   → fixed-size sliding window with overlap          │
│  Forum threads → group replies into ~450-token blocks            │
│  Short posts   → one section / tip = one chunk                   │
│  Output: list of (chunk_text, metadata_dict) tuples              │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                  EMBEDDING + VECTOR STORE                        │
│  Embedding model: all-MiniLM-L6-v2 (sentence-transformers)      │
│  Vector store:    ChromaDB (local, persistent collection)        │
│  Metadata per chunk: source_url, doc_type, chunk_index           │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                         RETRIEVAL                                │
│  Strategy: cosine similarity over ChromaDB collection            │
│  Top-k:    5 chunks per query                                    │
│  Returns:  chunk_text + metadata (source_url, doc_type)          │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                        GENERATION                                │
│  LLM: Claude via Anthropic API                                   │
│  System prompt: cite sources by URL; distinguish official        │
│    guidance from peer opinion; flag when sources conflict        │
│  Input:  user query + top-5 retrieved chunks with metadata       │
│  Output: grounded answer with inline source attribution          │
└──────────────────────────────────────────────────────────────────┘
```

---

## AI Tool Plan

**Milestone 3 — Ingestion and chunking:**

I'll give Claude this planning.md (Documents table + Chunking Strategy section) and ask it to implement two functions in `ingest.py`:
- `fetch_and_save(url, doc_type, out_path)` — fetches HTML with BeautifulSoup or PDF with PyMuPDF, strips boilerplate nav/footer, prepends a metadata header (`SOURCE: <url>\nDOC_TYPE: <type>\n---\n`), and saves as `.txt`.
- `chunk_text(text, chunk_size=450, overlap=75)` — tokenizes with `tiktoken`, slides a window across the text, and returns a list of `{"text": ..., "metadata": ...}` dicts.

I'll verify by inspecting the first 3 chunks of the Cornell and Teamblind documents manually — checking that no chunk starts mid-sentence without context and that the overlap is present.

**Milestone 4 — Embedding and retrieval:**

I'll give Claude the Architecture diagram (Embedding + Vector Store and Retrieval boxes) and ask it to implement `embed_and_store.py` and `retrieve.py`:
- `embed_and_store(chunks)` — initializes a persistent ChromaDB collection named `"internship_guide"`, encodes chunk texts with `all-MiniLM-L6-v2`, and upserts with metadata.
- `retrieve(query, k=5)` — encodes the query with the same model, queries ChromaDB, and returns a list of `{"text": ..., "source_url": ..., "doc_type": ...}` dicts.

I'll verify by running the 5 evaluation questions through `retrieve()` and confirming that at least one returned chunk is from the expected source document.

**Milestone 5 — Generation and interface:**

I'll give Claude the Generation box from the Architecture diagram, the system prompt design note from the AI Tool Plan table, and the 5 evaluation questions + expected answers. I'll ask it to implement:
- `generate_answer(query, chunks)` — calls the Anthropic API with a system prompt instructing the model to cite `source_url` values inline and flag when peer opinion (Teamblind) contradicts official guidance (career center), then returns the response text.
- A simple CLI loop in `main.py` that accepts a user query, calls `retrieve()`, calls `generate_answer()`, and prints the result with sources listed at the bottom.

I'll verify by running all 5 evaluation questions end-to-end and checking whether each answer contains the expected factual content and cites the correct source URL.