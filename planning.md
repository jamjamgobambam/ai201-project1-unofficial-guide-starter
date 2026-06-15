# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What domain did you choose? Why is this knowledge valuable and hard to find through official channels? -->
Unofficial guide to UMSL Computer Science courses and professors. This knowledge is valuable because official course pages do not tell students what classes feel like in practice: workload, grading style, exam difficulty, feedback quality, or whether students recommend a professor. Student reviews help answer those practical questions, but the information is scattered across separate review pages.

---

## Documents

<!-- List your specific sources: URLs, subreddit names, forum threads, or file descriptions.
     Aim for at least 10 sources that together cover different subtopics or perspectives within your domain. -->

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Rate My Professors: Mark Hauschild | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/1927206 |
| 2 | Rate My Professors: Uday Chakraborty | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/1624566 |
| 3 | Rate My Professors: Robert Lovelace | Student reviews for UMSL computing / information systems courses. | https://www.ratemyprofessors.com/professor/816902 |
| 4 | Rate My Professors: Henry Kang | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/517905 |
| 5 | Rate My Professors: Wenjie He | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/2531472 |
| 6 | Rate My Professors: Sanjiv Bhatia | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/599642 |
| 7 | Rate My Professors: Steve Riegerix | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/2276329 |
| 8 | Rate My Professors: Badri Adhikari | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/2591608 |
| 9 | Rate My Professors: Ankit Chaudhary | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/2532113 |
| 10 | Rate My Professors: Sharlee Climer | Student reviews for a UMSL Computer Science professor. | https://www.ratemyprofessors.com/professor/2919937 |
| 11 | Reddit: Computer science dept is so bad.. | Student discussion about UMSL CS department quality, professor turnover, course difficulty, and student frustration. | https://www.reddit.com/r/UMSL/comments/1798ldx/computer_science_dept_is_so_bad/ |
| 12 | Reddit: How is the Computer Science Department? | Student discussion about the UMSL CS program, career preparation, web development classes, tools, and advice for incoming students. | https://www.reddit.com/r/UMSL/comments/13b6t1k/how_is_the_computer_science_department/ |
| 13 | Reddit: Computer Science students... how do you feel about the program? | Student discussion about UMSL CS professors, program quality, available tools, and student support. | https://www.reddit.com/r/UMSL/comments/c7jvwn/computer_science_students_how_do_you_feel_about/ |
| 14 | Reddit: Admitted to UMSL for MS IN CS | Student discussion about UMSL CS professors, jobs, studies, graduate school, and commuter-campus experience. | https://www.reddit.com/r/UMSL/comments/twxfkf/admitted_to_umsl_for_ms_in_cs/ |


---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunk size:** 300–600 words

**Overlap:** 50 words when a long source needs to be split

**Reasoning:**  
The documents are mostly short student reviews, so each review should stay together when possible. Each chunk should include the professor name, source, and review text so it makes sense on its own. If chunks are too small, retrieval may return fragments without enough context. If chunks are too large, one chunk may mix too many reviews or topics and make retrieval less precise.

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding model:** `all-MiniLM-L6-v2` through `sentence-transformers`

**Top-k:** 5

**Production tradeoff reflection:**  
For this project, `all-MiniLM-L6-v2` is a good starting point because it runs locally, is fast, and does not require a paid embedding API. In production, I would compare embedding models based on retrieval accuracy, latency, cost, context length, and how well they handle informal student language, professor names, course numbers, and short opinion-based text.

---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | Which professor reviews mention helpful feedback or clear guidance? | The system should identify professor review chunks that mention feedback, guidance, clear explanations, or helpfulness, and cite the source document. |
| 2 | Which professor or course is described as having a heavy workload? | The system should answer only from reviews that mention homework, assignments, projects, workload, or difficulty, and cite the source document. |
| 3 | What do students say about exam difficulty or exam preparation? | The system should summarize review text about exams, studying, lectures, slides, or preparation, and cite the source document. |
| 4 | Which professor seems most recommended by students in the collected reviews? | The system should use only positive review evidence from the documents, such as recommendations or “would take again” comments, and cite the source document. |
| 5 | What do students say about taking a course with Mark Hauschild? | The system should summarize only the Mark Hauschild review document, including teaching style, workload, difficulty, and student recommendations if present. |

---

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. Review pages may include navigation text, rating widgets, ads, or repeated labels that are not useful review content.
2. Reviews are subjective and may contradict each other, so the system needs to summarize what students said without presenting opinions as facts.
3. Broad questions like “Who is the best professor?” may retrieve weakly related chunks because “best” is subjective.
4. If source metadata is not preserved, the system may answer correctly but fail to cite where the answer came from.

---

## Architecture

<!-- Draw a diagram of your pipeline showing the five stages:
     Document Ingestion → Chunking → Embedding + Vector Store → Retrieval → Generation
     Label each stage with the tool or library you're using.
     You can use ASCII art, a Mermaid diagram, or embed a sketch as an image.
     You'll use this diagram as context when prompting AI tools to implement each stage. -->
```
Student-generated source pages (Rate My Professors, Reddit threads, forums, copied review text, or saved PDFs)
        ↓
Extract or save each source as a local text document in /documents
        ↓
Document Ingestion Python loads each local document and removes obvious boilerplate/noise
        ↓
Chunking Review/discussion-aware chunks preserve source, professor/course context, and student comment text
        ↓
Embedding + Vector Store Embed chunks with all-MiniLM-L6-v2 and store text + metadata in ChromaDB
        ↓
Retrieval Use semantic search to retrieve the top 5 relevant chunks for a user query
        ↓
Generation Send retrieved chunks to Groq llama-3.3-70b-versatile with grounding instructions
        ↓
Return grounded answer with source attribution
```

---

## AI Tool Plan

<!-- For each part of the pipeline below, describe:
     - Which AI tool you plan to use (Claude, Copilot, ChatGPT, etc.)
     - What you'll give it as input (which sections of this planning.md, which requirements)
     - What you expect it to produce
     - How you'll verify the output matches your spec

     "I'll use AI to help me code" is not a plan.
     "I'll give Claude my Chunking Strategy section and ask it to implement chunk_text()
     with my specified chunk size and overlap" is a plan. -->

**Milestone 3 — Ingestion and chunking:**

**Milestone 4 — Embedding and retrieval:**

**Milestone 5 — Generation and interface:**
