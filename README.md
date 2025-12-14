## 📚 AI Learning Companion Backend

This project is a high-performance, asynchronous backend service designed to facilitate personalized learning from document content. It leverages a modern data stack, including vector embeddings and Retrieval-Augmented Generation (RAG), to transform user-uploaded PDFs into interactive, quiz-generating study material.

### 🌟 Key Features

* **Document Ingestion:** Handles PDF uploads, extracts text, chunks data, generates embeddings, and indexes them using FAISS.
* **Intelligent Q&A/Summarization:** Uses RAG to ground LLM responses in the uploaded document content, providing accurate, context-aware answers and summaries.
* **Automated Quiz Generation:** Dynamically generates multiple-choice questions (MCQs) from document content.
* **Asynchronous Data Persistence:** Stores quiz questions and user attempt history in a PostgreSQL database using asynchronous methods.

### 🏗️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Backend API** | FastAPI | High-speed, modern Python framework for building REST APIs. |
| **Database** | PostgreSQL (via Supabase) | Primary data store for quizzes and user attempt history. |
| **Asynchronous ORM** | SQLAlchemy (Async) + `asyncpg` | Manages database connections and persistent data modeling. |
| **Large Language Model (LLM)** | Groq (Llama-3.3-70B) | Powers content summarization and intelligent quiz generation. |
| **Vector Indexing** | FAISS | In-memory library for efficient similarity search (Retrieval component of RAG). |
| **Cloud Storage** | AWS S3 | Stores raw PDF files after upload. |
| **ML/Embeddings** | Sentence Transformers/TensorFlow | Used for generating semantic vector embeddings from text chunks. |

### 🧠 System Architecture (RAG Flow)

The system follows a standard RAG pattern for generating contextual information:

1.  **Ingestion:** A PDF is uploaded, chunked, embedded, and stored in a **FAISS vector index** (Retrieval component).
2.  **Quiz Generation/Query:** A request hits the endpoint (e.g., "Generate 5 MCQs").
3.  **Retrieval:** Relevant text chunks are retrieved from the FAISS index based on the query/topic.
4.  **Generation:** The retrieved text chunks are passed as context to the **Groq LLM**, which generates a grounded answer or quiz. 
5.  **Persistence:** Generated MCQs are saved to the PostgreSQL database (`mcqs` table).

---

### 🗺️ API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health check. |
| `POST` | `/upload` | Upload a PDF to S3 and return the S3 key. |
| `POST` | `/ingest` | Process an S3 document: chunk, embed, and index it into FAISS. |
| `POST` | `/query` | Perform RAG-based Q&A or summarization against indexed documents. |
| `POST` | `/quiz/generate` | Generates MCQs from indexed documents (requires database access). |
| `POST` | `/quiz/submit` | Records a user's quiz attempt and saves it to the `attempts` table. |

### 🤝 Contributing

Contributions, issues, and feature requests are welcome!
