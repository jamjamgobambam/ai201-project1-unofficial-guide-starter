# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Domain

<!-- What topic or category of knowledge does your system cover?
     Why is this knowledge valuable, and why is it hard to find through official channels?
     Example: "Student reviews of CS professors at [university] — useful because official
     course descriptions don't reflect teaching style, exam difficulty, or workload." -->

**Navigating F-1 student work authorization in the U.S. — Optional Practical Training (OPT),
the 24-month STEM OPT extension, and the H-1B cap-gap transition.**

Official USCIS pages state the regulations but not the things that actually determine
outcomes: real EAD processing times, what triggers an RFE on an I-983, how the 90-day
unemployment clock is counted, or how recent 2025–2026 policy shifts (like the end of
automatic EAD extensions) ripple into the STEM OPT timeline. That practical knowledge is
fragmented across immigration-law forum threads, peer case trackers, and individual
university advising pages, so a student facing a time-sensitive decision has to stitch
together dozens of scattered, often-outdated posts to answer a single question — exactly
the kind of dispersed, high-stakes knowledge a retrieval system is built to consolidate.

---

## Document Sources

<!-- List every source you collected documents from.
     Be specific: include URLs, subreddit names, forum thread titles, or file names.
     Aim for variety — sources that together cover different subtopics or perspectives. -->

All 15 sources below were downloaded and saved as plain-text files in [documents/](documents/),
each with a `SOURCE:`/`URL:` provenance header for source attribution at generation time.

| # | Source | Type | URL | Saved file |
|---|--------|------|-----|-----------|
| 1 | VisaJourney — "Recent time lines for getting OPT approved and receiving EAD" | Forum thread (peer timelines) | https://www.visajourney.com/forums/topic/489465-recent-time-lines-for-getting-opt-approved-and-receiving-ead/ | documents/01_visajourney_opt_ead_timelines.txt |
| 2 | VisaJourney — "Should I apply for EAD through OPT while AoS is pending?" | Forum thread (edge case) | https://www.visajourney.com/forums/topic/626311-f-1visashould-i-apply-for-ead-through-opt-while-aos-is-pending/ | documents/02_visajourney_opt_ead_while_aos.txt |
| 3 | Murthy Law Firm Q&A — "Does the Oct 2025 DHS rule ending automatic EAD extensions affect the 180-day STEM OPT extension?" | Attorney news/Q&A (2025 policy) | https://www.murthy.com/2025/12/10/does-the-09-oct-2025-dhs-rule-ending-automatic-ead-extensions-affect-the-180-day-stem-opt-automatic-extension/ | documents/03_murthy_q_a_oct2025_ead_rule_stem.txt |
| 4 | Murthy Law Firm Q&A — "Automatic EAD extensions eliminated — what about STEM OPT?" | Attorney news/Q&A (2026 policy) | https://www.murthy.com/2026/01/27/i-understand-that-the-rule-granting-automatic-ead-extensions-has-been-eliminated-for-most-categories-but-what-about-stem-opt/ | documents/04_murthy_q_a_jan2026_auto_ead_eliminated.txt |
| 5 | UNC Charlotte ISSO — STEM OPT FAQ | University advising FAQ | https://isso.charlotte.edu/current-students/employment/f-1-opt-stem-extension/stem-opt-frequently-asked-questions-faqs/ | documents/05_unc_charlotte_stem_opt_faq.txt |
| 6 | Iowa State ISSO — OPT Reporting Requirements (90-day rule, 10-day reporting) | University advising page | https://isso.dso.iastate.edu/students/f-1-students/optional-practical-training/opt-reporting-requirements | documents/06_iowa_state_opt_reporting.txt |
| 7 | Boston University ISSO — Reporting OPT Employer Information (SEVP portal) | University advising page | https://www.bu.edu/isso/employment-internships/student-off-campus-work-and-training/optional/employeraddressreport/ | documents/07_bu_opt_employer_reporting.txt |
| 8 | Yale OISS — OPT Reporting Requirements | University advising page | https://oiss.yale.edu/employment-taxes/employment-for-international-students/f-1-students/optional-practical-training/opt-reporting-requirements | documents/08_yale_oiss_opt_reporting.txt |
| 9 | Northwestern OISS — While on OPT | University advising page | https://www.northwestern.edu/international/international-students/student-employment/while-on-opt-stem-opt1/while-on-opt.html | documents/09_northwestern_while_on_opt.txt |
| 10 | Cornell International Services — Report your OPT employment | University advising page | https://international.globallearning.cornell.edu/employment-and-taxes/report-your-opt-employment | documents/10_cornell_report_opt_employment.txt |
| 11 | University of Rochester ISO — F-1 OPT reporting | University advising page | https://www.rochester.edu/iso/current-students/working/f-1-opt/reporting/ | documents/11_rochester_f1_opt_reporting.txt |
| 12 | UMBC OISS — SEVP Portal help | University advising page | https://isss.umbc.edu/international-students-f-1/after-graduation/opt-and-opt-stem-information/sevp-portal/ | documents/12_umbc_sevp_portal_help.txt |
| 13 | UNC Charlotte ISSO — STEM OPT reporting & updates | University advising page | https://isso.charlotte.edu/employment-internships/stem-opt-reporting-updates/ | documents/13_charlotte_stem_opt_reporting_updates.txt |
| 14 | USCIS — OPT for F-1 students (official baseline) | Government reference | https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-opt-for-f-1-students | documents/14_uscis_opt_for_f1.txt |
| 15 | USCIS — STEM OPT extension (official baseline) | Government reference | https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-extension-for-stem-students-stem-opt | documents/15_uscis_stem_opt.txt |

<!-- Could not be auto-downloaded from this environment (kept as manual-collection candidates):
     - Murthy Law Firm Forum threads (forum.murthy.com) — Cloudflare-blocked to scripted fetches
       e.g. /topic/61284-opt-stem-extension-rfe/, /topic/90049-stem-opt-extension-question/
     - Trackitt I-765 forum & case tracker (trackitt.com) — connection refused to scripted fetches
     - Reddit r/f1visa, r/h1b, r/immigration — richest lived experiences; Reddit blocks automated fetching.
     Save any of these manually in a browser into documents/ and append as rows 16+. -->

The two USCIS pages (14–15) are included as the *official baseline* — the regression target
the unofficial sources are measured against, not the primary value of the corpus.


---

## Chunking Strategy

<!-- Describe your chunking approach with enough specificity that someone else could reproduce it.
     Include:
     - Chunk size (characters or tokens) and why that size fits your documents
     - Overlap size and why (or why not) you used overlap
     - Any preprocessing you did before chunking (e.g., stripping HTML, removing headers)
     - What your final chunk count was across all documents -->

**Chunk size:** 800 characters (~180–200 tokens), produced by paragraph-aware greedy packing
in [ingest.py](ingest.py) — whole forum posts / FAQ answers are kept together when they fit,
and only paragraphs longer than 800 chars are hard-split.

**Overlap:** 150 characters carried from the tail of the previous chunk.

**Why these choices fit your documents:** The corpus mixes very short forum posts with long
FAQ pages, so a fixed naive split would either fragment short posts or bury answers. The
800-char cap sits under the **256-token limit of all-MiniLM-L6-v2**, guaranteeing no chunk is
truncated by the embedder. Overlap matters because the highest-value facts are numeric rules
that straddle sentence boundaries (e.g., "90 days unemployment on OPT + 60 more on STEM =
150 total"); 150-char overlap keeps both halves retrievable. Preprocessing strips the
`SOURCE:`/`URL:` header (retained as metadata, not embedded), drops 1–2 word leftover
navigation lines, and discards chunks under 50 chars.

**Final chunk count:** **383 chunks** across 15 documents (avg 25.5/doc; chunk sizes 66–951 chars).

### Sample chunks

Five chunks taken verbatim from [chunks.jsonl](chunks.jsonl), labeled with their source document
and chunk index. They span the corpus's source types — peer forum, university FAQ/reporting page,
and the USCIS baseline — so the variety the chunker has to handle is visible.

**1 — `01_visajourney_opt_ead_timelines.txt`, chunk 002** (VisaJourney forum — OPT approval & EAD timelines)
> packet to USCIS in Lewisville, TX via Fed Express. What has been the recent experiences regarding
> days, weeks, months, etc., before EAD is received. I understand that the first 12 months of OPT is
> pretty automatically approved, and the 90 day figure is routinely thrown around as a timeline; but
> what are the actual recent experiences for days before receiving EAD regarding the OPT program?
> […] 10 YEAR GREEN CARD PROCESS — July 22, 2017 ROC packet sent to Vermont. […]

*(This is the polluted chunk from the Failure Case Analysis below — the OPT question is averaged
together with another user's green-card signature, which is exactly why it underranks.)*

**2 — `05_unc_charlotte_stem_opt_faq.txt`, chunk 016** (UNC Charlotte ISSO — STEM OPT FAQ)
> …USCIS has received your STEM OPT I-765 application before your 12 Month OPT EAD end date. In visa
> language, such a petition has been "timely filed". Though it may feel strange to work on an expired
> 12 month OPT EAD, this is one of the nice features of a pending, "timely filed" USCIS request for
> STEM OPT students: your legal F-1 status and work authorization in the US are automatically extended
> by up to 180 days or until you receive a decision from USCIS regarding your request.

**3 — `06_iowa_state_opt_reporting.txt`, chunk 002** (Iowa State ISSO — OPT reporting requirements)
> …Reaching 90 Days of Unemployment — Students must not exceed 90 days of unemployment during
> post-completion OPT. Students must begin employment, not simply sign a contract, prior to reaching
> 90 days of unemployment and report it in the SEVP Portal within 10 days of employment start date.

**4 — `09_northwestern_while_on_opt.txt`, chunk 010** (Northwestern OISS — While on OPT)
> …What counts as "employment" while I am on OPT? Employment must be: a job that is directly related to
> the student's major area of study […]; at least 20 hours per week; if work is less than full-time, it
> counts toward a student's 90 days of unemployment. Each job should be marked as "full-time" (at least
> 20 hours per week or more) or "part-time" (less than 20 hours per week). […] paid or unpaid.

**5 — `15_uscis_stem_opt.txt`, chunk 006** (USCIS — STEM OPT extension [official baseline])
> …Eligibility for the STEM OPT Extension — To qualify for the 24-month extension, you must: Have been
> granted OPT and currently be in a valid period of post-completion OPT; Have earned a bachelor's,
> master's, or doctoral degree from a school that is accredited by a U.S. Department of
> Education-recognized accrediting agency and is certified by the Student and Exchange Visitor Program
> (SEVP) at the time you submit your STEM OPT extension application.

---

## Embedding Model

<!-- Name the embedding model you used and explain your choice.
     Then answer: if you were deploying this system for real users and cost wasn't a constraint,
     what tradeoffs would you weigh in choosing a different model?
     Consider: context length limits, multilingual support, accuracy on domain-specific text,
     latency, and local vs. API-hosted. -->

**Model used:** `all-MiniLM-L6-v2` via sentence-transformers (384-dim), stored in a persistent
ChromaDB collection using cosine distance. Embeddings are L2-normalized at both index and
query time. Retrieval is top-k = 5. Chosen because it's local, free, fast, and needs no API
key — and its 256-token window directly drove the 800-char chunk size.

**Production tradeoff reflection:** For a real deployment I'd weigh a hosted model (e.g.,
OpenAI `text-embedding-3-large` or Voyage `voyage-3`) against MiniLM on five axes:
(1) **cost** — MiniLM is free to run locally with no per-call charge, whereas a hosted model
bills per token at both index *and* query time; for a high-traffic student tool those query-time
costs recur forever, so the accuracy gain has to clearly justify the ongoing spend. (2) **context
length** — MiniLM truncates at 256 tokens, forcing small chunks; an 8K-token model could embed a
whole FAQ answer as one retrievable unit. (3) **domain accuracy** — this text is dense with
acronyms (EAD, I-983, SEVP, cap-gap) and exact numbers, where a stronger model is less likely to
conflate "OPT" with "STEM OPT." (4) **multilingual** — many F-1 students phrase questions in
non-English; MiniLM is English-only, a multilingual model would serve them. (5) **latency &
local vs. API** — local MiniLM has zero network latency and keeps potentially sensitive case
details on-device, while an API model adds a round-trip per query and sends that data off-device.
For this
project MiniLM's privacy + zero cost + good-enough accuracy win; at production scale I'd move
to a hosted model for the accuracy and context-length gains.

### Retrieval tests

Three retrieval-only tests run through `retrieve()` in [embed.py](embed.py) (top-k = 5, cosine
similarity). Each shows the query, the number of chunks returned, and the top returned chunks by
source document with their similarity scores. Reproduce with:
`python embed.py --query "<your question>"`.

**Test 1 — "How many total days of unemployment am I allowed on OPT and STEM OPT?"** — top-k returned: 5

| Rank | Similarity | Source document |
|------|-----------|-----------------|
| 1 | 0.799 | 10_cornell_report_opt_employment.txt |
| 2 | 0.774 | 15_uscis_stem_opt.txt |
| 3 | 0.758 | 15_uscis_stem_opt.txt |
| 4 | 0.755 | 09_northwestern_while_on_opt.txt |
| 5 | 0.744 | 07_bu_opt_employer_reporting.txt |

*Why these chunks are relevant:* The question asks for a single combined number, and the top hits
are precisely the chunks that state the two halves of it — the Cornell and Northwestern pages
explain the 90-day unemployment limit during post-completion OPT, and the two USCIS STEM chunks
add the extra 60 days available during the STEM extension (90 + 60 = 150). The shared vocabulary
("unemployment," "days," "OPT," "STEM") between the query and these chunks is exactly what drives
the high (~0.74–0.80) cosine scores, and together they contain everything needed to answer.

**Test 2 — "How many days do I have to report a change of employer and where?"** — top-k returned: 5

| Rank | Similarity | Source document |
|------|-----------|-----------------|
| 1 | 0.609 | 09_northwestern_while_on_opt.txt |
| 2 | 0.578 | 10_cornell_report_opt_employment.txt |
| 3 | 0.551 | 07_bu_opt_employer_reporting.txt |
| 4 | 0.547 | 10_cornell_report_opt_employment.txt |
| 5 | 0.544 | 13_charlotte_stem_opt_reporting_updates.txt |

*Why these chunks are relevant:* The query has two parts — *how many days* and *where* — and the
returned chunks cover both. The Northwestern, Cornell, and BU advising pages are the ones that
describe the reporting obligation directly (report a change of employer within **10 days** via the
**SEVP Portal**), and the UNC Charlotte STEM reporting page covers the same duty for STEM OPT. They
rank top-5 because they share the query's reporting vocabulary ("report," "employer," "change,"
"days"). The scores are lower here (~0.54–0.61) than in Test 1 because that obligation is phrased
many different ways across the university pages, so the query matches several pages moderately
rather than one page strongly — the chunks are still on-topic and contain the answer.

**Test 3 — "How long can I keep working while my STEM OPT extension is pending?"** — top-k returned: 5

| Rank | Similarity | Source document |
|------|-----------|-----------------|
| 1 | 0.801 | 10_cornell_report_opt_employment.txt |
| 2 | 0.759 | 15_uscis_stem_opt.txt |
| 3 | 0.725 | 15_uscis_stem_opt.txt |
| 4 | 0.723 | 14_uscis_opt_for_f1.txt |
| 5 | 0.717 | 15_uscis_stem_opt.txt |

All three return the full top-5 and surface the document(s) that actually contain the answer in
the top ranks.

---

## Grounded Generation

<!-- Explain how your system enforces grounding — how does it prevent the LLM from answering
     beyond the retrieved documents?
     Describe both your system prompt (what instruction you gave the model) and any structural
     choices (e.g., how you formatted the context, whether you filtered low-relevance chunks).
     Do not just say "I told it to use the documents" — show the actual instruction or explain
     the mechanism. -->

**System prompt grounding instruction:** The Groq model (`llama-3.3-70b-versatile`,
temperature 0.1) is given a system prompt in [generate.py](generate.py) that instructs it to
answer **only** from the numbered SOURCES in the user message, to cite the source number
after each claim, and — critically — if the sources don't contain the answer, to reply
*verbatim*: "I don't have enough information in the provided sources to answer that," with an
explicit "Do not guess." It also tells the model to remind readers to confirm with their DSO.

Grounding is enforced by **three mechanisms, not just the prompt:** (1) a cosine-similarity
floor of 0.25 drops off-topic chunks before they reach the model; (2) context is formatted as
an explicit numbered `SOURCES:` block (`[n] <source> / URL / text`) so citation is structural,
not freeform; (3) the refusal instruction handles the case where chunks pass the floor but
still don't contain the answer. Verified: asking about H-1B lottery fees (out of corpus)
returns the refusal even though five chunks cleared the floor — the prompt, not the threshold,
caught it.

**How source attribution is surfaced in the response:** Inline `[n]` citations in the answer
map to a "Sources used" list printed after every response, showing each source's name,
similarity score, and full URL — so a reader can click straight through to the original
forum thread or advising page.

### Example system responses (verbatim output)

These are real, unedited outputs from `answer()` in [generate.py](generate.py). The inline `[n]`
citations in the answer text map one-to-one to the numbered "Sources used" list, so the source
attribution is visible directly in the output.

**Example 1 (in scope) — "How many total days of unemployment am I allowed across OPT and STEM OPT?"**
```
You are allowed a total of 150 days of unemployment across OPT and STEM OPT [2][3][4][5].
This includes up to 90 days during the initial post-completion OPT and an additional 60 days
during the 24-month STEM OPT extension [2][3][5]. Remember to confirm with your school's
international student office (DSO) for specific guidance on your situation.

Sources used:
  [1] (0.79) Cornell International Services — Report your OPT employment
  [2] (0.77) USCIS — STEM OPT extension [official baseline]
  [3] (0.75) Northwestern OISS — While on OPT
  [4] (0.75) USCIS — STEM OPT extension [official baseline]
  [5] (0.75) Boston University ISSO — Reporting OPT employer information (SEVP portal)
```

**Example 2 (in scope) — "How many days do I have to report a change of employer, and where do I report it?"**
```
You have 10 days to report a change of employer [1][2][3]. You must report this change in the
SEVP Portal [1][4] or through the ISSO Portal [3], and also update your employer information in
the SEVP Portal [4]. Remember to confirm with your school's international student office (DSO)
for specific guidance.

Sources used:
  [1] (0.57) Northwestern OISS — While on OPT
  [2] (0.56) Cornell International Services — Report your OPT employment
  [3] (0.53) UNC Charlotte ISSO — STEM OPT reporting & updates
  [4] (0.53) Boston University ISSO — Reporting OPT employer information (SEVP portal)
  [5] (0.53) Cornell International Services — Report your OPT employment
```

**Example 3 (out of scope — refusal) — "How much does the H-1B lottery registration fee cost and when does registration open?"**
```
I don't have enough information in the provided sources to answer that.
```
The corpus is about F-1 OPT/STEM OPT work authorization, not H-1B lottery mechanics, so the
system refuses instead of guessing. Notably, the five retrieved chunks scored 0.31–0.39 — all
*above* the 0.25 similarity floor — so the floor did **not** filter them out; the grounding
**prompt** caught it, because none of those OPT-reporting chunks actually contain an H-1B fee or
registration date. This is the refusal mechanism working as designed when low-relevance chunks
slip past the threshold.

---

## Query Interface

The system ships with a Gradio web UI in [app.py](app.py) (`python app.py`, then open the local
URL it prints). It calls `answer()` from [generate.py](generate.py) on each submission.

**Input field**
- **"Enter your question here"** — a single free-text box for the user's natural-language question
  (e.g., *"How many days of unemployment do I get on OPT?"*). Submitting is triggered either by the
  **"Ask"** button or by pressing Enter in the box.

**Output fields**
- **"Answer"** (8-line box) — the grounded, generated answer text, including the inline `[n]`
  citation markers that point into the sources list below.
- **"Retrieved From"** (4-line box) — the list of sources the answer was drawn from, one per line,
  each showing its citation number, similarity score, source name, and URL.

### Sample interaction transcript

A complete query/response captured from the running app:

```
┌─ Enter your question here ─────────────────────────────────────────────────┐
│ How many total days of unemployment am I allowed across OPT and STEM OPT?   │
└─────────────────────────────────────────────────────────────────────────────┘
                                  [ Ask ]

┌─ Answer ────────────────────────────────────────────────────────────────────┐
│ You are allowed a total of 150 days of unemployment across OPT and STEM OPT   │
│ [2][3][4][5]. This includes up to 90 days during the initial post-completion  │
│ OPT and an additional 60 days during the 24-month STEM OPT extension [2][3]   │
│ [5]. Remember to confirm with your school's international student office (DSO) │
│ for specific guidance on your situation.                                      │
└───────────────────────────────────────────────────────────────────────────────┘

┌─ Retrieved From ──────────────────────────────────────────────────────────────┐
│ . [1] (0.79) Cornell International Services — Report your OPT employment        │
│        https://international.globallearning.cornell.edu/employment-and-taxes/…  │
│ . [2] (0.77) USCIS — STEM OPT extension [official baseline]                     │
│        https://www.uscis.gov/working-in-the-united-states/students-and-…/stem-opt │
│ . [3] (0.75) Northwestern OISS — While on OPT                                   │
│        https://www.northwestern.edu/international/…/while-on-opt.html            │
│ . [4] (0.75) USCIS — STEM OPT extension [official baseline]                     │
│        https://www.uscis.gov/working-in-the-united-states/students-and-…/stem-opt │
│ . [5] (0.75) Boston University ISSO — Reporting OPT employer information        │
│        https://www.bu.edu/isso/…/employeraddressreport/                         │
└───────────────────────────────────────────────────────────────────────────────┘
```

The `[n]` markers in the **Answer** box map directly to the numbered lines in **Retrieved From**,
so a user can trace every claim back to its original advising page or government source.

---

## Evaluation Report

<!-- Run your 5 test questions from planning.md through your system and record the results.
     Be honest — a partially accurate or inaccurate result that you explain well is more
     valuable than a suspiciously perfect result. -->

All five questions were run live through `answer()` in [generate.py](generate.py); the "System
actual response" column quotes the real output (trimmed), and "Cited sources" lists the actual
`[n]` sources returned for that answer.

| # | Question | Expected correct answer | System actual response (verbatim, trimmed) | Cited sources | Accuracy |
|---|----------|-----------------|------------------------------|---------------|----------|
| 1 | Total unemployment days across OPT + STEM OPT? | 150 days (90 on OPT + 60 on STEM OPT) | "You are allowed a total of **150 days** of unemployment across OPT and STEM OPT [2][3][4][5]. This includes up to 90 days during the initial post-completion OPT and an additional 60 days during the 24-month STEM OPT extension…" | Cornell, USCIS, Northwestern, BU | **Accurate** |
| 2 | Days to report an address/employer change, and where? | Within 10 days, via the SEVP Portal | "You have **10 days** to report a change of address or employer [2][5]. You report these changes in the **SEVP Portal**… If the SEVP Portal does not allow you to report the changes, you may need to use the Address Reporting form or F-1 OPT reporting form for your university [1]." | Rochester, Northwestern, USCIS, UNC Charlotte, UMBC | **Accurate** |
| 3 | How long can I work while a timely-filed STEM extension is pending? | Up to 180 days (or until USCIS decides) | "If your STEM OPT I-765 application is timely filed, your legal F-1 status and work authorization… are automatically extended by **up to 180 days or until you receive a decision from USCIS** [3]." | Cornell, USCIS, UNC Charlotte | **Accurate** |
| 4 | Self-employment or unpaid internship OK for STEM OPT? | No | "**No**, you cannot do self-employment or unpaid internships on STEM OPT. Unpaid internships, employment, and volunteer work are not eligible… and self-employment is also not allowed because you cannot represent yourself as both employer and employee on the I-983 form [1]." | UNC Charlotte, USCIS | **Accurate** |
| 5 | Safe to travel during the 180-day pending period after the OPT EAD expired? | Not recommended; CBP/airline discretion, re-entry not guaranteed | "It is **not entirely safe** to travel… there is a risk of being denied re-entry [1][2]. The ISSO cannot quantify this risk, and CBP (and airlines) have discretion [2]… even with these documents, re-entry is not guaranteed." | UNC Charlotte (×2), VisaJourney, USCIS, Murthy | **Accurate** |

**Retrieval quality:** Relevant (5/5) — every question retrieved at least one chunk containing the answer.  
**Response accuracy:** Accurate (5/5) on these rule-based questions — all answers matched the expected facts, cited real sources, and added the DSO-confirmation reminder, with no hallucinated rules. (See the Failure Case Analysis for a sixth, *lived-experience* question where the system is genuinely weaker.)

> Note on honesty: all 5 core questions pass, but that is partly because they target
> *rule-based* facts that appear near-verbatim in the university/USCIS pages. The system is
> notably weaker on *lived-experience* questions that depend on the forum threads — see the
> Failure Case Analysis below, which is a real failure I found while testing, not a contrived one.

---

## Failure Case Analysis

<!-- Identify at least one question where retrieval or generation did not work as expected.
     Write a specific explanation of *why* it failed, tied to a part of the pipeline.

     "The answer was wrong" is not an explanation.

     "The relevant information was split across a chunk boundary, so retrieval returned
     only half the context — the model didn't have enough to answer correctly" is an explanation.

     "The embedding model treated the professor's nickname as out-of-vocabulary and returned
     results from an unrelated review" is an explanation. -->

**Question that failed:** *"According to other students' actual experiences on the forums, how
many weeks or months did it take to receive the OPT EAD after filing?"*

**What the system returned:** A grounded but **incomplete** answer — "around 2 months" — sourced
entirely from the VisaJourney *AoS* thread (`02_visajourney_opt_ead_while_aos.txt`). The corpus
actually contains a **dedicated** thread for exactly this question
(`01_visajourney_opt_ead_timelines.txt`, titled "Recent time lines for getting OPT approved and
receiving EAD"), which states the range is *"20 days to over 90 days."* That more representative
data point was never retrieved — file 01 did not appear anywhere in the top 10 results.

**Root cause (tied to the chunking/preprocessing stage):** The answer sentence in file 01 lives
in chunk 16, but that chunk is **polluted with unrelated forum-signature boilerplate** — other
users' green-card/naturalization timelines ("10 YEAR GREEN CARD PROCESS", "ROC packet sent to
Vermont", "Country: Ukraine", "~11 months… to green card"). Those signatures dominate the chunk's
text, so its embedding centroid sits in "green card / naturalization" semantic space rather than
"OPT EAD timeline" space. When the query is embedded, this chunk scores too low to be retrieved,
even though it literally contains the best answer. The failure is not the embedding model or the
LLM — it is that **preprocessing left forum signature/cross-talk noise in the chunk**, diluting a
single high-value sentence.

**What you would change to fix it:** (1) Strip forum signatures and quoted cross-talk during
ingestion — for VisaJourney/IPS forums, extract only the post-body containers
(`cPost_contentWrap`) and discard signature blocks, rather than taking all visible text. (2) Use
smaller or sentence-aware chunks so a single data sentence ("20 days to over 90 days") isn't
averaged together with 700 chars of unrelated metadata. (3) Re-embed and re-run this question to
confirm file 01 now ranks in the top 5. This is a preprocessing fix, not a retrieval-parameter
tweak — raising top-k alone would not surface a chunk whose embedding is in the wrong region.

---

## Spec Reflection

<!-- Reflect on how planning.md shaped your implementation.
     Answer both questions with at least 2–3 sentences each. -->

**One way the spec helped you during implementation:** Filling out the Retrieval Approach
section *before* coding forced me to commit to all-MiniLM-L6-v2 first, and its 256-token limit
then dictated the 800-character chunk size — so chunking and embedding were consistent by
design instead of by accident. The five evaluation questions I wrote in planning.md also became
the literal smoke tests baked into `embed.py` (`SMOKE_QUERIES`), so the pipeline was built
toward testable targets from the start rather than being evaluated as an afterthought.

**One way your implementation diverged from the spec, and why:** My planning Documents list
included Murthy Law Firm *forum* threads and the Trackitt I-765 forum/tracker, but those turned
out to be Cloudflare-blocked (403) and connection-refused to automated fetching, and Reddit
blocks scraping entirely. The corpus I actually built substituted additional university ISSO
advising pages and the two USCIS baseline pages instead. The divergence happened because a
source's *accessibility* only became clear at ingestion time, not at planning time — a reminder
that "I can find it in a browser" is not the same as "I can ingest it programmatically."

---

## AI Usage

<!-- Describe at least 2 specific instances where you used an AI tool during this project.
     For each: what did you give the AI as input, what did it produce, and what did you
     change, override, or direct differently? -->

**Instance 1 — Domain selection and source collection**

- *What I gave the AI:* The assignment's definition of a "domain" and a request to propose one
  and gather at least 10 specific, real source URLs.
- *What it produced:* A choice of F-1/OPT visa navigation, plus a list of VisaJourney threads,
  Murthy forum/Q&A pages, Trackitt, and university ISSO pages, each with a real URL.
- *What I changed or overrode:* I rejected including Reddit threads with invented permalinks —
  Reddit can't be fetched, so rather than fabricate links the AI flagged them as manual-only
  candidates. I also had it verify each URL actually resolved before committing it to the list.

**Instance 2 — Chunking implementation**

- *What I gave the AI:* My Chunking Strategy spec (800-char paragraph-aware chunks, 150 overlap,
  tied to the MiniLM token limit).
- *What it produced:* `ingest.py` with a paragraph-aware greedy packer plus a hard-split for
  oversized paragraphs, writing `chunks.jsonl`.
- *What I changed or overrode:* The first run produced a 1-character junk chunk, so I directed
  adding a 50-char minimum-length filter (383 chunks instead of 386). I also caught that the
  HTML-to-text step left forum signature boilerplate in the chunks — which later became my
  documented failure case rather than something I let slide.
