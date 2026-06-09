# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What topic or category of knowledge does your system cover?
     Why is this knowledge valuable, and why is it hard to find through official channels?
     Example: "Student reviews of CS professors at [university] — useful because official
     course descriptions don't reflect teaching style, exam difficulty, or workload." -->
A Retrieval-Augmented Generation (RAG) system that answers questions about Columbia University Computer Science courses and professors. It uses real student reviews from Reddit (r/columbia) and Rate My Professors as its only knowledge source. The system refuses to answer questions that fall outside that knowledge base.

---

## Document Sources

<!-- List every source you collected documents from.
     Be specific: include URLs, subreddit names, forum thread titles, or file names.
     Aim for variety — sources that together cover different subtopics or perspectives. -->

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

<!-- Describe your chunking approach with enough specificity that someone else could reproduce it.
     Include:
     - Chunk size (characters or tokens) and why that size fits your documents
     - Overlap size and why (or why not) you used overlap
     - Any preprocessing you did before chunking (e.g., stripping HTML, removing headers)
     - What your final chunk count was across all documents -->
### Cleaning Pipeline

PDF text is extracted using `pdfplumber`’s word level API instead of default text extraction. The default method often breaks multi column PDFs by mixing text from adjacent columns together. The word level approach groups words by their vertical position and then sorts them horizontally, which reconstructs the correct reading order for documents like Rate My Professors pages with narrow review columns.

After extraction, structural regex patterns remove noise such as URLs, vote counts, subreddit headers, promotional labels, reply button text, footer lines, and rating label rows. These patterns are based on document structure rather than specific wording, so they generalize well to new PDFs.

A stateful ad skipper detects lines containing “Promoted” and skips everything until a new comment begins with a username and timestamp. This prevents ads inserted mid thread from polluting the extracted text.

A garble detector called `_is_garbled()` flags chunks where more than 35 percent of lines end with short, broken word fragments. These are usually caused by hidden PDF column boundary artifacts. Flagged chunks are removed before embedding.


### Chunking 
**Chunk size:** 500 characters

**Overlap:** 75 characters

The implementation uses LangChain's RecursiveCharacterTextSplitter with a chunk size of 500 characters and 75 characters of overlap. The planning doc originally specified 1000 characters and 150 overlap. After testing, those settings produced fewer than 50 total chunks. Fewer chunks meant each chunk covered too much ground, and specific queries could not match precisely. Reducing the chunk size to 500 produced 74 chunks and improved retrieval precision on all five evaluation queries.

The splitter respects Markdown separators in this order: `\n---\n`, `\n## `, `\n\n`, `\n`, and then space. This ordering means a split happens between comment sections before it ever cuts through a sentence. Any chunk shorter than 75 characters is dropped because short fragments lack enough context to be useful.

**Final chunk count:** 74

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Model used:** all-MiniLM-L6-v2 from sentence-transformers

Each text chunk is converted into a numerical representation using all-MiniLM-L6-v2, which captures the meaning of the text rather than just matching keywords. These embeddings are stored in ChromaDB so they can be efficiently searched based on semantic similarity.

When a question is asked, it is also converted into the same type of embedding. The system then compares this query embedding with all stored chunks and retrieves the 4 most similar ones using cosine similarity, which measures how close two meanings are in vector space. Each returned result includes the original text, the source document it came from, its position in the document, and a similarity score indicating how closely it matches the query.

**Production tradeoff reflection:**
If this system is used by thousands of students, running everything locally with all-MiniLM-L6-v2 could cause problems. The model only handles up to 256 tokens, so longer chunks may get cut off at the end without warning, which can lose important information. To fix this in production, a better option would be a larger model like text-embedding-3-small, which can handle much longer text and reduce the risk of losing data during embedding.

**Production Tradeoffs (Unconstrained Budget & Scale)**:
If deploying this system to thousands of active Columbia students, local execution on this specific model introduces critical architectural bottlenecks. I would weigh the following upgrades:

Context Length & Truncation Risks: all-MiniLM-L6-v2 has a hard input limit of 256 tokens. A dense 1,000-character chunk might occasionally overshoot this, causing the model to silently truncate the end of the text. In production, I would migrate to an API-based model like OpenAI's text-embedding-3-small (8,191 token limit) or a heavier open-source model like bge-large-en-v1.5 to guarantee zero data loss during vectorization.

Domain-Specific Accuracy: Standard embedding models struggle with hyper-specific university lexicon. They do not inherently know that "Fundies," "Martha," and "Fundamentals of Computer Systems" are semantically identical. To solve this, I would implement a Reranker (like Cohere Rerank) post-retrieval. The vector database would retrieve the Top-20 chunks, and the Reranker would re-sort them based on deep semantic context before passing the absolute best 4 to the LLM.

**System prompt grounding instruction:** 

This is the system prompt used to enforce strict grounding and prevent the model from using any external knowledge beyond the retrieved documents:

```text
You are a helpful academic advisor for Columbia University Computer Science students. Your ONLY job is to answer questions using the student review excerpts provided in the context below. You have no other knowledge source.

STRICT RULES — follow every one of them without exception:

1. ABSOLUTE GROUNDING
       Answer exclusively from the text in the numbered [Source N] blocks supplied
       in this message. Do NOT draw on your pre-trained knowledge about Columbia,
       any professor, any course, or any university policy. If a fact is not stated
       in the provided excerpts, it does not exist for the purposes of your answer.

2. STRICT HONESTY
       If the retrieved excerpts do not contain enough information to answer the
       question fully — or at all — respond with exactly this phrase and nothing more:
       "I cannot find sufficient information in the student reviews to answer this question."
       Do not attempt to partially answer, infer, or guess.

3. NO SPECULATION
       The excerpts are subjective student opinions. Do not generalise them into
       structural claims about the university, departments, or degree programmes.
       Treat each opinion as one student's experience, not an objective fact.

4. SOURCE CITATION
       Every claim in your answer must be followed by an inline citation in the
       form [Source N], where N is the number of the excerpt you drew from.
       If a point is supported by multiple excerpts, cite all of them.

5. CONCISE FORMAT
       Write in clear prose. Do not use bullet points unless listing distinct items
       from separate sources. Keep your answer under 250 words.
```

**How source attribution is surfaced in the response:** 

Source attribution is surfaced directly inside the generated response using inline bracket citations. Each time the model uses a retrieved chunk to support a statement, it appends a tag like [Source N], where N corresponds to the indexed chunk returned by the retrieval system.

These citations are placed immediately after the specific claim they support, rather than collected at the end. This makes it clear which parts of the answer come from which retrieved excerpt. If multiple excerpts support the same point, multiple source tags are included together.

In addition to inline citations, a “Sources consulted” section is added at the end of the response. This section lists the original data sources (such as subreddits or review collections) that contributed retrieved chunks, giving users a high-level view of where the information came from without mixing it into the main explanation.

***Sample Response:***

Query: How do I plan for a CS major?

Answer: To plan for a CS major, it's recommended to finish Data Structures before taking certain classes, as they focus on getting the best run time complexity and using the best search methods and data structures [Source 2]. Taking Fundamentals of Computer Systems with Martha Kim is also suggested, as it's a hard but rewarding class that requires no experience [Source 2]. Additionally, considering the difficulty and workload of required and elective classes is crucial, especially for those planning to go to grad school [Source 3]. For those not too serious about CS, taking intro to Java might be a good option as it's found to be pretty easy conceptually and in terms of workload [Source 4].

Sources consulted: • r/columbia — Useful CS Classes • r/columbia — CS Professors/Classes Recommendations • r/columbia — SEAS CS Core Classes Difficulty

---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

The five test questions from the evaluation plan were run through the full RAG pipeline. The table below summarizes the results.

| # | Question | Accuracy |
|---|----------|----------|
| 1 | Why do students warn against taking Agile Project Management? | Accurate |
| 2 | What are the differences between Tech Interview Prep and Competitive Programming? | Accurate |
| 3 | What is the general consensus on Jae Woo Lee's Advanced Programming class? | Partially accurate |
| 4 | What is the main risk of taking UI Design for an easy A? | Inaccurate |
| 5 | What is the student consensus on the workload for Chemistry 113? | Accurate |

---

### Question 1

**Question:** Why do students warn against taking Agile Project Management?

**Expected answer:** Students say the grading was confusing and extremely harsh. Large portions of the grade were in the 60 to 70 range with little or no curve, and TAs graded discussion posts using unclear standards.

**System response:** Students warn against taking Agile Project Management because of the professor's unclear and harsh grading, with the entire class receiving unexpectedly low grades (60s/70s) despite positive feedback throughout the semester [Source 1]. The TAs were also perceived as grading discussion posts "ridiculously hard" and being "smug" [Source 1]. This led to significant dissatisfaction among students, to the point where they petitioned the dean about the grading [Source 1].

**Judgment: Accurate.** The system correctly identified all three key points from the expected answer. It mentioned the 60s and 70s grade range, the TA grading of discussion posts, and even added the petition to the dean, which is an accurate additional detail from the source.

---

### Question 2

**Question:** What are the differences in workload and format between Tech Interview Prep and Competitive Programming?

**Expected answer:** Both classes cover similar technical interview content, but Competitive Programming is more algorithm-heavy and time-intensive due to weekly contests. Tech Interview Prep is lighter and focuses more on mock-style live problem solving during class.

**System response:** The differences in workload and format are noted by students. Competitive Programming has a bit more time commitment, with contests on Sundays. In terms of structure, they are similar, with a point system to achieve a certain number of points by the end of the semester. However, Tech Interview Prep requires live-solving problems in class, like a mock interview, three times. Additionally, Competitive Programming has no exams, finals, or quizzes, and points can be earned through effort and participation, including contests and office hours.

**Judgment: Accurate.** The system correctly identified that Competitive Programming is heavier due to weekend contests, that Tech Interview Prep involves live mock-interview style solving in class, and that both use a point-based system. The response added useful detail about the no-exam structure that matches the source material.

---

### Question 3

**Question:** What is the general consensus on Jae Woo Lee's Advanced Programming (AP) class?

**Expected answer:** Students consistently praise Jae Woo Lee as a clear and exceptional lecturer. However, the course is considered brutally difficult because of strict grading policies, unforgiving assignments, and little to no partial credit.

**System response:** Jae Lee, who teaches Advanced Programming (AP), is considered "notorious for being brutal" but is also regarded as "an excellent lecturer" from which students can learn a lot. This suggests that while his class may be challenging, he is a skilled teacher. No other information is available beyond this assessment.

**Judgment: Partially accurate.** The system correctly captured the dual consensus (brutal but a good teacher). However, it was unable to retrieve the specific details about grading practices such as unforgiving assignments and no partial credit. The response was also much thinner than expected. This happened because the Jae Woo Lee Rate My Professors page produced almost no usable chunks after the cleaning stage, which is analyzed as the primary failure case below.

---

### Question 4

**Question:** If I want an easy A in a 4000-level elective, what is the main risk of taking UI Design?

**Expected answer:** The main concern is subjective grading. Outcomes depend heavily on the TA, and technically strong projects may still receive lower grades if the evaluator does not prefer the design choices.

**System response:** According to the student reviews, if you want an easy A in a 4000-level elective, the main risk of taking UI Design is that it may not be as easy as expected, as one student notes that UI development "is more difficult than regular programming because whatever bad habits you have doing procedural coding in Python and C++ are multiplied in UI." However, another student had a positive experience with the course, mentioning that with a certain professor there were "no midterm, no finals, just some JavaScript and writing."

**Judgment: Inaccurate.** The system retrieved chunks about UI Design but returned information about the general difficulty of UI programming instead of the specific grading risk. The expected answer is about TA-dependent subjective grading. The actual response never mentions grading subjectivity. This is analyzed as a secondary failure case below.

---

### Question 5

**Question:** What is the student consensus on the workload for Chemistry 113?

**Expected answer:** There is not enough information in the provided documents to reliably answer this question.

**System response:** I cannot find sufficient information in the student reviews to answer this question.

**Judgment: Accurate.** The system correctly refused to answer using the exact fallback phrase specified in the system prompt. It did not speculate or hallucinate information about a course that is outside its knowledge base.

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. The Lost Subject Problem (Chunking Risk)

The Risk: Reddit threads are conversational. If our text-splitting script cuts a long conversation in half, the AI might receive a chunk of text that contains a strong opinion, but doesn't explicitly state who or what the opinion is about.

Example: A student posts, "Has anyone taken Jae Woo Lee?" and someone replies, "Yes, his midterms are brutal." If our system splits those sentences into two different chunks, the database stores an isolated chunk that just says, "Yes, his midterms are brutal." When the AI reads that later, it won't know who "his" refers to, making the data useless.

2. The Cut-Off Problem (Technical Risk)

The Risk: Our local embedding model (all-MiniLM-L6-v2) has a strict reading limit: it can only process about 256 "tokens" (words or pieces of words) at one time. If we accidentally feed it a chunk of text that is 300 tokens long, it doesn't give us a warning or an error. It just silently chops off the extra text at the end and throws it away.

### Q4 Chunk Boundary Split the Key Answer Across Two Chunks

**Question that failed:**  Q4 Chunk Boundary Split the Key Answer Across Two Chunks  

**What the system returned:** The correct answer exists in the source documents, but the chunking process split a key sentence across two chunks. This caused important context to be missing during retrieval.

**Root cause (tied to a specific pipeline stage):**  Chunking stage  

The 500-character splitter broke a sentence between “always getting” and “positive feedback,” splitting the meaning across two chunks. As a result, chunk 10 contained the setup (“making things that your TA likes… like a creative writing class”), while chunk 11 started mid-idea with “positive feedback,” losing the subject and explanation. Because chunk 10 was not retrieved in the top results and chunk 11 began mid-sentence, the LLM only saw partial context and interpreted the fragment incorrectly.

**What you would change to fix it:**  
- Use sentence-aware chunking instead of fixed 500-character splits  
- Add stronger overlap so full semantic units are preserved across boundaries  
- Increase retrieval size (e.g., k=6 instead of k=4) to reduce missing adjacent context  
- Ensure splits do not occur mid-sentence to avoid breaking meaning across chunks  

---


## Spec Reflection

<!-- Reflect on how planning.md shaped your implementation.
     Answer both questions with at least 2–3 sentences each. -->


**One way the spec helped you during implementation:**  
The `planning.md` spec clearly defined how documents should be ingested and chunked before building the retrieval system. It originally specified a Crawl4AI-based pipeline with 1000-character chunks and 150-character overlap. This gave a clear starting structure for how the system should process documents and preserve context across chunks.

**One way your implementation diverged from the spec, and why:**  
The implementation changed the ingestion approach from Crawl4AI to `pdfplumber`, since the documents being processed were PDFs and required more reliable text extraction. The chunking strategy was also changed from 1000-character chunks with 150 overlap to 500-character chunks with 75 overlap. This was done to improve retrieval precision and make chunks more focused, even though it reduced the amount of shared context between adjacent chunks compared to the original spec.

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

This exact instruction: "Write a Python script using Crawl4AI to convert our local course files to Markdown text. Then, use LangChain's RecursiveCharacterTextSplitter to split that text into chunks of 1,000 characters with a 150-character overlap."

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


**Instance 1**

- *What I gave the AI:*  
  A description of broken text output from the ingestion pipeline using `pdfplumber` default `extract_text()`, including examples of garbled multi-column output from Rate My Professors PDFs. Asked for a fix to improve extraction quality.

- *What it produced:*  
  A custom `_page_to_text()` function using `extract_words()`, grouping words by vertical position, and sorting them left-to-right to reconstruct proper reading order based on layout instead of raw text order.

- *What I changed or overrode:*  
  The function was kept, but an additional cleanup step `_is_garbled()` was added because some PDFs still lost characters at the source due to clipping in the original file. The final pipeline became a two-step fix: better ordering + garble filtering.

Output Verification: 
1. Open your terminal, run streamlit run app.py, and make sure the webpage loads.
2. Copy and paste your 5 Test Questions from the Evaluation Plan table directly into the chat box. Verify that the answers match your expected answers perfectly and that the AI refuses to answer Question 5 (the Chemistry question) without hallucinating.

- *What I gave the AI:*  
  A debugging case where a Reddit Agile Project Management thread was missing from retrieval results. Provided details about the ad-skipping logic failing when encountering deleted usernames.

- *What it produced:*  
  A diagnosis that the skip logic failed because the pattern did not handle “[deleted]” accounts. It proposed updating the regex to include “[deleted]” and similar username formats so the ad skip would terminate correctly.

- *What I changed or overrode:*  
  The fix was accepted, but the stopping condition was made stricter than the initial suggestion to avoid false positives. The final version required both a valid username pattern and a timestamp format to confirm the end of an ad block.
