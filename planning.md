# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What domain did you choose? Why is this knowledge valuable and hard to find through official channels? -->

**Navigating F-1 student work authorization in the U.S. — Optional Practical Training (OPT),
the 24-month STEM OPT extension, and the H-1B cap-gap transition.**

Official USCIS pages state the regulations but not the things that actually determine
outcomes: real EAD processing times, what triggers an RFE on an I-983, how the 90-day
unemployment clock is counted, or how recent 2025–2026 policy shifts (like the end of
automatic EAD extensions) ripple into the STEM OPT timeline. That practical knowledge is
fragmented across immigration-law forum threads, peer case trackers, and individual
university advising pages, so a student facing a time-sensitive decision has to stitch
together dozens of scattered, often-outdated posts to answer a single question.

---

## Documents

<!-- List your specific sources: URLs, subreddit names, forum threads, or file descriptions.
     Aim for at least 10 sources that together cover different subtopics or perspectives within your domain. -->

All 15 sources below are saved as plain text in `documents/` (provenance header on each file).

| # | Source | Description | URL | Saved file |
|---|--------|-------------|-----|-----------------|
| 1 | VisaJourney forum thread | Peer-reported OPT approval & EAD receipt timelines | https://www.visajourney.com/forums/topic/489465-recent-time-lines-for-getting-opt-approved-and-receiving-ead/ | documents/01_visajourney_opt_ead_timelines.txt |
| 2 | VisaJourney forum thread | Edge case: applying for OPT EAD while AoS is pending | https://www.visajourney.com/forums/topic/626311-f-1visashould-i-apply-for-ead-through-opt-while-aos-is-pending/ | documents/02_visajourney_opt_ead_while_aos.txt |
| 3 | Murthy Law Firm Q&A (Dec 2025) | Whether the Oct 2025 end of automatic EAD extensions hits 180-day STEM OPT | https://www.murthy.com/2025/12/10/does-the-09-oct-2025-dhs-rule-ending-automatic-ead-extensions-affect-the-180-day-stem-opt-automatic-extension/ | documents/03_murthy_q_a_oct2025_ead_rule_stem.txt |
| 4 | Murthy Law Firm Q&A (Jan 2026) | Status of STEM OPT after automatic EAD extensions eliminated | https://www.murthy.com/2026/01/27/i-understand-that-the-rule-granting-automatic-ead-extensions-has-been-eliminated-for-most-categories-but-what-about-stem-opt/ | documents/04_murthy_q_a_jan2026_auto_ead_eliminated.txt |
| 5 | UNC Charlotte ISSO | STEM OPT FAQ (reporting, I-983, validation) | https://isso.charlotte.edu/current-students/employment/f-1-opt-stem-extension/stem-opt-frequently-asked-questions-faqs/ | documents/05_unc_charlotte_stem_opt_faq.txt |
| 6 | Iowa State ISSO | OPT reporting — 90-day unemployment & 10-day reporting | https://isso.dso.iastate.edu/students/f-1-students/optional-practical-training/opt-reporting-requirements | documents/06_iowa_state_opt_reporting.txt |
| 7 | Boston University ISSO | Reporting OPT employer info via SEVP portal | https://www.bu.edu/isso/employment-internships/student-off-campus-work-and-training/optional/employeraddressreport/ | documents/07_bu_opt_employer_reporting.txt |
| 8 | Yale OISS | OPT reporting requirements | https://oiss.yale.edu/employment-taxes/employment-for-international-students/f-1-students/optional-practical-training/opt-reporting-requirements | documents/08_yale_oiss_opt_reporting.txt |
| 9 | Northwestern OISS | While on OPT — obligations & travel | https://www.northwestern.edu/international/international-students/student-employment/while-on-opt-stem-opt1/while-on-opt.html | documents/09_northwestern_while_on_opt.txt |
| 10 | Cornell International Services | Reporting OPT employment | https://international.globallearning.cornell.edu/employment-and-taxes/report-your-opt-employment | documents/10_cornell_report_opt_employment.txt |
| 11 | University of Rochester ISO | F-1 OPT reporting | https://www.rochester.edu/iso/current-students/working/f-1-opt/reporting/ | documents/11_rochester_f1_opt_reporting.txt |
| 12 | UMBC OISS | SEVP Portal help (self-service updates) | https://isss.umbc.edu/international-students-f-1/after-graduation/opt-and-opt-stem-information/sevp-portal/ | documents/12_umbc_sevp_portal_help.txt |
| 13 | UNC Charlotte ISSO | STEM OPT reporting & updates | https://isso.charlotte.edu/employment-internships/stem-opt-reporting-updates/ | documents/13_charlotte_stem_opt_reporting_updates.txt |
| 14 | USCIS (official baseline) | OPT for F-1 students | https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-opt-for-f-1-students | documents/14_uscis_opt_for_f1.txt |
| 15 | USCIS (official baseline) | STEM OPT extension | https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-extension-for-stem-students-stem-opt | documents/15_uscis_stem_opt.txt |

<!-- The full source URL is also stored in each file's header. Manual-collection candidates that
     could not be auto-fetched here (Cloudflare/connection/Reddit blocks): Murthy forum threads,
     Trackitt I-765 forum & tracker, and Reddit r/f1visa / r/h1b / r/immigration — save manually
     as rows 16+. -->

---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunk size:** 800 characters (~180–200 tokens), paragraph-aware greedy packing.

**Overlap:** 150 characters carried from the tail of the previous chunk.

**Reasoning:** The corpus is heterogeneous — short forum posts (a few sentences) mixed
with long FAQ pages (UNC Charlotte ~31K chars). A paragraph-aware packer keeps a whole
forum post or a single FAQ answer together when it fits, and only hard-splits paragraphs
that exceed 800 chars. The 800-char cap is deliberately set under the **256-token limit of
all-MiniLM-L6-v2** so no chunk is silently truncated by the embedder. The 150-char overlap
exists because the most important facts here are numeric rules that span sentence
boundaries — e.g., "90 days of unemployment during initial OPT, plus 60 more during STEM
OPT" — and overlap keeps both halves of such a rule retrievable. Preprocessing strips the
`SOURCE:`/`URL:` header (kept as metadata, not embedded) and drops 1–2 word navigation
lines left over from HTML extraction; chunks under 50 chars are discarded.

**Final chunk count:** 383 chunks across 15 documents (avg 25.5/doc; sizes 66–951 chars).

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding model:** `all-MiniLM-L6-v2` via sentence-transformers — local, free, fast,
384-dim, no API key. Chunk size was sized to its 256-token window.

**Top-k:** 5. Answers here are usually one rule from one source; k=5 gives enough redundancy
to survive a near-miss chunk without flooding the LLM context with off-topic text.

**Production tradeoff reflection:** If cost weren't a constraint I'd weigh a larger
API-hosted model (e.g., OpenAI `text-embedding-3-large` or Voyage `voyage-3`) against
MiniLM on four axes: (1) **context length** — MiniLM truncates at 256 tokens, forcing small
chunks; a 8K-token model could embed a whole FAQ answer as one unit and retrieve it intact.
(2) **domain accuracy** — immigration text is dense with acronyms (EAD, I-983, SEVP, cap-gap)
and exact numbers; a stronger model is less likely to treat "STEM OPT" and "OPT" as
interchangeable. (3) **multilingual** — many F-1 students search in non-English phrasing; a
multilingual model would serve them, MiniLM is English-only. (4) **latency/privacy** — local
MiniLM has zero network latency and keeps potentially sensitive case details on-device,
which an API model trades away. For this project the privacy + zero-cost + good-enough
accuracy of MiniLM wins; at production scale I'd likely move to a hosted model for the
accuracy and context-length gains.

---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | Across post-completion OPT and the STEM OPT extension combined, how many total days of unemployment is an F-1 student allowed? | 150 days total — 90 days during the initial 12-month OPT, plus an additional 60 days once on the 24-month STEM extension. |
| 2 | Within how many days must a student on OPT report a change of address or employer, and where? | Within 10 days of the change, via the SEVP Portal and/or to their ISSO. |
| 3 | If a student files the STEM OPT extension on time before their OPT EAD expires, how long can they keep working while USCIS processes it? | Up to 180 days (or until USCIS issues a decision) — status and work authorization are automatically extended for a timely-filed request. |
| 4 | Can a STEM OPT student satisfy the employment requirement through self-employment or an unpaid internship? | No — self-employment (being both employer and employee on Form I-983) and unpaid internships/volunteer work are not eligible employment for STEM OPT. |
| 5 | Is it safe to travel outside the U.S. during the 180-day pending period after the 12-month OPT EAD has already expired? | Not recommended — guidance is mixed and re-entry is at CBP discretion; ISSOs conservatively advise against travel during that window due to risk of being denied re-entry. |

---

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. **Noisy forum documents dilute retrieval.** The VisaJourney threads carry user signature
   blocks and unrelated cross-talk (green-card/naturalization timelines) mixed into the same
   page as the OPT content. If preprocessing doesn't strip that, a high-value sentence gets
   averaged into an off-topic chunk embedding and won't be retrieved. *(This risk materialized —
   see the README Failure Case Analysis.)*

2. **Rule conflation across OPT vs. STEM OPT.** The two regimes share vocabulary (EAD, I-765,
   unemployment days, reporting) but have different numbers (90 vs. 150 days, 12 vs. 24 months).
   A small embedding model can retrieve a chunk about the wrong regime, and the LLM may then
   state a number that's correct for OPT but wrong for STEM OPT. Mitigation: top-k = 5 for
   redundancy, low temperature, and a grounding prompt that forces citation so errors are
   traceable to a source.

---

## Architecture

<!-- Draw a diagram of your pipeline showing the five stages. -->

```
┌──────────────────┐   ┌──────────────┐   ┌───────────────────────┐
│ 1. INGESTION     │   │ 2. CHUNKING  │   │ 3. EMBEDDING + STORE  │
│ documents/*.txt  │──▶│ ingest.py    │──▶│ embed.py              │
│ (15 saved files, │   │ paragraph-   │   │ all-MiniLM-L6-v2      │
│  curl + stdlib   │   │ aware 800ch  │   │ (sentence-transformers│
│  HTML→text)      │   │ /150 overlap │   │  → ChromaDB, cosine)  │
└──────────────────┘   └──────────────┘   └───────────┬───────────┘
                              │                        │
                       chunks.jsonl              chroma_db/ (persistent)
                                                        │
                    ┌───────────────────┐   ┌───────────▼───────────┐
                    │ 5. GENERATION     │   │ 4. RETRIEVAL          │
                    │ generate.py       │◀──│ embed.retrieve()      │
                    │ Groq llama-3.3-70b│   │ top-k=5, cosine,      │
                    │ grounded + cites  │   │ 0.25 similarity floor │
                    └───────────────────┘   └───────────────────────┘
```

---

## AI Tool Plan

<!-- For each part of the pipeline: which tool, what input, expected output, how to verify. -->

**Milestone 3 — Ingestion and chunking:** Use **Claude (Claude Code)**. Input: the Chunking
Strategy section above (800-char paragraph-aware chunks, 150 overlap, MiniLM token limit) plus
the saved files in `documents/` and their `SOURCE:`/`URL:` header format. Expect: `ingest.py`
with `load_documents()` (header → metadata) and `chunk_text()`, writing `chunks.jsonl`. Verify
by checking the reported chunk count and min/avg/max chunk sizes, and by eyeballing the
smallest chunks for junk (this caught a 1-char chunk → added a 50-char floor).

**Milestone 4 — Embedding and retrieval:** Use **Claude**. Input: the Retrieval Approach section
(all-MiniLM-L6-v2, top-k 5, cosine) and `chunks.jsonl`. Expect: `embed.py` that embeds chunks
into a persistent ChromaDB collection and exposes `retrieve(query, k)`. Verify by running the
5 evaluation questions as smoke queries and confirming an answer-bearing chunk appears in the
top-k for each (this surfaced the timeline-thread retrieval miss).

**Milestone 5 — Generation and interface:** Use **Claude**. Input: the requirement that answers
stay grounded in retrieved chunks with source attribution, plus `embed.retrieve()`. Expect:
`generate.py` with a strict grounding system prompt, a numbered SOURCES block, a similarity
floor, and a CLI/REPL interface. Verify by (a) confirming correct cited answers on in-corpus
questions and (b) confirming the verbatim refusal on an out-of-corpus question.



Questions For Video Demo:
1- What happens if I'm unemployed more than 90 days?
2- does my employer need E-Verify?
3- how often do I report on STEM OPT?
4- Is it safe to travel during the 180-day pending period after my OPT EAD expired?
5- According o students'forum experiences, how long did the OPT EAD take after filing?