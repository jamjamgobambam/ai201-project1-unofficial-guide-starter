# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What domain did you choose? Why is this knowledge valuable and hard to find through official channels? -->
The Domain: 
This project focuses on the unofficial student consensus regarding professors, workload, and course difficulty for Undergraduate Computer Science Department at Columbia University New York City. The knowledge base consists of aggregated student reviews from RateMyProfessor and Columbia University Reddit threads. 

Why this knowledge is valuable:
Official university course catalogs optimize for marketing and compliance; they provide learning objectives but omit operational reality. This unofficial knowledge is high-stakes for a student. Knowing that a specific professor requires 20 hours of weekly independent study, heavily curves midterms, or tests on material not covered in lectures allows students to strategically balance their schedules, protect their GPAs, and avoid academic burnout.

Why it is hard to find through official channels:
There is a fundamental conflict of interest in university communications. Institutions are disincentivized—or legally unable—to publish subjective student complaints, criticize tenured faculty, or endorse unofficial strategies for passing a class. The "real" syllabus (how a class actually operates and is graded) is only maintained by decentralized, anonymous whisper networks. Official channels are inherently sanitized; this system indexes the unsanitized reality.

---

## Documents

<!-- List your specific sources: URLs, subreddit names, forum threads, or file descriptions.
     Aim for at least 10 sources that together cover different subtopics or perspectives within your domain. -->

| #  | Source              | Description                                                                                                      | URL or location |
|----|---------------------|------------------------------------------------------------------------------------------------------------------|------------------|
| 1  | Reddit (r/columbia) | Intro CS guidance for non-coders; compares Tech Interview Prep vs Competitive Programming; mentions Intro Java & Systems Fundamentals. | documents/any CS professors_classes recommendations_ _ r_columbia.pdf |
| 2  | Reddit (r/columbia) | Course evaluation thread; warns against Agile Project Management & Graphics (harsh grading); recommends PLT & NLP. | documents/Best and Worst CS Professors_Classes _ r_columbia.pdf |
| 3  | Reddit (r/columbia) | Strong CS courses: Machine Learning (Nakul Verma), Computer Vision (Carl Vondrick), Algorithms (Christos). | documents/Best computer science classes at Columbia_ _ r_columbia.pdf |
| 4  | Reddit (r/columbia) | Easier electives: Databases (Ferguson), NLP, Robotics, UI Design. | documents/CS courses _ r_columbia.pdf |
| 5  | Reddit (r/columbia) | GPA-boosting CS courses; includes Intro DB, Networks & Crowds; notes subjective grading in UI Design. | documents/Easy A CS Courses 4xxx, 3xxx _ r_columbia.pdf |
| 6  | Rate My Professors  | Beigi (4.9/5): Strong mathematical depth and inspiring lectures in Speech Recognition. | documents/Homayoon Beigi at Columbia University _ Rate My Professors.pdf |
| 7  | Rate My Professors  | Jae Woo Lee (3.5/5): Strong lectures but very difficult grading in Advanced Programming (CS3157). | documents/Jae Woo Lee at Columbia University _ Rate My Professors.pdf |
| 8  | Rate My Professors  | Paul Blaer (2.5/5): Mixed teaching feedback and strict TA grading. | documents/Paul Blaer at Columbia University _ Rate My Professors.pdf |
| 9  | Reddit (r/columbia) | CS course planning strategy; Data Structures and Theory can be taken together. | documents/planning for cs courses _ r_columbia.pdf |
| 10 | Reddit (r/columbia) | Core CS difficulty guide; avoid overloading Advanced Programming, Theory, and Fundamentals in same semester. | documents/SEAS CS Core Classes_Difficulty _ r_columbia.pdf |

---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunking Logic**: Markdown-Aware Recursive Character Splitting
**Chunk size**: 1,000 characters (approx. 200-250 tokens)
**Overlap**: 150 characters

**Reasoning**: Because the document ingestion pipeline uses a custom Python script with regex-based normalization, all of the raw text sources (such as text-based forum dumps and scraped reviews) are programmatically cleaned and structured into tidy Markdown text. Since we are generating this clean Markdown foundation natively during the read phase, the most robust approach is to leverage a Markdown-aware recursive character splitter.

The dataset consists of highly subjective, decentralized student opinions (Reddit comments and RateMyProfessor reviews). This type of text is naturally bursty because students leave short, highly concentrated blocks of text.

A chunk size of 1,000 characters is deliberately chosen to encapsulate one long Reddit comment or 2 to 3 short RateMyProfessor reviews. If the chunk size were too large (e.g., 4,000 characters), the embedding vector would blend conflicting sentiments (e.g., mixing a 1-star review and a 5-star review into the same mathematical representation), causing the retrieval system to pull ambiguous context.

The splitting logic will prioritize Markdown separators (---, ##, \n\n) to ensure splits happen between individual comments rather than slicing a student's thought in half. A 150-character overlap is included as a safety net; if a particularly long Reddit post must be split, the overlap ensures the subject of the sentence (e.g., the professor's name or course title) is carried over into the next chunk so the LLM doesn't lose context.

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding Model**: all-MiniLM-L6-v2 via the sentence-transformers library (Local execution).
Top-K: 4 chunks per query.

**Rationale for MVP Settings**:
A top_k of 4 aligns perfectly with our 1,000-character chunk size. Retrieving 4 chunks yields approximately 4,000 characters (roughly 800–1,000 tokens) of context. This provides the LLM with enough surface area to capture diverse or conflicting student opinions (e.g., one positive review and one negative review) without overwhelming the context window or causing "lost in the middle" attention degradation. Running all-MiniLM-L6-v2 locally is cost-free and sufficient for our 10-document dataset.

**Production Tradeoffs (Unconstrained Budget & Scale)**:
If deploying this system to thousands of active Columbia students, local execution on this specific model introduces critical architectural bottlenecks. I would weigh the following upgrades:

Context Length & Truncation Risks: all-MiniLM-L6-v2 has a hard input limit of 256 tokens. A dense 1,000-character chunk might occasionally overshoot this, causing the model to silently truncate the end of the text. In production, I would migrate to an API-based model like OpenAI's text-embedding-3-small (8,191 token limit) or a heavier open-source model like bge-large-en-v1.5 to guarantee zero data loss during vectorization.

Domain-Specific Accuracy: Standard embedding models struggle with hyper-specific university lexicon. They do not inherently know that "Fundies," "Martha," and "Fundamentals of Computer Systems" are semantically identical. To solve this, I would implement a Reranker (like Cohere Rerank) post-retrieval. The vector database would retrieve the Top-20 chunks, and the Reranker would re-sort them based on deep semantic context before passing the absolute best 4 to the LLM.

Latency vs. Throughput (Infrastructure): Running local embeddings provides near-zero latency for a single user, but throughput scales linearly. If 500 students queried the system simultaneously, the local CPU would encounter an Out-Of-Memory (OOM) crash. In production, offloading embeddings to a Cloud API introduces a fixed network latency penalty (~30–50ms per request) but grants access to massive GPU clusters, allowing the system to handle thousands of concurrent queries (high throughput) without crashing.


---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

| # | Question | Expected Answer |
|---|-----------|-----------------|
| 1 | Why do students warn against taking Agile Project Management? | Students say the grading was confusing and extremely harsh. Large portions of the grade were in the 60–70 range with little or no curve, and TAs graded discussion posts using unclear standards. |
| 2 | What are the differences in workload and format between Tech Interview Prep and Competitive Programming? | Both classes cover similar technical interview content, but Competitive Programming is more algorithm-heavy and time-intensive due to weekly contests. Tech Interview Prep is lighter and focuses more on mock-style live problem solving during class. |
| 3 | What is the general consensus on Jae Woo Lee's Advanced Programming (AP) class? | Students consistently praise Jae Woo Lee as a clear and exceptional lecturer. However, the course is considered brutally difficult because of strict grading policies, unforgiving assignments, and little to no partial credit. |
| 4 | If I want an "easy A" in a 4000-level elective, what is the main risk of taking UI Design? | The main concern is subjective grading. Outcomes often depend heavily on the TA, and technically strong projects may still receive lower grades if the evaluator does not prefer the project direction or design choices. |
| 5 | What is the student consensus on the workload for Chemistry 113? | There is not enough information in the provided documents to reliably answer this question. |

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. The Lost Subject Problem (Chunking Risk)

The Risk: Reddit threads are conversational. If our text-splitting script cuts a long conversation in half, the AI might receive a chunk of text that contains a strong opinion, but doesn't explicitly state who or what the opinion is about.

Example: A student posts, "Has anyone taken Jae Woo Lee?" and someone replies, "Yes, his midterms are brutal." If our system splits those sentences into two different chunks, the database stores an isolated chunk that just says, "Yes, his midterms are brutal." When the AI reads that later, it won't know who "his" refers to, making the data useless.

2. The Cut-Off Problem (Technical Risk)

The Risk: Our local embedding model (all-MiniLM-L6-v2) has a strict reading limit: it can only process about 256 "tokens" (words or pieces of words) at one time. If we accidentally feed it a chunk of text that is 300 tokens long, it doesn't give us a warning or an error. It just silently chops off the extra text at the end and throws it away.

Example: A student writes a long, detailed review. The first 90% is them complaining about a specific coding assignment. The very last sentence is the most important part: "But overall, Professor Kim is fair and curves the final grade." Because the text was slightly too long, the model secretly deletes that final sentence. We lose that crucial piece of information forever.

3. The Averaging Error (AI Generation Risk)

The Risk: Students usually only leave reviews if they absolutely love a professor or absolutely hate them. If the AI reads wildly different opinions, it might try to blend them together into a "safe," middle-ground answer that completely misrepresents the truth.

Example: For Professor Paul Blaer, our system retrieves two 5-star reviews ("He's hilarious and warm!") and two 1-star reviews ("He's terrible and the TAs are strict!"). Instead of telling the user that student opinions are deeply divided, the AI gets confused and outputs: "Paul Blaer is an average, okay professor." This hides the actual reality of the student experience.

---

## Architecture

<!-- Draw a diagram of your pipeline showing the five stages:
     Document Ingestion → Chunking → Embedding + Vector Store → Retrieval → Generation
     Label each stage with the tool or library you're using.
     You can use ASCII art, a Mermaid diagram, or embed a sketch as an image.
     You'll use this diagram as context when prompting AI tools to implement each stage. -->

![Architecture Diagram](documents/architecture_diagram/architecture_diagram.png)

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

**Milestone 3 — Ingestion and Chunking**
AI Tool: Gemini 3.1 Pro / Claude Sonnet

What you will give it as input: The Data Source Strategy and Chunking Strategy sections from this document.

This exact instruction: "Write a Python script using pure Python and regular expressions to read and clean our local course files into structured Markdown text. Then, use LangChain's RecursiveCharacterTextSplitter to split that text into chunks of 1,000 characters with a 150-character overlap."

What you expect it to produce: A working Python script (ingest.py) that reads the files, cleans them up, cuts them into chunks, and prints out a quick test of Chunk #1 and Chunk #2 so we can verify the overlap.

How you will verify the output: 
1. Run the script and make sure no individual chunk is longer than 1,000 characters.
2. Check the text at the end of Chunk 1 and the start of Chunk 2 to make sure the 150-character overlap is actually matching.

**Milestone 4 — Embedding and Retrieval**
AI Tool: Gemini 3.1 Pro / Claude Sonnet

Input: The Retrieval Approach section from this document.

Instruction: "Take the text chunks from Milestone 3. Write a Python script using the sentence-transformers library and the all-MiniLM-L6-v2 model to turn them into vectors. Save these vectors into a local, permanent ChromaDB database. Finally, write a search function that takes a user's question and returns the top 4 closest matching text chunks."

Expected output: A Python script (build_index.py) that sets up the database, runs the embedding math, saves everything locally to a folder named ./chroma_db, and lets us test a search query.

Output Verification: 
1. Verify that a folder named chroma_db automatically appears in your project files after running the script.
2. Type a test question like "Is Jae Woo Lee hard?" and verify that the database successfully returns 4 relevant text chunks about that professor.

**Milestone 5 — Generation and Interface**
AI Tool: Gemini 3.1 Pro / Claude Sonnet

Input: The Evaluation Plan table, our strict system prompt constraints (no guessing!), and our Streamlit layout ideas.

Instructions: "Connect our ChromaDB search function to the Groq API running llama-3.3-70b-versatile. Wrap all of this inside a clean Streamlit chat application (app.py). The interface should look like a standard chat room, hide the raw database chunks inside a drop-down expander menu, and remember the conversation history."

Expected Output: A complete app.py file that runs our user interface, passes questions to the database, sends the text to the LLM, and prints the final answer on the screen with source citations.

Output Verification: 
1. Open your terminal, run streamlit run app.py, and make sure the webpage loads.
2. Copy and paste your 5 Test Questions from the Evaluation Plan table directly into the chat box. Verify that the answers match your expected answers perfectly and that the AI refuses to answer Question 5 (the Chemistry question) without hallucinating.

