
import numpy as np

from sklearn.metrics.pairwise import cosine_similarity

from src.semantic_engine import load_embedding_model
from src.text_engine import clean_text, summarize_text, keywords
from src.advanced_research import client, GEMINI_MODEL


# ==========================================================
# 1. STANDARD RESEARCH PAPER COMPARISON
# ==========================================================

def compare_papers(paper1, paper2):
    """
    Existing comparison functionality.
    Preserves semantic similarity, summaries and keywords.
    """

    text1 = clean_text(paper1["text"])
    text2 = clean_text(paper2["text"])

    if not text1.strip() or not text2.strip():
        raise ValueError("Both papers must contain extracted text.")

    summary1 = summarize_text(text1, 5)
    summary2 = summarize_text(text2, 5)

    keywords1 = keywords(text1, 20)
    keywords2 = keywords(text2, 20)

    set1 = set(word.lower() for word in keywords1)
    set2 = set(word.lower() for word in keywords2)

    common_keywords = sorted(set1.intersection(set2))
    unique1 = sorted(set1 - set2)
    unique2 = sorted(set2 - set1)

    model = load_embedding_model()

    embeddings = model.encode(
        [text1, text2],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    similarity = cosine_similarity(
        embeddings[0].reshape(1, -1),
        embeddings[1].reshape(1, -1)
    )[0][0]

    return {
        "summary1": summary1,
        "summary2": summary2,
        "keywords1": keywords1,
        "keywords2": keywords2,
        "common_keywords": common_keywords,
        "unique_keywords1": unique1,
        "unique_keywords2": unique2,
        "similarity": float(similarity)
    }


# ==========================================================
# 2. GEMINI AI COMPARISON
# ==========================================================

def run_ai_comparison(paper1_text, paper2_text):
    """
    Gemini-powered comparative research analysis.
    """

    if not paper1_text or not paper1_text.strip():
        return "First research paper contains no readable text."

    if not paper2_text or not paper2_text.strip():
        return "Second research paper contains no readable text."

    if client is None:
        return "Gemini API key not configured. Check your .env file."

    max_chars = 45000

    paper1_text = paper1_text[:max_chars]
    paper2_text = paper2_text[:max_chars]

    prompt = f"""
You are an expert academic research analyst.

Compare the following two research papers.

IMPORTANT INSTRUCTIONS:

1. Use the supplied papers as your primary sources.
2. Do not invent research findings, datasets or results.
3. Clearly distinguish reported facts from your own interpretation.
4. Use simple academic language.
5. Include page references whenever available.
6. If information is unavailable, explicitly mention it.
7. Do not assume that similar keywords mean similar research contributions.

COMPARISON REQUIREMENTS:

## 1. Research Objectives
Compare the research problems and objectives.

## 2. Research Methodologies
Compare research approaches, experimental procedures and techniques.

## 3. Algorithms and Models
Compare the algorithms, architectures and models used.

## 4. Datasets and Experimental Results
Compare datasets, evaluation metrics and reported findings.

## 5. Strengths and Limitations
Identify the technical strengths and limitations of each paper.

## 6. Research Gaps
Identify common and paper-specific research gaps.

Clearly distinguish author-reported future directions
from your own suggested research opportunities.

## 7. Overall Comparative Conclusion
Explain the main similarities, differences and
potential opportunities for further research.

PAPER 1:

{paper1_text}

PAPER 2:

{paper2_text}
"""

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response or not response.text:
            return "Gemini returned an empty comparison response."

        return response.text

    except Exception as e:
        return (
            "AI research comparison is temporarily unavailable.\n\n"
            f"Error details: {str(e)}"
        )


# ==========================================================
# 3. MULTI-PAPER RESEARCH INTELLIGENCE
# ==========================================================

def run_multi_paper_research_intelligence(papers):
    """
    Advanced Gemini-powered research intelligence
    across multiple uploaded research papers.

    Accepts:
        {
            "paper1.pdf": {"text": "..."},
            "paper2.pdf": {"text": "..."}
        }

    Also supports:
        {
            "paper1.pdf": "...",
            "paper2.pdf": "..."
        }
    """

    if not papers or len(papers) < 2:
        return (
            "Please upload at least two research papers "
            "to perform advanced research intelligence."
        )

    if client is None:
        return (
            "Gemini API key not configured. "
            "Please check your .env configuration."
        )

    max_papers = 5
    max_chars_per_paper = 12000

    selected_papers = list(papers.items())[:max_papers]

    paper_sections = []

    for filename, paper_data in selected_papers:

        if isinstance(paper_data, dict):
            paper_text = paper_data.get("text", "")
        elif isinstance(paper_data, str):
            paper_text = paper_data
        else:
            paper_text = ""

        if not isinstance(paper_text, str):
            paper_text = ""

        paper_text = paper_text.strip()

        if not paper_text:
            continue

        paper_sections.append(
            f"""
RESEARCH PAPER: {filename}

EXTRACTED CONTENT:
{paper_text[:max_chars_per_paper]}
"""
        )

    if len(paper_sections) < 2:
        return (
            "At least two uploaded papers must contain "
            "readable extracted text."
        )

    combined_papers = "\n\n".join(paper_sections)

    prompt = f"""
You are a senior academic research intelligence analyst.

Perform an in-depth comparative research analysis
of the following uploaded academic research papers.

Use only the supplied paper content as your primary evidence.

IMPORTANT ANALYSIS RULES:

1. Do not fabricate findings, datasets, citations or results.
2. Clearly distinguish reported facts from your interpretations.
3. Identify the source paper for every important observation.
4. Mention when information is unavailable.
5. Use clear, professional academic language.
6. Do not treat keyword overlap as proof of methodological similarity.
7. Do not claim that a research gap is completely unexplored
   unless the supplied evidence establishes this.
8. Distinguish author-reported limitations and future work
   from your own suggested research opportunities.

GENERATE THE FOLLOWING REPORT:

# 1. Executive Research Summary

Summarise the overall research landscape represented
by the uploaded papers.

# 2. Research Objectives and Problem Statements

For each paper, identify:
- Research problem
- Main objective
- Research questions, if available
- Intended contribution

Compare the objectives across papers.

# 3. Research Methodology Analysis

For each paper, examine:
- Research approach
- Experimental design
- Technical methods
- Implementation approach

Identify methodological similarities and differences.

# 4. Algorithms, Models and Technologies

Compare the algorithms, architectures, models,
frameworks and technologies described in the papers.

# 5. Datasets and Experimental Findings

Identify:
- Datasets used
- Evaluation metrics
- Experimental results
- Reported performance

Do not invent missing numerical results.

# 6. Research Contributions

Explain the principal contributions of each paper
and identify their significance.

# 7. Strengths and Limitations

Evaluate each paper separately.

Distinguish explicitly between:
- Limitations acknowledged by the authors
- Analytical limitations inferred from the supplied content

# 8. Cross-Paper Research Gaps

Identify:
- Common research gaps
- Paper-specific research gaps
- Unresolved technical challenges
- Areas requiring further investigation

# 9. Future Research Opportunities

Suggest practical research directions based on
the combined findings.

Clearly label these as analytical recommendations,
not as claims made by the original authors.

# 10. Comparative Research Matrix

Provide a concise comparison table covering:
- Paper
- Research objective
- Methodology
- Models or algorithms
- Main findings
- Limitations

# 11. Overall Research Intelligence Conclusion

Summarise the relationships between the papers
and identify the most promising directions
for further academic research.

# 12. Evidence and Confidence Notes

Mention where the supplied text is insufficient
to support a strong conclusion.

RESEARCH PAPERS:

{combined_papers}
"""

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response or not response.text:
            return (
                "Gemini returned an empty research "
                "intelligence response."
            )

        return response.text

    except Exception as e:

        return (
            "Advanced AI research intelligence is "
            "temporarily unavailable.\n\n"
            f"Error details: {str(e)}"
        )


# ==========================================================
# 4. AI RESEARCH DISCOVERY AND LITERATURE REVIEW
# ==========================================================

def run_literature_discovery(papers):
    """
    Gemini-powered literature discovery and review engine.

    Analyses up to five uploaded research papers.

    Generates:
    - Structured literature review
    - Recurring research themes
    - Chronological research timeline
    - Influential research contributions
    - Research gaps
    - Future research opportunities

    Accepts:
        {
            "paper1.pdf": {"text": "..."},
            "paper2.pdf": {"text": "..."}
        }

    Also supports:
        {
            "paper1.pdf": "...",
            "paper2.pdf": "..."
        }
    """

    if not papers or len(papers) < 2:
        return (
            "Please upload at least two research papers "
            "to generate a literature review."
        )

    if client is None:
        return (
            "Gemini API key not configured. "
            "Please check your .env configuration."
        )

    max_papers = 5
    max_chars_per_paper = 12000

    selected_papers = list(papers.items())[:max_papers]

    paper_sections = []

    for filename, paper_data in selected_papers:

        if isinstance(paper_data, dict):
            paper_text = paper_data.get("text", "")
        elif isinstance(paper_data, str):
            paper_text = paper_data
        else:
            paper_text = ""

        if not isinstance(paper_text, str):
            paper_text = ""

        paper_text = paper_text.strip()

        if not paper_text:
            continue

        paper_sections.append(
            f"""
SOURCE PAPER: {filename}

PAPER CONTENT:
{paper_text[:max_chars_per_paper]}
"""
        )

    if len(paper_sections) < 2:
        return (
            "At least two uploaded papers must contain "
            "readable extracted text."
        )

    combined_papers = "\n\n".join(paper_sections)

    prompt = f"""
You are an expert academic researcher,
systematic literature review specialist
and research discovery analyst.

Analyse the supplied academic research papers
and prepare a comprehensive AI-assisted
literature discovery report.

Use the supplied papers as your primary evidence.

IMPORTANT RESEARCH INSTRUCTIONS:

1. Do not invent authors, publication dates,
   journal names, citations or research findings.

2. Identify each observation using its source filename.

3. Extract publication years only when supported
   by the supplied paper content.

4. If a publication date is unavailable,
   explicitly mark it as "Year not available".

5. Distinguish author-reported findings from
   your own analytical interpretations.

6. Do not assume a contribution is influential
   based only on the supplied papers.
   Describe it as an important contribution
   within this collection unless broader evidence
   of influence is supplied.

7. Do not claim that a research gap is completely
   unexplored based only on these papers.

8. Do not fabricate references or bibliographic details.

9. Identify insufficient evidence clearly.

10. Use professional academic language
    and well-organised Markdown formatting.

GENERATE THE FOLLOWING SECTIONS:

# 1. Literature Review Overview

Provide:
- Overall research area
- Main research problems
- Scope of the supplied literature
- Number of papers analysed
- Major areas of investigation

# 2. Individual Paper Review

For every paper, identify:
- Paper title, if available
- Authors, if available
- Publication year, if available
- Research objective
- Methodology
- Main findings
- Principal contribution
- Reported limitations

Identify the source filename for each paper.

# 3. Research Theme Detection

Identify recurring themes across the papers.

For each theme, explain:
- Theme name
- Description
- Relevant source papers
- Common approaches
- Important differences

Identify themes that appear in only one paper
separately from recurring themes.

# 4. Research Trend Analysis

Analyse how research approaches,
technologies, methods and objectives
relate to one another across the supplied papers.

Identify possible emerging directions.

Do not describe something as a historical trend
unless the available publication dates
and paper content support that conclusion.

# 5. Chronological Research Timeline

Create a chronological timeline using
verified publication years from the supplied papers.

For each entry include:
- Publication year
- Paper filename or title
- Main contribution
- Research development represented

Sort entries from oldest to newest.

If dates are missing, place those papers
in a separate "Publication year unavailable" section.

# 6. Important Research Contributions

Identify the most significant contributions
within the supplied collection.

For each contribution explain:
- Source paper
- Technical or theoretical contribution
- Problem addressed
- Potential academic significance

Do not claim wider academic influence
without supporting citation or impact evidence.

# 7. Cross-Paper Comparative Analysis

Compare:
- Research objectives
- Methodologies
- Algorithms and models
- Datasets
- Evaluation methods
- Experimental findings

Highlight agreements and contradictions.

# 8. Research Gap Discovery

Identify:
- Common research gaps
- Methodological limitations
- Technical challenges
- Missing experiments
- Unanswered research questions
- Areas where evidence is insufficient

Separate author-reported gaps
from gaps inferred through your analysis.

# 9. Future Research Directions

Suggest practical research opportunities.

For each opportunity include:
- Proposed research topic
- Problem to investigate
- Possible methodology
- Expected contribution
- Relevant source papers

Clearly label these as proposed directions,
not established research findings.

# 10. Structured Literature Review Draft

Write a coherent academic literature review
based on the supplied papers.

Organise it into:
- Introduction
- Existing research approaches
- Comparative discussion
- Research limitations
- Identified research gaps
- Conclusion

Use source filenames as temporary
in-text source identifiers.

Do not invent formal citations.

# 11. Evidence and Confidence Assessment

Identify:
- Strongly supported observations
- Observations supported by limited evidence
- Missing information
- Conclusions that require additional papers
  or external bibliographic verification

# 12. Final Research Discovery Summary

Summarise the most important research themes,
contributions, gaps and future opportunities.

SOURCE RESEARCH PAPERS:

{combined_papers}
"""

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response or not response.text:
            return (
                "Gemini returned an empty literature "
                "discovery response."
            )

        return response.text

    except Exception as e:

        return (
            "AI literature discovery is temporarily "
            "unavailable.\n\n"
            f"Error details: {str(e)}"
        )
