## RAG (Retrieval-Augmented Generation)

**Definition:**  
RAG is an AI pattern where a language model first **retrieves relevant information** from external sources (documents, databases, APIs) and then **generates an answer** using that retrieved context. This improves accuracy, reduces hallucinations, and keeps responses grounded in real data.

**Common use cases:**
- Enterprise Q&A over internal documents (PDFs, wikis, policies)
- Customer support assistants using knowledge bases
- Research assistants over sources like PubMed, arXiv, or Wikipedia
- Legal/finance copilots that must cite source documents
- Chatbots that answer from private or frequently updated data


- Document loading
- text spliting - chunking (https://chunkviz.up.railway.app/ - ui example)
    - char based splitting
    - split by token
    - split by character 
    - semanting / meaninf based splitting
    - Recursive char text spliting
- **Embedding generator**
    - **Definition:** Converts each text chunk into a dense numeric vector (embedding) that captures semantic meaning.
    - **Use case:** Similar meaning text like "What is LLM?" and "Explain large language models" maps close in vector space.

- **Vector database storage**
    - **Definition:** Stores chunk embeddings with metadata (source, page, id) and enables fast nearest-neighbor search.
    - **Use case:** Retrieve top relevant chunks from thousands of PDF/wiki chunks in milliseconds.

- user asks a question
- **Query embedding**
    - **Definition:** Converts the user question into an embedding using the same embedding model.
    - **Use case:** Makes question vector directly comparable with stored document vectors.

- **Similarity search**
    - **Definition:** Finds top-k closest chunk vectors to the query vector (cosine/dot/Euclidean based).
    - **Use case:** Return the best matching policy/knowledge chunks for grounded answering.

- **Retrieval component**
    - **Definition:** Retrieval strategy that decides *how* to fetch context (similarity, MMR, multi-query, filters).
    - **Use case:** MMR reduces duplicate chunks; metadata filters limit results to one department or date range.

# RETRIVALS
- DATA SOURCE STRATEGY - WIKI, pUBMED, ARXIV
- RETIRAL STRATEGY - SIMILARITY , MMR, MULTIQURY

- BY DATA SOURCE : EXTERNAL -> API OR DATASET