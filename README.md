# AI Research Assistant

An intelligent, AI-powered research assistant built with **Python and Streamlit** that helps researchers analyze academic papers, extract meaningful insights, compare research publications, discover related literature, and visualize relationships between research topics.

The application combines Natural Language Processing (NLP), Machine Learning (ML), semantic search, and Generative AI to make academic research faster, smarter, and more efficient.

## 🚀 Key Features

### 1. PDF Research Paper Analysis
- Upload and process multiple PDF research papers.
- Extract text and document content.
- Calculate document statistics, including pages and word counts.
- Generate automatic summaries.
- Extract important keywords and research topics.

### 2. AI-Powered Research Overview
- Get an overview of uploaded research papers.
- Identify important research themes.
- Explore key findings and relevant information.
- View research statistics through interactive dashboards.

### 3. Ask Questions About Research Papers
- Ask questions based on uploaded research documents.
- Retrieve relevant information from research content.
- Generate contextual answers using document retrieval.
- Explore supporting source information.

### 4. Research Paper Comparison
- Compare two research papers.
- Calculate semantic similarity.
- Identify common and unique keywords.
- Generate summaries for individual papers.
- Generate AI-powered comparison insights.

### 5. Advanced NLP Analysis
- Perform Natural Language Processing on extracted research content.
- Identify named entities.
- Extract noun phrases.
- Analyze sentences and processed words.
- Explore linguistic information from research papers.

### 6. Machine Learning Research Classification
- Predict research categories using machine learning.
- Identify the likely subject area of research papers.
- Display classification results and model information.

### 7. Semantic Search
- Search research papers using natural-language queries.
- Retrieve semantically relevant document sections.
- Discover related information beyond exact keyword matching.
- Improve research exploration through meaning-based retrieval.

### 8. Advanced Research Analysis
- Perform AI-powered research analysis.
- Generate deeper insights from research content.
- Explore different analysis types.
- Support more comprehensive academic investigation.

### 9. Research Report Generator
- Generate downloadable PDF research reports.
- Export research information into Excel.
- Organize research findings into structured reports.
- Support convenient sharing and documentation.

### 10. Advanced AI Research Intelligence
- Analyze multiple research papers together.
- Generate cross-paper research insights.
- Identify common research themes.
- Support broader research understanding.

### 11. AI Research Discovery
- Explore research literature.
- Generate literature discovery insights.
- Identify connections between selected papers.
- Support literature review activities.

### 12. Research Knowledge Graph
- Visualize connections between research papers and keywords.
- Identify common research topics.
- Explore paper-to-keyword relationships.
- Display keyword frequency and paper connectivity.
- Download graph relationship data as CSV.
- Explore shared and paper-specific keywords.

### 13. Research Project Management
- Save research projects.
- View saved projects.
- Load previously saved research projects.
- Export project data as ZIP files.
- Delete saved research projects.
- Continue research without starting from scratch.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| Scikit-learn | Machine learning and similarity analysis |
| NLP libraries | Text processing and linguistic analysis |
| Gemini API | AI-powered research capabilities |
| PyPDF / PDF processing tools | Research paper text extraction |
| ReportLab | PDF report generation |
| OpenPyXL | Excel report generation |

## 📁 Project Structure

```text
AI_Research_Assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .env
│
├── src/
│   ├── pdf_processor.py
│   ├── text_engine.py
│   ├── retrieval.py
│   ├── nlp_engine.py
│   ├── ml_engine.py
│   ├── advanced_research.py
│   ├── comparison_engine.py
│   ├── semantic_engine.py
│   └── ...
│
├── data/
│   └── ...
│
├── saved_projects/
│   └── ...
│
└── ...
```

*Note: The structure above is illustrative. Keep the actual filenames and folders from your project.*

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/ai-research-assistant.git
```

### Step 2: Navigate to the Project Folder

```bash
cd ai-research-assistant
```

### Step 3: Create a Virtual Environment

Windows:

```powershell
python -m venv myenv
```

### Step 4: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\myenv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure API Credentials

If your project uses the Gemini API, create a `.env` file in the project root and configure your API key.

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Use the variable name expected by your project's configuration. Never upload your actual API key or `.env` file to GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📊 Application Capabilities

| Module | Functionality |
|---|---|
| PDF Processing | Extract research paper content |
| Research Overview | Summarize and understand documents |
| Document Q&A | Ask questions about uploaded papers |
| Paper Comparison | Compare research publications |
| NLP Analysis | Extract linguistic insights |
| ML Prediction | Classify research categories |
| Semantic Search | Find meaning-based document matches |
| Advanced Analysis | Generate research insights |
| Report Generator | Export PDF and Excel reports |
| AI Research Intelligence | Analyze multiple papers |
| Literature Discovery | Explore related research |
| Knowledge Graph | Visualize research relationships |
| Project Management | Save, load, export and delete projects |

## 🎯 Use Cases

- Academic research and literature reviews.
- University and college research projects.
- Research paper summarization.
- Comparing scientific publications.
- Discovering research gaps and common themes.
- Exploring relationships between research topics.
- Organizing and managing research projects.
- Supporting students, researchers, and academics.

## 🔒 Security and API Configuration

- Store API keys in environment variables.
- Do not commit `.env` files or private credentials.
- Review uploaded documents before sharing generated reports.
- AI-generated insights should be checked against original research papers.

## 🔮 Future Enhancements

Potential future improvements include:

- Research gap identification.
- Citation and reference analysis.
- Automatic bibliography generation.
- Research trend analysis.
- Advanced multi-document question answering.
- More sophisticated knowledge graph exploration.
- Research collaboration and sharing.
- Cloud-based project storage.
- Additional AI model integrations.

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Submit a pull request.

## 📄 License

This project is available for educational and research purposes.

Choose and add an appropriate open-source license, such as the MIT License, before publishing if you intend to permit reuse and modification.

## 👨‍💻 Author

**Your Name**

GitHub: [https://github.com/YOUR-USERNAME](https://github.com/)

---

⭐ If you find this project useful, consider giving the repository a star!

**AI Research Assistant — Making Academic Research Smarter with AI.**
