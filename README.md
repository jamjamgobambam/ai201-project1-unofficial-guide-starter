# PS5 Game Discovery RAG

A retrieval-augmented generation (RAG) application for discovering and comparing PlayStation 5 games using information collected from multiple gaming sources.

The system ingests a curated corpus of PS5 recommendation documents, cleans and chunks the content, generates semantic embeddings with Sentence Transformers, stores them in ChromaDB, retrieves and reranks relevant game entries, and uses a grounded LLM to generate concise recommendations with source attribution.

---

## Overview

Information about PS5 games is spread across official catalogs, review aggregators, editorial rankings, and genre-specific recommendation lists.

This project combines information from **10 sources** into a searchable RAG system that can answer questions such as:

* What is a good co-op shooter on PS5?
* What story-driven action game should I play?
* What are some good PS5 platformers?
* What game should racing fans try?
* Which indie game has the highest critic score?

The application is designed to answer using only information retrieved from its document corpus rather than relying on the LLM's outside knowledge.

---

## Features

* Document ingestion from Markdown files
* Text cleaning and preprocessing
* One-game-per-chunk document segmentation
* Local semantic embeddings with `all-MiniLM-L6-v2`
* Persistent ChromaDB vector storage
* Cosine-similarity semantic retrieval
* Source-aware retrieval metadata
* Lightweight query-specific reranking
* Top-5 context retrieval
* Grounded generation with Llama 3.3 70B
* Programmatic source attribution
* Graceful insufficient-context handling
* Interactive Gradio interface
* Evaluation against predefined recommendation questions
* Failure-case and retrieval analysis

---

## Tech Stack

* Python
* Sentence Transformers
* `all-MiniLM-L6-v2`
* ChromaDB
* Groq API
* Llama 3.3 70B
* Gradio
* python-dotenv

### Dependencies

```text
sentence-transformers==3.4.1
chromadb>=0.6.0
groq==0.15.0
python-dotenv==1.0.1
gradio>=6.9.0
```

---

## System Architecture

```text
10 Markdown Documents
        │
        ▼
Document Ingestion
        │
        ▼
Cleaning & Preprocessing
        │
        ▼
One Game Per Chunk
        │
        ▼
all-MiniLM-L6-v2
        │
        ▼
ChromaDB Vector Store
        │
        │
User Query
        │
        ▼
Semantic Retrieval
        │
        ▼
Source-Aware Reranking
        │
        ▼
Top 5 Chunks
        │
        ▼
Groq / Llama 3.3 70B
        │
        ▼
Grounded Answer + Sources
```

The repository also includes an architecture diagram:

![RAG pipeline architecture](assets/architecture.png)

> **Note:** The implementation evolved after the original architecture was designed. The final system uses one-game-per-chunk segmentation with no overlap.

---

## Document Corpus

The RAG knowledge base contains **10 PS5-focused sources** covering broad recommendations and genre-specific game lists.

|  # | Source                                        | Type                      |
| -: | --------------------------------------------- | ------------------------- |
|  1 | PlayStation Official PS5 Catalog              | Official catalog          |
|  2 | Metacritic Best PS5 Games                     | Critic-score aggregate    |
|  3 | OpenCritic Best PS5 Games                     | Critic-score aggregate    |
|  4 | IGN Best PS5 Games                            | Editorial ranking         |
|  5 | Polygon Best PS5 Games                        | Editorial ranking         |
|  6 | Eneba Best PS5 RPGs                           | RPG guide                 |
|  7 | Eneba Best PS5 Horror Games                   | Horror guide              |
|  8 | Digital Trends Best PS5 Indie Games           | Indie guide               |
|  9 | TrueTrophies Best PS5 Open-World Games        | Open-world guide          |
| 10 | Push Square Best PS5 Online Multiplayer Games | Multiplayer / co-op guide |

The corpus intentionally mixes:

* Official descriptions
* Editorial recommendations
* Critic-score aggregates
* Genre-specific rankings

This gives the retrieval system multiple perspectives rather than depending on a single source.

---

# RAG Pipeline

## 1. Document Ingestion

`pipeline.py` loads every `.md` file in the `documents/` directory.

Each document is stored with its source filename:

```python
{
    "source": "<filename>",
    "text": "<document text>"
}
```

Keeping the source attached to every document allows chunks to remain traceable throughout retrieval and generation.

---

## 2. Cleaning

Before chunking, the pipeline removes content that could interfere with retrieval.

This includes:

* Repeated document headers
* Source metadata
* FAQ sections
* Formatting artifacts
* Excess blank lines
* Common HTML entities

One retrieval issue discovered during development involved FAQ sections.

Because many FAQ headings were written as questions, their structure closely resembled user queries and could outrank actual game entries.

Removing those sections improved the quality of retrieved results.

---

## 3. Chunking

The final chunking strategy is:

**One game entry per chunk.**

Typical chunk sizes range from approximately **120–540 characters**.

No overlap is used.

The final corpus contains:

**212 chunks across 10 documents.**

### Why the Strategy Changed

The original design used larger paragraph-based chunks.

During retrieval testing, I found that combining several games into the same chunk weakened semantic retrieval.

For example:

```text
Game A
Game B
Game C
Game D
```

inside one vector forces the embedding to represent several unrelated concepts at once.

A query such as:

```text
What is a good co-op shooter?
```

could therefore fail to rank the relevant game highly enough.

The final strategy instead creates:

```text
Game A → embedding

Game B → embedding

Game C → embedding

Game D → embedding
```

This gives each game a more focused semantic representation.

---

## 4. Embeddings

Each chunk is embedded using:

```text
all-MiniLM-L6-v2
```

from Sentence Transformers.

The model runs locally and does not require an external embedding API.

It was selected because the corpus consists primarily of short game descriptions, making a lightweight sentence-embedding model a practical choice.

---

## 5. Source-Aware Embedding Context

Before generating embeddings, the retrieval pipeline adds source-level contextual tags.

For example, a multiplayer source can include concepts such as:

```text
PS5 online multiplayer
co-op
cooperative
shooter
team multiplayer
```

while an RPG source contains terms related to:

```text
RPG
role playing
action RPG
JRPG
story focused
```

These tags are used for search embeddings while the original document text remains unchanged.

This helps provide additional domain context to semantic retrieval without modifying the text later shown to the LLM.

---

## 6. Vector Store

Embeddings are stored in a persistent ChromaDB collection:

```text
ps5_games
```

The vector store uses cosine distance.

Each stored entry contains:

```text
embedding
original text
source
chunk index
```

This allows every retrieved result to be traced back to the document it originated from.

---

# Retrieval

## Semantic Search

When a user submits a question, the query is embedded using the same MiniLM model.

For example:

```text
What is a good co-op shooter to play on PS5?
```

becomes:

```text
PS5 game recommendation
+
user query
        │
        ▼
MiniLM embedding
        │
        ▼
ChromaDB similarity search
```

ChromaDB initially retrieves a larger candidate set.

---

## Lightweight Reranking

After vector retrieval, FitFindr—

Correction: this project then performs a small rule-based reranking stage before selecting the final results.

The reranker adjusts similarity scores when query intent and document content contain particularly relevant terms.

Examples include:

```text
indie
co-op
multiplayer
shooter
platformer
racing
story-driven
```

It can also boost matching game names such as:

```text
Helldivers 2
Astro Bot
Gran Turismo 7
Disco Elysium
God of War
Stellar Blade
Hades
```

The final ranking therefore combines:

```text
Semantic Similarity
        +
Domain-Specific Signals
        ↓
Final Ranking
```

The best **5 chunks** are returned.

---

# Grounded Generation

The retrieved chunks are passed to:

```text
llama-3.3-70b-versatile
```

through the Groq API.

The system prompt explicitly instructs the model to:

1. Answer only using retrieved documents.
2. Avoid outside knowledge.
3. Avoid guessing.
4. Say when the documents do not contain enough information.
5. Reference the source associated with recommendations.
6. Keep responses concise and factual.

If the corpus cannot answer a question, the model is instructed to respond:

```text
I don't have enough information on that.
```

---

## Source Attribution

Each retrieved chunk retains its original source filename.

The application maps those filenames into readable names such as:

```text
polygon_best_ps5_games.md
        ↓
Polygon — Best PS5 Games
```

Source names are then returned separately from the generated response.

This means attribution does not depend entirely on the LLM remembering to cite a source.

The Gradio interface displays:

```text
Answer
+
Retrieved From
```

as separate outputs.

---

# Gradio Interface

The application provides a simple interface for asking PS5 recommendation questions.

Users can submit a question using either:

* The **Ask** button
* The Enter key

Example:

```text
What is a good co-op shooter to play on PS5?
```

The interface displays:

```text
Answer

Retrieved from:
• Source 1
• Source 2
• Source 3
```

---

# Evaluation

The system was evaluated using five predefined recommendation questions.

| Question                  | Expected                            | Result                                      | Retrieval | Accuracy           |
| ------------------------- | ----------------------------------- | ------------------------------------------- | --------- | ------------------ |
| Good co-op shooter?       | Helldivers 2 / Borderlands 3        | Recommended both                            | Relevant  | Accurate           |
| Story-driven action game? | God of War Ragnarök / Stellar Blade | The Last of Us Part I + God of War Ragnarök | Relevant  | Partially Accurate |
| Fun platformer?           | Astro Bot                           | Astro Bot                                   | Relevant  | Accurate           |
| Best racing game?         | Gran Turismo 7                      | Forza Horizon 5                             | Relevant  | Partially Accurate |
| Highest-rated indie game? | Disco Elysium: The Final Cut        | Disco Elysium: The Final Cut                | Relevant  | Accurate           |

The evaluation separates two different questions:

### Retrieval Quality

Did the retrieval system return relevant information?

```text
Relevant
Partially Relevant
Off-Target
```

### Response Accuracy

Did the final generated answer match the expected result?

```text
Accurate
Partially Accurate
Inaccurate
```

Separating these metrics makes it easier to determine whether a failure comes from retrieval or generation.

---

# Failure Analysis

One useful failure occurred with:

```text
What PS5 game is best for racing fans?
```

The expected answer was:

```text
Gran Turismo 7
```

but the system recommended:

```text
Forza Horizon 5
```

### Why It Happened

This was not necessarily a retrieval failure.

The vector search successfully returned relevant racing-game content.

The issue was that different sources provided different recommendations.

Some material favored Gran Turismo 7 while another source strongly recommended Forza Horizon 5.

The LLM generated an answer supported by the retrieved documents, but it did not match the predetermined expected answer.

### Potential Improvement

A future version could aggregate:

* Critic scores
* Ranking positions
* Number of source mentions
* Cross-source consensus

and incorporate those signals into reranking.

That would allow the system to answer questions involving words such as **best** using stronger evidence than semantic similarity alone.

---

# Project Structure

```text
.
├── app.py
├── pipeline.py
├── retrieval.py
├── query.py
├── planning.md
├── requirements.txt
├── .env.example
├── assets/
│   └── architecture.png
└── documents/
    ├── digitaltrends_best_ps5_indie_games.md
    ├── eneba_best_ps5_horror_games.md
    ├── eneba_best_ps5_rpgs.md
    ├── ign_best_ps5_games.md
    ├── metacritic_best_ps5_games.md
    ├── opencritic_best_ps5_games.md
    ├── playstation_ps5_catalog.md
    ├── polygon_best_ps5_games.md
    ├── pushsquare_best_ps5_online_multiplayer_games.md
    └── truetrophies_best_ps5_open_world_games.md
```

---

# Running Locally

## 1. Create a Virtual Environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## 3. Configure Groq

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_api_key_here
```

Do not commit this file.

## 4. Build the Vector Store

```bash
python retrieval.py
```

This:

1. Loads and cleans the documents.
2. Creates game-level chunks.
3. Embeds the chunks.
4. Builds the ChromaDB collection.
5. Runs the retrieval test queries.

## 5. Run the Application

```bash
python app.py
```

Open the Gradio URL displayed in your terminal.

---

# Key Design Decisions

## One Game Per Chunk

Retrieval testing showed that multi-game chunks diluted individual game embeddings.

Moving to one game per chunk improved the ability of specific recommendation queries to retrieve the intended titles.

---

## Local Embeddings

MiniLM runs locally instead of requiring a paid embedding API.

For a corpus of short game descriptions, this provides a useful balance between:

* Retrieval quality
* Speed
* Cost
* Simplicity

---

## Retrieve Broadly, Then Rerank

Instead of requesting only five vectors from ChromaDB, the retriever obtains a larger candidate set before applying domain-specific reranking.

This creates room for additional relevance signals beyond raw semantic similarity.

---

## Grounding Before Generation

The LLM does not search the corpus itself.

Retrieval happens first:

```text
Question
   ↓
Retriever
   ↓
Relevant Context
   ↓
LLM
```

This keeps retrieval and generation as separate components and makes failure analysis easier.

---

## Programmatic Attribution

Sources are collected from retrieval metadata and displayed separately.

This prevents attribution from depending entirely on model-generated text.

---

# What I Learned

This project helped me understand that building a useful RAG system involves much more than connecting a vector database to an LLM.

The largest improvements came from examining the behavior of individual pipeline stages.

In particular, retrieval testing showed that:

```text
Chunking strategy
        ↓
Embedding quality
        ↓
Retrieval quality
        ↓
Generation quality
```

Changing from multi-game chunks to one-game-per-chunk segmentation had a meaningful effect on retrieval behavior.

The project also reinforced the importance of:

* Designing evaluation questions before final testing
* Separating retrieval failures from generation failures
* Preserving source metadata
* Testing retrieved chunks directly
* Using deterministic logic when it improves reliability
* Treating an LLM as one component of a larger system

---

# Limitations

* The knowledge base contains only 10 curated sources.
* The corpus is static and does not automatically update.
* Source-specific reranking rules are manually defined.
* The evaluation set contains only five questions.
* Recommendations depend on what is represented in the collected documents.
* Semantic similarity alone does not establish cross-source consensus.
* The system does not aggregate critic scores or ranking positions.
* Retrieval behavior is optimized specifically for PS5 game discovery.

---

# Future Improvements

Potential improvements include:

* Automatically ingest new or updated sources
* Expand the evaluation dataset
* Add quantitative retrieval metrics
* Compare additional embedding models
* Add reciprocal-rank or cross-encoder reranking
* Aggregate scores across multiple review sources
* Weight recommendations using cross-source consensus
* Add query classification
* Add metadata filtering by genre
* Add persistent evaluation logging
* Add automated retrieval tests
* Support additional gaming platforms
* Add conversational memory
* Evaluate hybrid lexical + semantic search

---

# AI-Assisted Development

AI tools were used during the project as planning, implementation, debugging, and documentation assistants.

The project architecture, retrieval strategy, expected tool behavior, and evaluation questions were first documented in a project specification.

AI assistance was then used to help translate portions of that specification into implementation.

During testing, I reviewed and modified generated implementations based on observed system behavior.

Examples include:

* Changing the chunking strategy after retrieval testing
* Removing FAQ sections that interfered with semantic search
* Adding source-aware search context
* Adding reranking rules
* Strengthening grounding instructions
* Improving source attribution

The final implementation and evaluation decisions were based on direct testing of the retrieval and generation pipeline.

---

# Project Background

This project was originally developed as part of an AI engineering course project focused on retrieval-augmented generation.

I customized the project around **PS5 game discovery** and iteratively modified the initial design as retrieval testing exposed weaknesses in the original chunking and ranking strategies.

---

# Demo

The walkthrough demonstrates:

* Document ingestion
* Cleaning and chunking
* Embedding generation
* ChromaDB vector storage
* Semantic retrieval
* Reranking
* Grounded generation
* Source attribution
* Gradio interface
* Evaluation
* Failure analysis

[Watch the demo](https://www.loom.com/share/bb56bae3ee424c14a9634c415800b026)

---

## License

See the repository license for usage terms.
