# RAG Website Q&A System

A Retrieval-Augmented Generation (RAG) system that allows you to ask questions about content from websites. This project uses LangChain, Google Gemini API, and Chroma vector database.

## Project Structure

```
rag-website-qa/
├── indexing.py          # Vector store setup and document indexing
├── rag_agent.py         # RAG agent with dynamic prompt context injection
├── rag_chain.py         # Alternative RAG agent with tool-based retrieval
├── .env                 # Environment variables (API keys)
├── chroma_langchain_db/ # Vector database storage
└── README.md            # This file
```

## Files Overview

### `indexing.py`
**Purpose**: Handles document loading, chunking, and vector store creation.

**Key Function**: `build_vector_store(url)`
- Loads and parses HTML from a given URL
- Chunks documents into 1000-character segments with 200-character overlap
- Stores chunks as vectors in Chroma database
- Returns: (vector_store, model)

**Features**:
- Flexible URL parameter (defaults to Lilian Weng's agent blog post)
- Uses BeautifulSoup to extract relevant content (titles, headers, content)
- Resets collection on each run to avoid mixing data from different URLs
- Embeds using Google's `models/embedding-001`

### `rag_agent.py`
**Purpose**: Implements RAG agent with dynamic prompt middleware.

**Approach**: Uses middleware to inject retrieved context directly into system prompts

**Key Components**:
- `prompt_with_context()`: Retrieves similar documents and injects them into the system message
- Agent processes: User query → Retrieve context → Generate response with context
- Test query: "What is task decomposition?"

### `rag_chain.py`
**Purpose**: Alternative RAG agent implementation using tool-based architecture.

**Approach**: Uses LangChain agent tools for explicit retrieval

**Key Components**:
- `retrieve_context()`: Tool that searches vector store and returns relevant documents
- Agent can iteratively call tools to refine queries
- Test query: Multi-step question about task decomposition and its extensions

## Setup & Installation

### Prerequisites
- Python 3.8+
- Google API Key (with Gemini access)
- Virtual environment

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install langchain langchain-community langchain-core langchain-chroma langchain-google-genai streamlit python-dotenv beautifulsoup4
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```
GOOGLE_API_KEY=your_api_key_here
```

### 3. Run the System

**Option 1: rag_agent.py (Middleware-based)**
```bash
python rag_agent.py
```

**Option 2: rag_chain.py (Tool-based)**
```bash
python rag_chain.py
```

**Option 3: Custom URL with indexing.py**
```bash
python indexing.py
```

## Execution Flow

### rag_agent.py Flow
```
rag_agent.py runs
  ↓
Calls build_vector_store() [from indexing.py]
  ↓
indexing.py:
  - Loads .env credentials
  - Initializes Gemini model (gemini-1.5-flash)
  - Initializes embeddings (models/embedding-001)
  - Creates Chroma vector store
  - Downloads and chunks website content
  - Indexes chunks
  ↓
Returns to rag_agent.py
  ↓
Creates agent with dynamic_prompt middleware
  ↓
Executes test query with context injection
```

### rag_chain.py Flow
```
rag_chain.py runs
  ↓
Calls build_vector_store() [from indexing.py]
  ↓
[Same indexing process as above]
  ↓
Returns to rag_chain.py
  ↓
Creates agent with retrieve_context tool
  ↓
Executes test query (agent can iteratively call tool)
```

## Key Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **LLM** | Google Gemini 1.5 Flash | Language understanding & generation |
| **Embeddings** | Google Embeddings API | Convert text to vectors |
| **Vector DB** | Chroma | Store & retrieve vectors |
| **Web Scraping** | BeautifulSoup | Extract HTML content |
| **Framework** | LangChain | RAG orchestration |

## API Models Used

- **Language Model**: `gemini-1.5-flash` (cost-effective, good for RAG)
- **Embeddings Model**: `models/embedding-001` (Google's standard embedding)

## Configuration Details

### Document Chunking
- **Chunk size**: 1000 characters
- **Chunk overlap**: 200 characters
- **Purpose**: Balance context preservation with granular retrieval

### Vector Similarity Search
- **Top K results**: 2-4 documents (configurable)
- **Purpose**: Retrieve most relevant chunks for context injection

### Supported Website Content
- Blog posts with `post-title`, `post-header`, `post-content` classes
- Generic classes: `content`, `main`
- Any custom HTML structure (modify BeautifulSoup strainer in indexing.py)

## Customization

### Change the Website URL
In `rag_agent.py` or `rag_chain.py`, modify the query or call:
```python
vector_store, model = build_vector_store(url="https://your-url.com")
```

### Adjust Chunking Parameters
In `indexing.py`, modify:
```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,      # Increase for longer context
    chunk_overlap=300,    # Increase for more overlap
    add_start_index=True,
)
```

### Change Model
In `indexing.py`, modify:
```python
model = init_chat_model("google_genai:gemini-1.5-pro")  # More powerful, higher cost
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "API Key not found" | Ensure `.env` has `GOOGLE_API_KEY=...` |
| "Locked Database" error | Vector store runs in-memory by default; clear `chroma_langchain_db/` if persisting data |
| "Model not found" | Check Gemini API access and billing |
| "No content retrieved" | Adjust BeautifulSoup strainer classes for your website |

## Future Enhancements

- [ ] Streamlit UI for interactive queries
- [ ] Support multiple documents/URLs
- [ ] Persistent vector database with update capability
- [ ] User feedback loop for retrieval ranking
- [ ] Multi-language support
- [ ] Cost tracking for API calls

## License

Open source - customize as needed.

## Notes

- **main.py** was removed to separate concerns; indexing and agents now have clear dependencies
- Both `rag_agent.py` and `rag_chain.py` are functional RAG implementations with different architectures
- Choose middleware-based (rag_agent.py) for simpler workflows or tool-based (rag_chain.py) for complex multi-step reasoning
