# AI Research Assistant — Starter Project

A beginner-friendly, runnable foundation for an AI research assistant. It currently supports PDF text extraction, extractive summaries, keyword extraction, heuristic topic classification, TF-IDF semantic-like retrieval, source passages, multi-paper comparison and basic analytics.

> Important: the starter does **not** yet call a generative LLM, run a trained deep-learning classifier, or perform OCR. Those are planned extension steps below. TF-IDF is lexical retrieval, not true embedding-based semantic search.

## 1. Requirements

- Windows 10/11, Linux or macOS
- Python 3.10–3.12 recommended
- VS Code
- Internet connection for installing packages
- Research papers in PDF format (text-based PDFs work best)

## 2. Run on Windows (VS Code)

1. Extract `AI_Research_Assistant.zip`.
2. Open the extracted `AI_Research_Assistant` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

6. Install packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

8. Open the local URL printed in the terminal (usually `http://localhost:8501`).
9. Upload one or more text-based research-paper PDFs.

Keep the terminal running while using the dashboard. Press `Ctrl+C` in that terminal to stop it.

## 3. What each core component does

| Component | Purpose | Starter implementation |
|---|---|---|
| User interface | Upload and interact | Streamlit |
| Document processing | Extract PDF pages and chunks | PyMuPDF |
| NLP | Clean text, keywords, sentence selection | Python text processing |
| ML | Predict a broad paper category | Rule-based baseline; replace with trained scikit-learn model |
| Retrieval | Find relevant passages | TF-IDF + cosine similarity |
| Question answering | Return relevant evidence | Retrieval-based passage answer with page references |
| Analytics | Compare document length and topics | Pandas + Plotly |
| Database | Persist users, papers and sessions | Not included yet; add SQLite |
| Computer vision / OCR | Read scanned pages and figures | Extension: Tesseract + OpenCV |
| Deep learning / GenAI | Embeddings and generated answers | Extension: Sentence Transformers + LLM API |

## 4. Development roadmap: basic to advanced

### Phase 1 — Foundation (current ZIP)
- Run the Streamlit dashboard.
- Upload several PDFs.
- Check page count and extracted text.
- Review summary and keywords.
- Ask questions and inspect retrieved source passages.
- Compare papers.

### Phase 2 — Stronger document processing
- Detect scanned PDFs (pages with little or no embedded text).
- Add OCR using Tesseract (`pytesseract`) and `pdf2image` or PyMuPDF page rendering.
- Extract metadata: title, authors, abstract, year and DOI.
- Add table extraction and figure/image previews.
- Store each page and chunk with file name, page number and document ID.

### Phase 3 — NLP improvements
- Add spaCy for sentence segmentation and named-entity recognition.
- Extract author names, institutions, dates, methods, datasets and metrics.
- Add transformer-based summarization (e.g. a suitable Hugging Face model).
- Add keyword/keyphrase extraction and citation/reference parsing.
- Evaluate summaries for factual consistency; never rely on summary alone.

### Phase 4 — Machine learning
- Build a labelled dataset of paper abstracts and categories.
- Split data into train/validation/test sets (e.g. 70/15/15).
- Train TF-IDF + Logistic Regression / Linear SVM as a baseline.
- Measure precision, recall, macro-F1 and confusion matrix.
- Compare with a transformer classifier only after the baseline works.
- Save trained models with joblib and record model version.

### Phase 5 — Embedding search and RAG
- Install `sentence-transformers` and create embeddings for chunks.
- Store vectors in FAISS or Chroma, with metadata (paper, page, chunk).
- Retrieve top-k passages for a user question.
- Optionally rerank passages with a cross-encoder.
- Send only retrieved context to an LLM.
- Require answers to cite paper title and page; say “not found” when evidence is insufficient.
- Add hybrid BM25 + vector retrieval, query rewriting and multi-document retrieval.

### Phase 6 — Generative AI
- Connect an LLM provider through environment variables or a secrets manager.
- Never hardcode API keys or commit `.env` / secrets.
- Prompt the model to use only supplied context and return citations.
- Add conversation memory scoped to the current research workspace.
- Add paper comparison: research question, methods, dataset, results, limitations and future work.
- Display the retrieved evidence beside each generated answer.

### Phase 7 — Computer vision
- OCR scanned pages with Tesseract.
- Use OpenCV for image preprocessing: grayscale, denoise, threshold and deskew.
- Detect and crop figures/tables; retain page coordinates.
- For advanced work, explore layout-aware document models (for example, LayoutLM-family models).
- Treat chart interpretation as a separate feature and validate extracted values.

### Phase 8 — Persistence, security and deployment
- Add SQLite first; move to PostgreSQL for multi-user deployment.
- Add authentication and per-user document permissions.
- Validate file type and size; use safe temporary-file handling.
- Add audit logs, deletion controls and retention rules.
- Add automated tests, Docker and deployment to a trusted host.

## 5. Suggested folder structure as the project grows

```text
AI_Research_Assistant/
├── app.py
├── requirements.txt
├── README.md
├── src/
│   ├── pdf_processor.py
│   ├── text_engine.py
│   ├── retrieval.py
│   ├── ocr.py              # add in Phase 2 / 7
│   ├── embeddings.py       # add in Phase 5
│   ├── rag.py              # add in Phase 5 / 6
│   ├── classifier.py       # add in Phase 4
│   └── database.py         # add in Phase 8
├── data/
├── models/
└── tests/
```

## 6. Core modules to implement

1. **Authentication** — signup/login, hashed passwords, user-specific workspaces.
2. **Paper upload** — PDF validation, metadata and document storage.
3. **Paper summarization** — abstract, methodology, results, limitations and full-paper summary.
4. **Question answering** — retrieve passages, generate answer and show citations.
5. **Research classification** — supervised topic classification and evaluation.
6. **Semantic search** — vector embeddings, nearest-neighbour retrieval and filters.
7. **Paper comparison** — compare methods, datasets, findings and limitations.
8. **OCR and visual analysis** — scanned pages, tables and figures.
9. **Research library** — tags, notes, saved questions and history.
10. **Analytics** — topic distribution, publication years, authors and keyword trends.

## 7. Recommended next milestone

First get Phase 1 running without errors. Then add OCR and metadata extraction before adding an LLM. This order makes debugging easier and ensures that later AI answers have reliable document text and page-level sources.

## 8. Academic and responsible-use notes

- Do not fabricate citations, authors, results or DOI values.
- Keep page-level evidence attached to generated claims.
- Check copyright and institutional rules before uploading or sharing papers.
- Treat model output as research assistance, not as a substitute for reading the original paper.
