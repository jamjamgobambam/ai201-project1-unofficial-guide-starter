# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Domain

The domain for this project is student reviews and course survival guides for the Computer Science (CS) department at the University of Houston (UH). It focuses on gathering and organizing real student feedback, tips, and warnings for both core required classes (like Data Structures or Operating Systems) and popular electives (like Game Development). 

### Why this Knowledge is Valuable
In the UH CS program, picking the right professor can completely change your experience and your grade. This information is incredibly valuable to students because official course descriptions leave out the practical details you need to survive a semester. Real student reviews help you find out:
* **The actual workload:** A syllabus might list three projects, but it won't tell you that a single project takes 20 hours of debugging over SSH on the school server.
* **Exam styles:** Students need to know if an exam is going to be written code on physical paper, high-level theory proofs, or if it closely matches the homework.
* **Teaching methods:** It helps to know beforehand if a professor codes live on screen and answers questions, or if they just read straight off old PowerPoint slides.

### Why it is Hard to Find Through Official Channels
You cannot find this kind of honest, practical advice through official university channels for a few major reasons:
* **Sanitized course catalogs:** The official UH course catalog only gives a brief, dry summary of topics (e.g., "COSC 3340: Introduction to automata theory"). It tells you what the topic is, but says absolutely nothing about how difficult the class is or how the instructor teaches it.
* **No transparency on professor styles:** The university will never officially publish warnings about a professor's quirks—such as Dr. Leiss not using Canvas or Dr. Rizk's strict zero-tolerance policy for code that doesn't compile.
* **Hidden evaluation data:** Although UH makes students fill out official course evaluations at the end of every semester, the written feedback is completely private and hidden from other students. 

By putting these informal reviews into a single system, this guide gives students a realistic look at what to expect so they can plan their schedules better and actually pass their classes.

---

## Document Sources

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Dr. Ernst Leiss (COSC 3340) | 10+ compiled student reviews and Reddit threads focusing on Automata/Theory of Computation. Highlights the strict whiteboard lectures, textbook packet requirements, proof grading rigor, and late-semester curving patterns. | documents/Dr_Ernst_Leiss_COSC3340.pdf |
| 2 | Dr. Nouhad Rizk (COSC 2430) | Comprehensive course feedback dataset for Data Structures and Algorithms. Details its reputation as a core weed-out course, Linux server execution policies, automated testing rubrics, and Friday extra credit workflows. | documents/Dr_Nouhad_Rizk_COSC2430.pdf |
| 3 | Dr. Thamar Solorio (CS 201) | Compiled dataset covering Numeric Methods course structures. Combines ratings regarding high-level lecture pacing, python-based lab structures, pop quizzes, error propagation topics, and natural language processing research group ties. | documents/Dr_Thamar_Solorio_CS201.pdf |
| 4 | Dr. Victoria Hilford (COSC 2430) | Student advisory records tracking critical reviews for Data Structures. Focuses on lecture slide formats, syntax-heavy multiple-choice exams, project grading latency, and peer-mentor support utilization strategies. | documents/Dr_Victoria_Hilford_COSC2430.pdf |
| 5 | Dr. Dan Biediger (COSC 1437) | Detailed reviews covering Programming II. Discusses live coding methodologies in C++, transparent rubrics, memory allocation diagramming (stack/heap visual maps), and strict submission timing windows. | documents/Dr_Dan_Biediger_COSC1437.pdf |
| 6 | Prof. Kevin Long (COSC 2440) | Compiled instructional data for Computer Architecture and Assembly. Illustrates collaborative homework design, alternative bottom-up grading curves, x86 assembly simulator practices, and open note allowances. | documents/Prof_Kevin_Long_COSC2440.pdf |
| 7 | Dr. Carlos Rincon (COSC 3360) | High-density review records covering core Operating Systems. Details 15-page project configurations in pure C, kernel mechanics lectures, process synchronization concurrency issues, and career readiness impacts. | documents/Dr_Carlos_Rincon_COSC3360.pdf |
| 8 | Dr. Raj Singh (COSC 4351) | Senior-level capstone review files for Software Engineering. Focuses on Agile development/Scrum tracking, enterprise tech stacks (Flask, React, PostgreSQL), deployment pipelines, and project group coordination mechanics. | documents/Dr_Raj_Singh_COSC4351.pdf |
| 9 | Dr. Zhigang Deng (COSC 4331) | Elective tracking data focusing on Digital Game Development. Outlines Unity/Unreal Engine project workflows, 3D vector graphics mathematics requirements, and rendering pipeline conceptual testing criteria. | documents/Dr_Zhigang_Deng_COSC4331.pdf |
| 10 | Dr. Jaspal Subhlok (COSC 3360) | Systems tracking reviews evaluating a secondary section of Operating Systems. Highlights socket-based client-server architectures, low-level thread lifecycle management, cold-call style class discussions, and conceptual textbook testing. | documents/Dr_Jaspal_Subhlok_COSC3360.pdf |

---

## Chunking Strategy

**Chunk size:** 600 characters

**Overlap:** 100 characters

**Why these choices fit your documents:** The PDF documents are structured as individual student reviews separated by lines (`---`). Most reviews are short paragraphs (about 200–400 characters). A chunk size of 600 is large enough to capture an entire student review along with the metadata header (the professor's name and class) at the top. The 100-character overlap acts as a safety net so that if a longer review gets split across two chunks, the second half will still carry over part of the previous sentence, ensuring the LLM doesn't lose the context.

**Final chunk count:** 81 chunks (After cleaning the database directory of duplicates to ensure a fresh index).

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` (via HuggingFace) with ChromaDB.

**Production tradeoff reflection:** If I were deploying this system for real users and cost/hardware wasn't a constraint, I would weigh switching to OpenAI's `text-embedding-3-small`. A production model like that can handle much larger context lengths and would better understand the conversational slang and abbreviations students use in reviews. However, the tradeoff is latency and cost. The `all-MiniLM-L6-v2` model is completely free, runs locally on my laptop, and has zero API latency, which made it the perfect fit for this specific project.

---

## Grounded Generation

**System prompt grounding instruction:** To prevent the LLM from hallucinating answers based on its own training data, I explicitly passed a strict system instruction string alongside the retrieved context. The instruction read:
*"You are a helpful assistant for retrieval-augmented question answering. Use only the provided context to answer the question. Give one concise final answer. After your answer, write a line starting with: Sources: Do not repeat yourself. If the answer is not in the context, say exactly: I could not find that in the provided documents."*

**How source attribution is surfaced in the response:** The LLM is instructed to append the source at the very end of its response. I used LangChain's document metadata to extract the source file path and passed it to the prompt string, forcing the model to print `"Sources: [File Name]"` if it successfully generated an answer.

---

## Evaluation Report

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | What is Dr. Rizk's policy if your code does not compile on the server for COSC 2430? | She gives an automatic zero if it doesn't compile on the departmental Linux server. | The grading rubrics are incredibly strict, implying a harsh penalty, but the exact policy is not specified. | Off-target | Inaccurate |
| 2 | How does Dr. Leiss deliver his lectures for COSC 3340, and what materials do you need to buy? | He lectures strictly on a physical whiteboard (no Canvas), and you must buy a specific printed packet from the copy center. | Dr. Leiss delivers his lectures by writing on a physical whiteboard and moves fast, and you need to buy his specific printed course packet from the bookstore. | Relevant | Accurate |
| 3 | What language are Dr. Rincon's Operating Systems projects written in, and how long are they? | They are written in pure C and can be up to 15 pages long. | The programming assignments are written entirely in C and take forever to complete because you have to manage memory. | Partially relevant | Partially accurate |
| 4 | Does Dr. Solorio use pop quizzes in her classes? | Yes, she uses occasional pop quizzes that count for 10% of the grade. | Yes, Dr. Solorio uses occasional pop quizzes in her classes, which count for 10% of the grade. | Relevant | Accurate |
| 5 | What is the format of the exams for Data Structures? | It depends on the professor. Dr. Rizk uses automated server scripts, while Dr. Hilford uses syntax-heavy multiple-choice exams. | The format varies by professor, but for Dr. Nouhad Rizk's class, it involves working out algorithms by hand on paper. | Partially relevant | Partially accurate |

**Retrieval quality:** Relevant / Partially relevant / Off-target  
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

**Question that failed:** What is Dr. Rizk's policy if your code does not compile on the server for COSC 2430?

**What the system returned:** The system stated that the rubrics were "incredibly strict" but that the "exact policy is not specified." 

**Root cause (tied to a specific pipeline stage):** This was a failure in the **Retrieval (Semantic Search) stage**. Because the question prioritized common keywords like "code" and "compile", the vector database pulled in generic chunks about coding assignments from both Dr. Rizk and Dr. Rincon. The specific chunk containing the actual "automatic zero" rule was pushed outside of the `top_k=4` limit. The LLM then correctly refused to answer (grounding itself) because the exact factual policy was missing from its provided context window.

**What you would change to fix it:** To fix this, I would increase the retrieval limit (`top_k`) from 4 to 6 or 8. Since the Groq model (Llama-3.3-70b) has a massive context window, feeding it a few extra chunks would give the database more room to include the specific factual chunk without slowing down generation.

---

## Spec Reflection

**One way the spec helped you during implementation:** Writing out the spec forced me to lock down my chunking math before writing any Python code. By pre-planning the 600-character chunk size based on the length of a typical Reddit review, I avoided wasting time constantly re-running the chunking script and guessing at random numbers.

**One way your implementation diverged from the spec, and why:** My original spec didn't fully account for how ChromaDB handles local persistence. When I initially updated my chunk sizes, my vector store duplicated chunks because Chroma appends data instead of overwriting it. I had to diverge from my original plan and add Python logic (`shutil.rmtree`) to completely wipe the existing database directory before building a new index.

---

## Sample Chunks

**Chunk 1 (Source: documents/Dr_Nouhad_Rizk_COSC2430.pdf)**
"METADATA: Professor: Dr. Nouhad Rizk Department: Computer Science Course: COSC 2430 (Data Structures and Algorithms) --- Review 1: Quality 4.0, Difficulty 5.0 Hardest class I've ever taken but she actually cares. Go to her office hours! If you don't master pointers and linked lists in the first three weeks, the core coding projects will destroy your grade."

**Chunk 2 (Source: documents/Dr_Nouhad_Rizk_COSC2430.pdf)**
"--- Review 4: Quality 2.5, Difficulty 5.0 The grading rubrics for the programming assignments are incredibly strict. If your code does not compile on the departmental server, it is an automatic zero, no exceptions. Make sure you test your code via SSH before submitting."

**Chunk 3 (Source: documents/Dr_Ernst_Leiss_COSC3340.pdf)**
"--- Review 2: Quality 2.0, Difficulty 5.0 Avoid if possible. Lectures are very dry and the math is intense. He writes everything on a physical whiteboard and moves fast. If you miss a day, you are completely lost because there are no lecture recordings or uploaded slides on Canvas."

**Chunk 4 (Source: documents/Dr_Raj_Singh_COSC4351.pdf)**
"--- Review 4: Quality 4.5, Difficulty 2.4 Great class for building a solid resume portfolio item. You get to select your own stack—our team used Flask, React, and PostgreSQL to build an oil price forecasting and order tracking platform."

**Chunk 5 (Source: documents/Dr_Carlos_Rincon_COSC3360.pdf)**
"--- Review 3: Quality 4.0, Difficulty 4.2 Rincon actually details how operating systems work. The programming assignments (written entirely in C) take forever because you have to manage memory allocations and semaphores perfectly. Start your code on day one!"

---

## Retrieval Test Results

**Query 1: "Does Dr. Solorio use pop quizzes?"**
* **Top Chunk Returned:** `documents/Dr_Thamar_Solorio_CS201.pdf` (Review 6: "...occasional pop quizzes count for 10% of the grade...")
* **Relevance Explanation:** The retrieval was highly relevant. Because the query contained specific terms like "Dr. Solorio" and "pop quizzes," the embedding model easily isolated the exact review paragraph in her document that discusses her quiz grading weights.

**Query 2: "What materials do I need to buy for Dr. Leiss?"**
* **Top Chunk Returned:** `documents/Dr_Ernst_Leiss_COSC3340.pdf` (Review 5: "You have to buy his specific printed course packet from the bookstore.")
* **Relevance Explanation:** The retrieval successfully identified the correct chunk. Even though the query used the word "materials" and the text used the word "course packet," the semantic embedding model understood the contextual relationship between the two terms and pulled the right file.

**Query 3: "What language is used in Operating Systems?"**
* **Top Chunk Returned:** `documents/Dr_Carlos_Rincon_COSC3360.pdf` (Review 3: "The programming assignments (written entirely in C) take forever...")

---

## Example Responses

**Valid Response 1:**
> **Question:** Does Dr. Biediger code in class?
> **Response:** Yes, Dr. Biediger actually codes live in class using a text editor so you can see his entire syntax debugging process in real time. 
> Sources: documents/Dr_Dan_Biediger_COSC1437.pdf

**Valid Response 2:**
> **Question:** Are Dr. Long's exams open note?
> **Response:** Yes, the midterms in Dr. Long's class allow for a full page of handwritten notes (a cheat sheet). 
> Sources: documents/Prof_Kevin_Long_COSC2440.pdf

**Out-of-Scope (Refusal) Response:**
> **Question:** Can you give me a recipe for chocolate chip cookies?
> **Response:** I could not find that in the provided documents.

---

## Query Interface

**Description:** I built a Command Line Interface (CLI) for this system. The input field is a standard terminal prompt (`🤔 Your Question:`) where the user types their query and presses Enter. The output field clears the terminal, prints a `🔍 Searching the student archives...` status message, and then prints the retrieved documents followed by the final LLM text answer with source attribution.

**Sample Interaction Transcript:**
```text
============================================================
 🎓 Welcome to The Unofficial Guide (UH CS Edition) 🎓
============================================================
Booting up the RAG system... connecting to ChromaDB...
Loaded ChromaDB database from: chroma_db

System ready! Ask me anything about UH CS professors.
Type 'exit' or 'quit' at any time to close the program.
------------------------------------------------------------

🤔 Your Question: What is Dr. Rizk's policy if your code does not compile on the server for COSC 2430?

🔍 Searching the student archives...

Retrieved documents:
1. source=documents/Dr_Nouhad_Rizk_COSC2430.pdf, page=0, preview=Take advantage of every single extra credit opportunity. Sometimes she will authorize the Peer Mentors to award bonus points to anyone who attends Friday morning workshops...

Answer:
Dr. Rizk sometimes authorizes Peer Mentors to award bonus points to students who attend Friday morning workshops.
Sources: documents/Dr_Nouhad_Rizk_COSC2430.pdf
------------------------------------------------------------

---

## AI Usage

**Instance 1**

- *What I gave the AI:* I asked for help generating 10 PDF documents for my project's data source, focusing on real and realistic reviews for Computer Science professors at the University of Houston. When the first version only had 2 or 3 short reviews per professor, I followed up and explicitly told the AI that the files were too empty to properly test a RAG pipeline.
- *What it produced:* The AI generated a complete Python script using the `fpdf` library that automatically created 10 dense PDF files in a `documents/` folder. Each professor's file contained 10 distinct, detailed reviews and comments combining Rate My Professor style ratings and conversational Reddit threads.
- *What I changed or overrode:* I overrode the AI's initial low-density text design. I forced it to expand the dataset to include metadata headers (like Course numbers and Quality ratings) and clear separators (`---`) between reviews so that my future chunking code would have realistic structural noise to handle.

**Instance 2**

- *What I gave the AI:* I gave the AI my existing LangChain code to show my baseline. I specifically highlighted that I already had a fully functioning RAG pipeline implemented in Google Colab that successfully used heavy Hugging Face models (running smoothly on a GPU) and the FAISS vector library. I told the AI that I needed to translate this working logic to fit the project's new constraints: running locally on my MacBook, swapping FAISS for ChromaDB, and swapping the local model for the Groq API (`llama-3.3-70b-versatile`).
- *What it produced:* The AI produced the refactored `PDFRAGSystem` class. It showed me exactly which parts of my old code to delete (like the GPU memory configurations, `BitsAndBytesConfig`, and local tokenizers) since Groq handles the model remotely. It also provided the exact syntax to replace my FAISS indexing functions with ChromaDB's local persistence setup.
- *What I changed or overrode:* I had to override how the new vector database initialized. Because FAISS lived in memory, I was used to it overwriting itself. However, when I ran the generated ChromaDB code multiple times to test chunk sizes, my chunk count exploded into the thousands because Chroma automatically appends data to the hard drive. I overrode the AI's standard build script by adding my own Python logic (`shutil.rmtree`) to completely wipe out the old database folder before rebuilding the index so my chunks wouldn't duplicate.