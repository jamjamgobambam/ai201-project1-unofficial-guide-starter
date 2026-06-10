# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

**What domain did you choose?** Student reviews and survival advice for Computer Science professors at the University of Houston (UH). 

**Why is this knowledge valuable and hard to find through official channels?** Official course catalogs only tell you what topics a class covers. They don't tell you if a class is an impossible weed-out class, if the professor grades harshly, or if the exams are going to be on paper instead of a computer. Real student feedback is the only way to actually prepare for a semester. It's hard to find because university websites don't publish honest, negative reviews or professor quirks (like refusing to use Canvas), and official course evaluations are hidden from students.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Dr. Ernst Leiss (COSC 3340) | 10+ compiled student reviews focusing on Automata. Highlights whiteboard lectures, textbook packet requirements, and strict grading. | documents/Dr_Ernst_Leiss_COSC3340.pdf |
| 2 | Dr. Nouhad Rizk (COSC 2430) | Course feedback for Data Structures. Details weed-out metrics, Linux server execution policies, and automated test rubrics. | documents/Dr_Nouhad_Rizk_COSC2430.pdf |
| 3 | Dr. Thamar Solorio (CS 201) | Dataset covering Numeric Methods. Covers high-level lecture pacing, python-based lab structures, and pop quizzes. | documents/Dr_Thamar_Solorio_CS201.pdf |
| 4 | Dr. Victoria Hilford (COSC 2430) | Reviews for Data Structures. Focuses on lecture slide formats, syntax-heavy multiple-choice exams, and project grading latency. | documents/Dr_Victoria_Hilford_COSC2430.pdf |
| 5 | Dr. Dan Biediger (COSC 1437) | Reviews for Programming II. Discusses live coding in C++, transparent rubrics, and strict submission timing windows. | documents/Dr_Dan_Biediger_COSC1437.pdf |
| 6 | Prof. Kevin Long (COSC 2440) | Feedback for Computer Architecture. Covers collaborative homework design, alternative grading curves, and open note allowances. | documents/Prof_Kevin_Long_COSC2440.pdf |
| 7 | Dr. Carlos Rincon (COSC 3360) | High-density reviews for Operating Systems. Details 15-page project configurations in pure C and strict memory management. | documents/Dr_Carlos_Rincon_COSC3360.pdf |
| 8 | Dr. Raj Singh (COSC 4351) | Senior capstone reviews for Software Engineering. Focuses on Agile development, enterprise tech stacks (Flask/React), and group work. | documents/Dr_Raj_Singh_COSC4351.pdf |
| 9 | Dr. Zhigang Deng (COSC 4331) | Elective tracking data for Game Development. Outlines Unity/Unreal Engine project workflows and math requirements. | documents/Dr_Zhigang_Deng_COSC4331.pdf |
| 10 | Dr. Jaspal Subhlok (COSC 3360) | Systems tracking reviews for Operating Systems. Highlights socket-based client-server architectures and difficult exams. | documents/Dr_Jaspal_Subhlok_COSC3360.pdf |

---

## Chunking Strategy

**Chunk size:** 600 characters

**Overlap:** 100 characters

**Reasoning:** The documents are made up of individual student reviews separated by lines (`---`). Most of these reviews are short paragraphs (about 200–400 characters). A chunk size of 600 is large enough to capture an entire review along with the professor's name and class at the top of the file. The 100-character overlap makes sure that if a longer review gets split, the second half will still carry over part of the previous sentence so the LLM doesn't lose the context of what is being talked about.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` (via HuggingFace sentence-transformers)

**Top-k:** 4

**Production tradeoff reflection:** If cost wasn't a constraint for a real app, I would strongly consider using OpenAI's `text-embedding-3-small`. It handles much larger context lengths and understands conversational student slang better than small local models. However, the MiniLM model is free, runs locally on my laptop, and has zero API latency, which is perfect for this project scope. I chose a top-k of 4 so that if a question is broad, the system pulls enough variety to not miss the exact answer.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | What is Dr. Rizk's policy if your code does not compile on the server for COSC 2430? | She gives an automatic zero if it doesn't compile on the departmental Linux server. |
| 2 | How does Dr. Leiss deliver his lectures for COSC 3340, and what materials do you need to buy? | He lectures strictly on a physical whiteboard (no Canvas), and you must buy a specific printed packet from the copy center. |
| 3 | What language are Dr. Rincon's Operating Systems projects written in, and how long are they? | They are written in pure C and can be up to 15 pages long. |
| 4 | Does Dr. Solorio use pop quizzes in her classes? | Yes, she uses occasional pop quizzes that count for 10% of the grade. |
| 5 | What is the format of the exams for Data Structures? | It depends on the professor. Dr. Rizk uses automated server scripts and paper exams, while Dr. Hilford uses syntax-heavy multiple-choice exams. |

---

## Anticipated Challenges

1. **Professor Blending on Broad Queries:** If a user asks a broad question like "How are the exams for Data Structures?", the vector store will likely pull chunks from two different professors who teach that class (like Dr. Rizk and Dr. Hilford). The LLM might hallucinate and combine their policies into one fake, mixed-up answer.

2. **Lost Metadata During Chunking:** Because the professor's name is only listed at the very top of the PDF, chunks at the bottom of the file might just say "He is a tough grader." If the vector search only pulls that bottom chunk, the LLM won't actually know *who* the review is talking about.

---

## Architecture

```mermaid
flowchart TD
    A[Document Ingestion\nPyPDFDirectoryLoader] --> B[Chunking\nLangChain Text Splitter]
    B --> C[Embedding\nall-MiniLM-L6-v2]
    C --> D[(Vector Store\nChromaDB)]
    
    E[User Query] --> F[Semantic Search\nRetrieve Top-4 Chunks]
    D --> F
    
    F --> G[Prompt Construction\nContext + Query]
    G --> H[Generation\nGroq API: LLaMA 3.3 70B]
    H --> I[Final Answer with Sources]