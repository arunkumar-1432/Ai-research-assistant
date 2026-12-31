
import math
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from src.pdf_processor import extract_pdf
from src.text_engine import (
    clean_text,
    summarize_text,
    keywords,
    classify_text
)
from src.retrieval import answer_question
from src.nlp_engine import analyze_text
from src.ml_engine import predict_research_category
from src.advanced_research import run_advanced_analysis

from src.comparison_engine import (
    compare_papers,
    run_ai_comparison,
    run_multi_paper_research_intelligence,
    run_literature_discovery
)

from src.semantic_engine import (
    build_semantic_index,
    semantic_search
)

# NEW: Research Workspace
from src.project_manager import (
    save_project,
    list_projects,
    load_project,
    delete_project,
    export_project
)


# ==================================================
# PROFESSIONAL PDF REPORT GENERATOR
# ==================================================

def generate_pdf_report(papers):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=6
    )

    story = [
        Paragraph("AI RESEARCH ASSISTANT", title_style),
        Paragraph(
            "Professional Research Analysis Report",
            styles["Heading2"]
        ),
        Paragraph(
            "Generated: " + datetime.now().strftime(
                "%d %B %Y, %H:%M"
            ),
            body_style
        ),
        Spacer(1, 20),
        Paragraph("Executive Overview", heading_style),
        Paragraph(
            f"This report contains analysis of {len(papers)} "
            "uploaded research paper(s). It includes document "
            "metrics, extracted summaries and important keywords.",
            body_style
        ),
        Spacer(1, 15)
    ]

    overview_data = [
        ["Research Paper", "Pages", "Words", "Topic"]
    ]

    for name, paper in papers.items():

        text = clean_text(paper["text"])

        overview_data.append([
            Paragraph(escape(str(name)[:100]), body_style),
            str(paper.get("pages", "N/A")),
            str(len(text.split())),
            Paragraph(
                escape(str(classify_text(text))),
                body_style
            )
        ])

    overview_table = Table(
        overview_data,
        colWidths=[220, 45, 65, 110],
        repeatRows=1
    )

    overview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7),
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [colors.white, colors.HexColor("#F2F5F9")]
            )
        ])
    )

    story.append(overview_table)

    for index, (name, paper) in enumerate(
        papers.items(),
        start=1
    ):

        text = clean_text(paper["text"])

        story.append(PageBreak())

        story.append(
            Paragraph(
                f"{index}. {escape(str(name))}",
                title_style
            )
        )

        story.append(
            Paragraph("Document Information", heading_style)
        )

        details = [
            ["Metric", "Value"],
            ["Pages", str(paper.get("pages", "N/A"))],
            ["Word Count", str(len(text.split()))],
            ["Predicted Topic", str(classify_text(text))],
            ["Extraction Status", str(paper.get("status", "N/A"))]
        ]

        details_table = Table(
            details,
            colWidths=[150, 290]
        )

        details_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 7)
            ])
        )

        story.append(details_table)

        story.append(
            Paragraph("Research Summary", heading_style)
        )

        summary = summarize_text(text, 6)

        safe_summary = escape(str(summary)).replace(
            "\n", "<br/>"
        )

        story.append(
            Paragraph(safe_summary, body_style)
        )

        story.append(
            Paragraph("Important Keywords", heading_style)
        )

        extracted_keywords = keywords(text, 15)

        keyword_text = (
            ", ".join(
                escape(str(word))
                for word in extracted_keywords
            )
            if extracted_keywords
            else "No keywords identified."
        )

        story.append(
            Paragraph(keyword_text, body_style)
        )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# PROFESSIONAL EXCEL REPORT GENERATOR
# ==================================================

def generate_excel_report(papers):

    buffer = BytesIO()

    overview_rows = []
    details_rows = []

    for name, paper in papers.items():

        text = clean_text(paper["text"])

        summary = summarize_text(text, 6)
        extracted_keywords = keywords(text, 15)

        overview_rows.append({
            "Research Paper": name,
            "Pages": paper.get("pages", "N/A"),
            "Words": len(text.split()),
            "Predicted Topic": classify_text(text),
            "Keyword Count": len(extracted_keywords),
            "Extraction Status": paper.get("status", "N/A")
        })

        details_rows.append({
            "Research Paper": name,
            "Summary": str(summary),
            "Important Keywords": ", ".join(extracted_keywords)
        })

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        pd.DataFrame(overview_rows).to_excel(
            writer,
            sheet_name="Research Overview",
            index=False
        )

        pd.DataFrame(details_rows).to_excel(
            writer,
            sheet_name="Research Details",
            index=False
        )

        for worksheet in writer.sheets.values():

            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions
            worksheet.row_dimensions[1].height = 25

            for cell in worksheet[1]:

                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="17365D"
                )

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

            for column in worksheet.columns:

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column
                )

                worksheet.column_dimensions[
                    column[0].column_letter
                ].width = min(
                    max(max_length + 3, 15),
                    55
                )

                for cell in column[1:]:

                    cell.alignment = Alignment(
                        vertical="top",
                        wrap_text=True
                    )

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# RESEARCH KNOWLEDGE GRAPH ENGINE
# ==================================================

def build_research_knowledge_graph(
    papers,
    top_keywords=12,
    include_unique=False
):

    if not papers:
        raise ValueError("No research papers are available.")

    paper_keywords = {}
    keyword_paper_map = {}

    for filename, paper_data in papers.items():

        text = clean_text(paper_data.get("text", ""))

        extracted = keywords(text, top_keywords)

        normalised = []

        for word in extracted:

            word = str(word).strip()

            if word:
                normalised.append(word)

        paper_keywords[filename] = normalised

        for word in normalised:

            normalised_word = word.lower()

            if normalised_word not in keyword_paper_map:

                keyword_paper_map[normalised_word] = {
                    "display": word,
                    "papers": []
                }

            if filename not in keyword_paper_map[
                normalised_word
            ]["papers"]:

                keyword_paper_map[
                    normalised_word
                ]["papers"].append(filename)

    relationship_rows = []

    for keyword, details in keyword_paper_map.items():

        connected_papers = details["papers"]

        if not include_unique and len(connected_papers) < 2:
            continue

        for filename in connected_papers:

            relationship_rows.append({
                "Research Paper": filename,
                "Keyword": details["display"],
                "Number of Connected Papers": len(connected_papers),
                "Relationship": (
                    "Shared keyword"
                    if len(connected_papers) > 1
                    else "Paper-specific keyword"
                )
            })

    relationship_df = pd.DataFrame(relationship_rows)

    if relationship_df.empty:

        raise ValueError(
            "No keyword relationships were found. "
            "Try including unique keywords or uploading "
            "papers with more extracted content."
        )

    keyword_rows = []

    for keyword, details in keyword_paper_map.items():

        keyword_rows.append({
            "Keyword": details["display"],
            "Paper Count": len(details["papers"]),
            "Connected Papers": ", ".join(details["papers"])
        })

    keyword_summary = pd.DataFrame(keyword_rows)

    keyword_summary = keyword_summary.sort_values(
        by="Paper Count",
        ascending=False
    )

    paper_rows = []

    for filename, words in paper_keywords.items():

        shared_count = sum(
            1
            for word in words
            if len(
                keyword_paper_map.get(
                    word.lower(),
                    {"papers": []}
                )["papers"]
            ) > 1
        )

        paper_rows.append({
            "Research Paper": filename,
            "Extracted Keywords": len(words),
            "Shared Keywords": shared_count
        })

    paper_summary = pd.DataFrame(paper_rows)

    # Node positions

    paper_names = list(paper_keywords.keys())

    paper_positions = {}
    keyword_positions = {}

    paper_radius = 1.3
    keyword_radius = 2.8

    paper_count = len(paper_names)

    for index, filename in enumerate(paper_names):

        angle = (
            2 * math.pi * index / max(paper_count, 1)
        )

        paper_positions[filename] = (
            paper_radius * math.cos(angle),
            paper_radius * math.sin(angle)
        )

    graph_keywords = [
        keyword
        for keyword, details in keyword_paper_map.items()
        if include_unique or len(details["papers"]) >= 2
    ]

    graph_keywords.sort(
        key=lambda item: (
            -len(keyword_paper_map[item]["papers"]),
            item
        )
    )

    for index, keyword in enumerate(graph_keywords):

        angle = (
            2 * math.pi * index / max(len(graph_keywords), 1)
        )

        keyword_positions[keyword] = (
            keyword_radius * math.cos(angle),
            keyword_radius * math.sin(angle)
        )

    # Edges

    edge_x = []
    edge_y = []

    for keyword in graph_keywords:

        connected_papers = keyword_paper_map[
            keyword
        ]["papers"]

        for filename in connected_papers:

            x0, y0 = paper_positions[filename]
            x1, y1 = keyword_positions[keyword]

            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    figure = go.Figure()

    figure.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                width=1.5,
                color="#9CA3AF"
            ),
            hoverinfo="none",
            name="Relationships"
        )
    )

    # Paper nodes

    paper_x = []
    paper_y = []
    paper_labels = []
    paper_hover = []

    for filename, position in paper_positions.items():

        paper_x.append(position[0])
        paper_y.append(position[1])
        paper_labels.append(filename)

        paper_hover.append(
            f"<b>Research Paper</b><br>{filename}"
        )

    figure.add_trace(
        go.Scatter(
            x=paper_x,
            y=paper_y,
            mode="markers+text",
            text=paper_labels,
            textposition="bottom center",
            textfont=dict(size=10),
            marker=dict(
                size=30,
                color="#2563EB",
                line=dict(width=2, color="#FFFFFF")
            ),
            hovertext=paper_hover,
            hoverinfo="text",
            name="Research Papers"
        )
    )

    # Keyword nodes

    keyword_x = []
    keyword_y = []
    keyword_labels = []
    keyword_hover = []

    for keyword in graph_keywords:

        position = keyword_positions[keyword]
        details = keyword_paper_map[keyword]

        keyword_x.append(position[0])
        keyword_y.append(position[1])
        keyword_labels.append(details["display"])

        keyword_hover.append(
            f"<b>Keyword:</b> {details['display']}<br>"
            f"<b>Connected papers:</b> "
            f"{len(details['papers'])}<br>"
            f"<b>Sources:</b><br>"
            + "<br>".join(details["papers"])
        )

    figure.add_trace(
        go.Scatter(
            x=keyword_x,
            y=keyword_y,
            mode="markers+text",
            text=keyword_labels,
            textposition="top center",
            textfont=dict(size=9),
            marker=dict(
                size=17,
                color="#F59E0B",
                line=dict(width=1, color="#FFFFFF")
            ),
            hovertext=keyword_hover,
            hoverinfo="text",
            name="Research Keywords"
        )
    )

    figure.update_layout(
        title="Interactive Research Paper Knowledge Graph",
        template="plotly_white",
        height=700,
        hovermode="closest",
        showlegend=True,
        margin=dict(l=30, r=30, t=70, b=30),
        xaxis=dict(
            visible=False,
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            visible=False,
            showgrid=False,
            zeroline=False,
            scaleanchor="x",
            scaleratio=1
        )
    )

    return (
        figure,
        relationship_df,
        keyword_summary,
        paper_summary
    )


# ==================================================
# HELPER: LOAD A SAVED PROJECT INTO SESSION
# ==================================================

def restore_project(project_id):

    project_data = load_project(project_id)

    restored_papers = project_data.get("papers", {})

    if not isinstance(restored_papers, dict) or not restored_papers:
        raise ValueError("The saved project contains no research papers.")

    for filename, paper_data in restored_papers.items():

        if not isinstance(paper_data, dict):
            raise ValueError(
                f"Invalid paper data found for {filename}."
            )

        if not isinstance(paper_data.get("text"), str):
            raise ValueError(
                f"Missing extracted text for {filename}."
            )

    st.session_state.papers = restored_papers

    reports = project_data.get("reports", {})

    st.session_state.multi_paper_report = reports.get(
        "multi_paper_report", ""
    )

    st.session_state.multi_paper_report_files = reports.get(
        "multi_paper_report_files", []
    )

    st.session_state.literature_review_report = reports.get(
        "literature_review_report", ""
    )

    st.session_state.literature_review_report_files = reports.get(
        "literature_review_report_files", []
    )

    st.session_state.active_project_id = project_id

    # Rebuild indexes and graph after loading.
    for key in list(st.session_state.keys()):

        if key.startswith("semantic_index_"):
            st.session_state.pop(key, None)

    for key in [
        "index",
        "knowledge_graph_figure",
        "knowledge_graph_relationships",
        "knowledge_graph_keywords",
        "knowledge_graph_papers",
        "knowledge_graph_settings",
        "research_pdf_report",
        "research_excel_report"
    ]:

        st.session_state.pop(key, None)

    return project_data


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Research Assistant")

st.caption(
    "Upload research papers, explore their content, "
    "and ask questions with source-grounded answers."
)

if "active_project_id" not in st.session_state:
    st.session_state.active_project_id = None


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header("Workspace")

    st.write(
        "AI Research Assistant • PDF analysis + search + QA"
    )

    st.info(
        "Answers are grounded in uploaded documents. "
        "Check cited passages before using claims "
        "in academic work."
    )

    if st.session_state.active_project_id:

        st.success(
            "Active project: "
            + st.session_state.active_project_id
        )

    if st.button("Clear session"):

        keys_to_clear = [
            "papers",
            "index",
            "research_pdf_report",
            "research_excel_report",
            "multi_paper_report",
            "multi_paper_report_files",
            "literature_review_report",
            "literature_review_report_files",
            "knowledge_graph_figure",
            "knowledge_graph_relationships",
            "knowledge_graph_keywords",
            "knowledge_graph_papers",
            "knowledge_graph_settings",
            "active_project_id"
        ]

        for key in list(st.session_state.keys()):

            if (
                key.startswith("semantic_index_")
                or key in keys_to_clear
            ):
                st.session_state.pop(key, None)

        st.rerun()


# ==================================================
# PDF UPLOAD
# ==================================================

uploads = st.file_uploader(
    "Upload one or more research-paper PDFs",
    type=["pdf"],
    accept_multiple_files=True
)

if uploads:

    current_upload_names = [
        upload.name for upload in uploads
    ]

    previous_upload_names = list(
        st.session_state.get("papers", {}).keys()
    )

    if current_upload_names != previous_upload_names:

        papers_data = {}
        progress = st.progress(0)

        for i, upload in enumerate(uploads):

            try:

                raw = extract_pdf(
                    upload.getvalue(),
                    filename=upload.name
                )

                papers_data[upload.name] = raw

            except Exception as e:

                st.error(
                    f"Could not process {upload.name}: {e}"
                )

            progress.progress(
                (i + 1) / len(uploads)
            )

        st.session_state.papers = papers_data
        st.session_state.pop("index", None)

        # A new upload collection is a new working dataset.
        st.session_state.active_project_id = None

        for key in list(st.session_state.keys()):

            if key.startswith("semantic_index_"):
                st.session_state.pop(key, None)

        for key in [
            "knowledge_graph_figure",
            "knowledge_graph_relationships",
            "knowledge_graph_keywords",
            "knowledge_graph_papers",
            "knowledge_graph_settings",
            "multi_paper_report",
            "multi_paper_report_files",
            "literature_review_report",
            "literature_review_report_files",
            "research_pdf_report",
            "research_excel_report"
        ]:

            st.session_state.pop(key, None)


# ==================================================
# LOAD PAPERS
# ==================================================

papers = st.session_state.get("papers", {})

# Allow loading a saved project even when no PDF is uploaded.
if not papers:

    st.markdown("### Start your research workspace")

    st.write(
        "Upload research PDFs or load an existing saved project."
    )

    saved_projects = list_projects()

    if saved_projects:

        st.subheader("📂 Load an Existing Research Project")

        project_options = {
            project["project_name"]: project["project_id"]
            for project in saved_projects
        }

        selected_saved_name = st.selectbox(
            "Select saved project",
            list(project_options.keys()),
            key="empty_state_saved_project"
        )

        if st.button(
            "Load Saved Research Project",
            type="primary",
            key="empty_state_load_project"
        ):

            try:

                restore_project(
                    project_options[selected_saved_name]
                )

                st.success(
                    f"Loaded: {selected_saved_name}"
                )

                st.rerun()

            except Exception as e:

                st.error(f"Unable to load project: {e}")

    else:

        st.info(
            "No saved projects are available yet. "
            "Upload a PDF to get started."
        )

    st.stop()


# ==================================================
# SELECTED PAPER AND OVERVIEW METRICS
# ==================================================

names = list(papers.keys())

selected = st.selectbox(
    "Select a paper",
    names
)

paper = papers[selected]
cleaned = clean_text(paper["text"])

a, b, c, d = st.columns(4)

a.metric("Pages", paper.get("pages", "N/A"))
b.metric("Words", len(cleaned.split()))
c.metric("Key terms", len(keywords(cleaned, 12)))
d.metric("Predicted topic", classify_text(cleaned))


# ==================================================
# APPLICATION TABS
# ==================================================

tabs = st.tabs([
    "Overview",
    "Ask the papers",
    "Compare & analytics",
    "Extracted text",
    "NLP Analysis",
    "ML Prediction",
    "Semantic Search",
    "Advanced Research Analysis",
    "Report Generator",
    "Advanced AI Research Intelligence",
    "AI Research Discovery",
    "Research Knowledge Graph",
    "Research Workspace"
])

(
    tab1,
    tab2,
    tab3,
    tab4,
    tab5,
    tab6,
    tab7,
    tab8,
    tab9,
    tab10,
    tab11,
    tab12,
    tab13
) = tabs


# ==================================================
# TAB 1 — OVERVIEW
# ==================================================

with tab1:

    st.subheader("Research summary")
    st.write(summarize_text(cleaned, 6))

    st.subheader("Important keywords")

    st.write(
        " · ".join(keywords(cleaned, 15))
        or "Not enough text to extract keywords."
    )

    st.subheader("Document details")

    st.write(f"**File:** {selected}")

    st.write(
        f"**Extraction status:** {paper.get('status', 'N/A')}"
    )


# ==================================================
# TAB 2 — ASK THE PAPERS
# ==================================================

with tab2:

    st.subheader("Intelligent question answering")

    question = st.text_input(
        "Ask a question about the uploaded paper(s)",
        placeholder="What problem does the paper address?"
    )

    if st.button(
        "Find answer",
        type="primary",
        disabled=not question.strip()
    ):

        try:

            with st.spinner(
                "Searching research papers and generating AI answer..."
            ):

                chunks = []

                for name, item in papers.items():
                    chunks.extend(item.get("chunks", []))

                result = answer_question(question, chunks)

            st.markdown("### AI-Generated Research Answer")

            st.write(result["answer"])

            st.markdown("**Sources**")

            for source in result.get("sources", []):

                st.markdown(
                    f"### {source['file']} — Page {source['page']}"
                )

                st.metric(
                    "Semantic Similarity",
                    f"{source['similarity'] * 100:.2f}%"
                )

                st.write(source["text"])
                st.divider()

        except Exception as e:

            st.error(f"Question-answering error: {e}")


# ==================================================
# TAB 3 — COMPARE & ANALYTICS
# ==================================================

with tab3:

    st.subheader("📊 Research Paper Comparison")

    rows = []

    for name, item in papers.items():

        body = clean_text(item["text"])

        rows.append({
            "Paper": name,
            "Pages": item.get("pages", 0),
            "Words": len(body.split()),
            "Predicted topic": classify_text(body),
            "Keywords": ", ".join(keywords(body, 5))
        })

    df = pd.DataFrame(rows)

    st.subheader("1. Uploaded Paper Analytics")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    if len(df) > 1:

        st.plotly_chart(
            px.bar(
                df,
                x="Paper",
                y="Words",
                title="Document Length Comparison"
            ),
            use_container_width=True
        )

    st.divider()

    st.subheader("2. Intelligent Paper Comparison")

    if len(papers) < 2:

        st.info(
            "Upload at least two research papers to compare."
        )

    else:

        paper_names = list(papers.keys())

        col1, col2 = st.columns(2)

        with col1:

            paper1_name = st.selectbox(
                "Select First Research Paper",
                paper_names,
                index=0,
                key="compare_paper1"
            )

        with col2:

            paper2_name = st.selectbox(
                "Select Second Research Paper",
                paper_names,
                index=1,
                key="compare_paper2"
            )

        if st.button(
            "Compare Research Papers",
            type="primary"
        ):

            if paper1_name == paper2_name:

                st.warning(
                    "Please select two different research papers."
                )

            else:

                try:

                    with st.spinner(
                        "Analyzing and comparing research papers..."
                    ):

                        result = compare_papers(
                            papers[paper1_name],
                            papers[paper2_name]
                        )

                    st.success(
                        "Research Paper Comparison Completed!"
                    )

                    st.subheader("3. Semantic Similarity")

                    similarity = result["similarity"] * 100

                    st.metric(
                        "Similarity between papers",
                        f"{similarity:.2f}%"
                    )

                    st.progress(
                        max(
                            0.0,
                            min(1.0, result["similarity"])
                        )
                    )

                    st.subheader("4. Research Paper Summaries")

                    summary_col1, summary_col2 = st.columns(2)

                    with summary_col1:

                        st.markdown(f"**{paper1_name}**")
                        st.write(result["summary1"])

                    with summary_col2:

                        st.markdown(f"**{paper2_name}**")
                        st.write(result["summary2"])

                    st.subheader("5. Common Keywords")

                    st.write(
                        ", ".join(result["common_keywords"])
                        or "No common keywords identified."
                    )

                    st.subheader("6. Unique Keywords")

                    unique_col1, unique_col2 = st.columns(2)

                    with unique_col1:

                        st.markdown(
                            f"**Unique to {paper1_name}**"
                        )

                        st.write(
                            ", ".join(result["unique_keywords1"])
                            or "No unique keywords found."
                        )

                    with unique_col2:

                        st.markdown(
                            f"**Unique to {paper2_name}**"
                        )

                        st.write(
                            ", ".join(result["unique_keywords2"])
                            or "No unique keywords found."
                        )

                    comparison_metrics = pd.DataFrame({
                        "Research Paper": [
                            paper1_name,
                            paper2_name
                        ],
                        "Pages": [
                            papers[paper1_name].get("pages", 0),
                            papers[paper2_name].get("pages", 0)
                        ],
                        "Words": [
                            len(clean_text(
                                papers[paper1_name]["text"]
                            ).split()),
                            len(clean_text(
                                papers[paper2_name]["text"]
                            ).split())
                        ],
                        "Keywords": [
                            len(result["keywords1"]),
                            len(result["keywords2"])
                        ]
                    })

                    st.subheader(
                        "7. Research Comparison Visualization"
                    )

                    st.dataframe(
                        comparison_metrics,
                        use_container_width=True,
                        hide_index=True
                    )

                    for metric in ["Words", "Pages", "Keywords"]:

                        st.plotly_chart(
                            px.bar(
                                comparison_metrics,
                                x="Research Paper",
                                y=metric,
                                color="Research Paper",
                                title=f"{metric} Comparison",
                                text_auto=True
                            ),
                            use_container_width=True
                        )

                    similarity_data = pd.DataFrame({
                        "Metric": ["Semantic Similarity"],
                        "Percentage": [
                            result["similarity"] * 100
                        ]
                    })

                    st.plotly_chart(
                        px.bar(
                            similarity_data,
                            x="Metric",
                            y="Percentage",
                            range_y=[0, 100],
                            title="Semantic Similarity Between Papers",
                            text_auto=".2f"
                        ),
                        use_container_width=True
                    )

                    metric1, metric2, metric3 = st.columns(3)

                    metric1.metric(
                        "Common Keywords",
                        len(result["common_keywords"])
                    )

                    metric2.metric(
                        "Unique to Paper 1",
                        len(result["unique_keywords1"])
                    )

                    metric3.metric(
                        "Unique to Paper 2",
                        len(result["unique_keywords2"])
                    )

                except Exception as e:

                    st.error(f"Comparison error: {e}")

        st.divider()

        st.subheader("8. AI-Powered Research Comparison")

        st.write(
            "Use Gemini AI to generate a detailed academic "
            "comparison of the two selected research papers."
        )

        if st.button(
            "Generate AI Comparative Analysis",
            type="primary",
            key="generate_ai_comparison"
        ):

            if paper1_name == paper2_name:

                st.warning(
                    "Please select two different research papers."
                )

            else:

                try:

                    with st.spinner(
                        "Gemini is comparing both research papers..."
                    ):

                        ai_result = run_ai_comparison(
                            papers[paper1_name]["text"],
                            papers[paper2_name]["text"]
                        )

                    st.markdown(
                        "### AI Comparative Analysis Results"
                    )

                    st.markdown(ai_result)

                    # Preserve report for project saving.
                    st.session_state["ai_comparison_report"] = ai_result

                    st.session_state[
                        "ai_comparison_report_files"
                    ] = [paper1_name, paper2_name]

                except Exception as e:

                    st.error(f"AI comparison error: {e}")


# ==================================================
# TAB 4 — EXTRACTED TEXT
# ==================================================

with tab4:

    st.subheader("Extracted PDF text")

    st.text_area(
        "Text",
        paper["text"],
        height=500
    )


# ==================================================
# TAB 5 — NLP ANALYSIS
# ==================================================

with tab5:

    st.subheader("Natural Language Processing Engine")

    if st.button(
        "Analyze Research Paper",
        type="primary",
        key="run_nlp_analysis"
    ):

        try:

            with st.spinner("Running NLP analysis..."):

                result = analyze_text(cleaned)

            st.success("NLP Analysis Completed Successfully!")

            st.subheader("1. Tokenization")
            st.write(result["tokens"][:100])

            st.subheader("2. Cleaned and Lemmatized Words")
            st.write(result["processed_words"][:100])

            st.subheader("3. Named Entity Recognition")

            if result["entities"]:

                st.dataframe(
                    pd.DataFrame(result["entities"]),
                    use_container_width=True
                )

            else:

                st.info("No named entities detected.")

            st.subheader("4. Sentence Segmentation")

            st.write(
                f"Total sentences: {len(result['sentences'])}"
            )

            for sentence in result["sentences"][:15]:
                st.write("• " + sentence)

            st.subheader("5. Important Noun Phrases")
            st.write(result["noun_phrases"][:30])

        except Exception as e:

            st.error(f"NLP analysis error: {e}")


# ==================================================
# TAB 6 — ML PREDICTION
# ==================================================

with tab6:

    st.header("🤖 Research Paper Classification")

    st.write(
        "Enter a research paper title and abstract "
        "to predict its research category."
    )

    title = st.text_input(
        "Research Paper Title",
        key="ml_title"
    )

    abstract = st.text_area(
        "Research Paper Abstract",
        height=200,
        key="ml_abstract"
    )

    if st.button(
        "Predict Research Category",
        key="predict_category"
    ):

        if title.strip() and abstract.strip():

            try:

                text = title.strip() + " " + abstract.strip()

                result = predict_research_category(text)

                st.success("Prediction completed!")

                st.subheader("Predicted Category")
                st.title(result["category"])

                st.write(f"Model used: {result['model']}")

                if result["confidence"] is not None:

                    st.metric(
                        "Prediction confidence",
                        f"{result['confidence'] * 100:.2f}%"
                    )

            except Exception as e:

                st.error(f"Prediction error: {e}")

        else:

            st.warning(
                "Please enter both title and abstract."
            )


# ==================================================
# TAB 7 — SEMANTIC SEARCH
# ==================================================

with tab7:

    st.header("🔎 Semantic Research Paper Search")

    st.write(
        "Search your research paper using natural-language "
        "questions. The system finds passages based on meaning."
    )

    query = st.text_input(
        "Enter your search query",
        placeholder="How does the Transformer use attention mechanisms?",
        key="semantic_query"
    )

    if st.button(
        "Search Research Paper",
        type="primary",
        disabled=not query.strip(),
        key="run_semantic_search"
    ):

        try:

            with st.spinner(
                "Generating embeddings and searching passages..."
            ):

                cache_key = f"semantic_index_{selected}"

                if cache_key not in st.session_state:

                    index, metadata = build_semantic_index(
                        paper["chunks"]
                    )

                    st.session_state[cache_key] = {
                        "index": index,
                        "metadata": metadata
                    }

                saved_index = st.session_state[cache_key]

                results = semantic_search(
                    query,
                    saved_index["index"],
                    saved_index["metadata"],
                    top_k=5
                )

            st.success("Semantic search completed!")

            st.subheader("Top 5 Relevant Passages")

            if results:

                for i, result in enumerate(results, start=1):

                    with st.expander(
                        f"Result {i} | Page {result['page']}"
                    ):

                        st.write(
                            f"**Paper:** {result['filename']}"
                        )

                        st.write(
                            f"**Page:** {result['page']}"
                        )

                        st.metric(
                            "Similarity Score",
                            f"{result['similarity'] * 100:.2f}%"
                        )

                        st.write("**Relevant passage:**")
                        st.write(result["text"])

            else:

                st.info("No relevant passages found.")

        except Exception as e:

            st.error(f"Semantic search error: {e}")


# ==================================================
# TAB 8 — ADVANCED RESEARCH ANALYSIS
# ==================================================

with tab8:

    st.header("Advanced Research Analysis")

    st.write(
        "Use Gemini AI to analyse your uploaded research papers."
    )

    selected_paper = st.selectbox(
        "Select Research Paper",
        list(papers.keys()),
        key="advanced_paper"
    )

    analysis_options = {
        "Research Paper Summary": "summary",
        "Research Methodology": "methodology",
        "Strengths and Limitations": "strengths_limitations",
        "Research Gap Identification": "research_gaps"
    }

    selected_analysis = st.selectbox(
        "Select Analysis Type",
        list(analysis_options.keys()),
        key="advanced_analysis"
    )

    if st.button(
        "Generate Advanced Analysis",
        key="run_advanced_analysis"
    ):

        try:

            with st.spinner(
                "Analysing research paper with Gemini AI..."
            ):

                result = run_advanced_analysis(
                    papers[selected_paper]["text"],
                    analysis_options[selected_analysis]
                )

            st.markdown("### Analysis Results")
            st.markdown(result)

            st.session_state["advanced_analysis_report"] = result

            st.session_state[
                "advanced_analysis_report_file"
            ] = selected_paper

        except Exception as e:

            st.error(f"Advanced analysis error: {e}")


# ==================================================
# TAB 9 — PROFESSIONAL REPORT GENERATOR
# ==================================================

with tab9:

    st.header("📑 Professional Research Report Generator")

    st.write(
        "Generate downloadable PDF and Excel reports "
        "from your uploaded research papers."
    )

    st.info(
        f"Currently available research papers: {len(papers)}"
    )

    st.subheader("Report Contents")

    st.markdown(
        """
        - Research paper names and document information
        - Page count and word count
        - Predicted research categories
        - Research paper summaries
        - Important extracted keywords
        - Extraction status
        """
    )

    st.divider()

    if st.button(
        "Generate Professional Reports",
        type="primary",
        key="generate_professional_reports"
    ):

        try:

            with st.spinner(
                "Preparing professional PDF and Excel reports..."
            ):

                pdf_data = generate_pdf_report(papers)
                excel_data = generate_excel_report(papers)

                st.session_state["research_pdf_report"] = pdf_data
                st.session_state["research_excel_report"] = excel_data

            st.success(
                "Professional research reports generated successfully!"
            )

        except Exception as e:

            st.error(f"Report generation error: {e}")

    if "research_pdf_report" in st.session_state:

        st.divider()
        st.subheader("Download Your Reports")

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="📄 Download PDF Report",
                data=st.session_state["research_pdf_report"],
                file_name="AI_Research_Analysis_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with col2:

            st.download_button(
                label="📊 Download Excel Report",
                data=st.session_state["research_excel_report"],
                file_name="AI_Research_Analysis_Report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                use_container_width=True
            )


# ==================================================
# TAB 10 — ADVANCED AI RESEARCH INTELLIGENCE
# ==================================================

with tab10:

    st.header("🧠 Advanced AI Research Intelligence")

    st.write(
        """
        Analyse multiple research papers together using Gemini AI.

        Discover research relationships, compare methodologies,
        identify contributions and limitations, and explore
        potential research gaps and future opportunities.
        """
    )

    st.divider()

    st.subheader("1. Select Research Papers")

    st.info(
        "Select at least two papers. The current analysis "
        "supports up to five papers at a time."
    )

    available_papers = list(papers.keys())

    selected_research_papers = st.multiselect(
        "Choose papers for AI research intelligence",
        options=available_papers,
        default=available_papers[:min(2, len(available_papers))],
        max_selections=5,
        key="multi_research_paper_selection"
    )

    st.write(
        f"**Selected papers:** {len(selected_research_papers)}"
    )

    for filename in selected_research_papers:

        paper_text = clean_text(papers[filename]["text"])

        st.write(
            f"📄 **{filename}** — {len(paper_text.split())} words"
        )

    st.divider()

    st.subheader("2. Research Intelligence Analysis")

    st.markdown(
        """
        Gemini will analyse the selected papers and generate:

        - Executive research summary
        - Research objectives and problem statements
        - Methodology comparison
        - Algorithms, models and technologies
        - Datasets and experimental findings
        - Research contributions
        - Strengths and limitations
        - Cross-paper research gaps
        - Future research opportunities
        - Comparative research matrix
        - Overall research conclusion
        - Evidence and confidence notes
        """
    )

    if st.button(
        "🚀 Generate Advanced AI Research Intelligence",
        type="primary",
        key="run_multi_paper_intelligence",
        disabled=len(selected_research_papers) < 2
    ):

        selected_papers_data = {
            name: papers[name]
            for name in selected_research_papers
        }

        try:

            with st.spinner(
                "Gemini is analysing the selected research papers..."
            ):

                intelligence_result = (
                    run_multi_paper_research_intelligence(
                        selected_papers_data
                    )
                )

            if not isinstance(intelligence_result, str):

                st.error(
                    "The research intelligence engine returned "
                    "an invalid response."
                )

            elif intelligence_result.startswith((
                "Gemini API key not configured",
                "Advanced AI research intelligence is",
                "Please upload",
                "At least two uploaded papers"
            )):

                st.error(intelligence_result)

            else:

                st.session_state["multi_paper_report"] = (
                    intelligence_result
                )

                st.session_state["multi_paper_report_files"] = (
                    selected_research_papers
                )

                st.success(
                    "Advanced AI Research Intelligence completed!"
                )

        except Exception as e:

            st.error(f"Research intelligence error: {e}")

    if st.session_state.get("multi_paper_report"):

        st.divider()

        st.subheader(
            "3. Advanced AI Research Intelligence Report"
        )

        previous_files = st.session_state.get(
            "multi_paper_report_files",
            []
        )

        st.caption(
            "Report generated for: " + ", ".join(previous_files)
        )

        report = st.session_state["multi_paper_report"]

        st.markdown(report)

        st.divider()

        st.subheader("4. Download Research Intelligence Report")

        report_filename = (
            "Advanced_AI_Research_Intelligence_"
            + datetime.now().strftime("%Y%m%d_%H%M")
            + ".md"
        )

        st.download_button(
            label="📥 Download AI Research Intelligence Report",
            data=report,
            file_name=report_filename,
            mime="text/markdown",
            use_container_width=True,
            key="download_multi_paper_report"
        )


# ==================================================
# TAB 11 — AI RESEARCH DISCOVERY & LITERATURE REVIEW
# ==================================================

with tab11:

    st.header("🔬 AI Research Discovery & Literature Review")

    st.write(
        """
        Discover research themes, analyse academic contributions,
        explore research trends, identify research gaps and
        generate a structured literature review using Gemini AI.
        """
    )

    st.divider()

    st.subheader("1. Select Research Papers")

    st.info(
        "Select at least two papers. A maximum of five "
        "papers can be analysed together."
    )

    available_literature_papers = list(papers.keys())

    selected_literature_papers = st.multiselect(
        "Choose papers for literature discovery",
        options=available_literature_papers,
        default=available_literature_papers[
            :min(2, len(available_literature_papers))
        ],
        max_selections=5,
        key="literature_paper_selection"
    )

    st.write(
        f"**Selected papers:** {len(selected_literature_papers)}"
    )

    for filename in selected_literature_papers:

        paper_text = clean_text(papers[filename]["text"])

        st.write(
            f"📄 **{filename}** — {len(paper_text.split())} words"
        )

    st.divider()

    st.subheader("2. Literature Discovery Capabilities")

    discovery_col1, discovery_col2 = st.columns(2)

    with discovery_col1:

        st.markdown(
            """
            **Research analysis**

            - Individual paper reviews
            - Recurring research themes
            - Research trends
            - Important contributions
            - Cross-paper comparison
            - Chronological research timeline
            """
        )

    with discovery_col2:

        st.markdown(
            """
            **Academic writing and discovery**

            - Research gap identification
            - Future research opportunities
            - Structured literature review
            - Research limitations
            - Evidence assessment
            - Academic conclusion
            """
        )

    st.divider()

    st.subheader("3. Generate AI Literature Review")

    if st.button(
        "🚀 Generate AI Research Discovery Report",
        type="primary",
        key="run_literature_discovery",
        disabled=len(selected_literature_papers) < 2
    ):

        selected_papers_data = {
            name: papers[name]
            for name in selected_literature_papers
        }

        try:

            with st.spinner(
                "Gemini is reviewing the selected papers..."
            ):

                literature_result = run_literature_discovery(
                    selected_papers_data
                )

            if not isinstance(literature_result, str):

                st.error(
                    "The literature discovery engine returned "
                    "an invalid response."
                )

            elif literature_result.startswith((
                "Gemini API key not configured",
                "AI literature discovery is",
                "Please upload",
                "At least two uploaded papers"
            )):

                st.error(literature_result)

            else:

                st.session_state["literature_review_report"] = (
                    literature_result
                )

                st.session_state["literature_review_report_files"] = (
                    selected_literature_papers
                )

                st.success(
                    "AI Research Discovery completed successfully!"
                )

        except Exception as e:

            st.error(f"Literature discovery error: {e}")

    if st.session_state.get("literature_review_report"):

        st.divider()

        st.subheader("4. AI-Generated Literature Review Report")

        previous_files = st.session_state.get(
            "literature_review_report_files",
            []
        )

        st.caption(
            "Report generated for: " + ", ".join(previous_files)
        )

        literature_report = st.session_state[
            "literature_review_report"
        ]

        st.markdown(literature_report)

        st.divider()

        st.subheader("5. Download Literature Review")

        literature_filename = (
            "AI_Literature_Review_"
            + datetime.now().strftime("%Y%m%d_%H%M")
            + ".md"
        )

        st.download_button(
            label="📥 Download AI Literature Review Report",
            data=literature_report,
            file_name=literature_filename,
            mime="text/markdown",
            use_container_width=True,
            key="download_literature_review"
        )


# ==================================================
# TAB 12 — RESEARCH KNOWLEDGE GRAPH
# ==================================================

with tab12:

    st.header("🕸️ Interactive Research Knowledge Graph")

    st.write(
        """
        Explore relationships between your uploaded research papers
        and their extracted keywords. Shared keywords connect papers
        and help reveal overlapping research topics.
        """
    )

    st.info(
        "The graph is generated from extracted keywords. "
        "A connection indicates keyword overlap, not proof "
        "that two papers have the same research methodology "
        "or scientific conclusions."
    )

    st.divider()

    st.subheader("1. Graph Configuration")

    graph_col1, graph_col2 = st.columns(2)

    with graph_col1:

        graph_top_keywords = st.slider(
            "Keywords extracted per paper",
            min_value=5,
            max_value=30,
            value=12,
            step=1,
            key="graph_top_keywords"
        )

    with graph_col2:

        include_unique_keywords = st.checkbox(
            "Include paper-specific keywords",
            value=False,
            key="graph_include_unique"
        )

    st.caption(
        "When paper-specific keywords are disabled, "
        "the graph focuses on keywords appearing in "
        "at least two uploaded papers."
    )

    st.divider()

    if st.button(
        "🚀 Generate Research Knowledge Graph",
        type="primary",
        key="generate_knowledge_graph",
        disabled=len(papers) < 1
    ):

        try:

            with st.spinner(
                "Extracting keywords and building research relationships..."
            ):

                (
                    graph_figure,
                    relationship_df,
                    keyword_summary,
                    paper_summary
                ) = build_research_knowledge_graph(
                    papers,
                    top_keywords=graph_top_keywords,
                    include_unique=include_unique_keywords
                )

            st.session_state["knowledge_graph_figure"] = graph_figure

            st.session_state[
                "knowledge_graph_relationships"
            ] = relationship_df

            st.session_state[
                "knowledge_graph_keywords"
            ] = keyword_summary

            st.session_state[
                "knowledge_graph_papers"
            ] = paper_summary

            st.session_state[
                "knowledge_graph_settings"
            ] = {
                "top_keywords": graph_top_keywords,
                "include_unique": include_unique_keywords
            }

            st.success(
                "Research Knowledge Graph generated successfully!"
            )

        except Exception as e:

            st.error(f"Knowledge graph generation error: {e}")

    if "knowledge_graph_figure" in st.session_state:

        settings = st.session_state.get(
            "knowledge_graph_settings",
            {}
        )

        if (
            settings.get("top_keywords") != graph_top_keywords
            or settings.get("include_unique") != include_unique_keywords
        ):

            st.warning(
                "Your graph settings have changed. "
                "Click Generate Research Knowledge Graph "
                "to rebuild the graph."
            )

        st.divider()

        st.subheader(
            "2. Interactive Research Relationship Graph"
        )

        st.plotly_chart(
            st.session_state["knowledge_graph_figure"],
            use_container_width=True,
            key="research_knowledge_graph_plot"
        )

        st.caption(
            "Blue nodes represent research papers. "
            "Orange nodes represent extracted keywords. "
            "Lines represent paper-keyword relationships. "
            "Hover over a node to inspect its details."
        )

        relationship_df = st.session_state[
            "knowledge_graph_relationships"
        ]

        keyword_summary = st.session_state[
            "knowledge_graph_keywords"
        ]

        paper_summary = st.session_state[
            "knowledge_graph_papers"
        ]

        st.divider()

        st.subheader("3. Knowledge Graph Statistics")

        total_relationships = len(relationship_df)

        shared_keyword_count = len(
            keyword_summary[
                keyword_summary["Paper Count"] > 1
            ]
        )

        unique_keyword_count = len(
            keyword_summary[
                keyword_summary["Paper Count"] == 1
            ]
        )

        metric1, metric2, metric3, metric4 = st.columns(4)

        metric1.metric("Research Papers", len(papers))

        metric2.metric(
            "Keywords Identified",
            len(keyword_summary)
        )

        metric3.metric(
            "Shared Keywords",
            shared_keyword_count
        )

        metric4.metric(
            "Connections",
            total_relationships
        )

        st.divider()

        st.subheader("4. Most Common Research Keywords")

        if not keyword_summary.empty:

            top_keyword_data = keyword_summary.head(15)

            st.dataframe(
                top_keyword_data,
                use_container_width=True,
                hide_index=True
            )

            st.plotly_chart(
                px.bar(
                    top_keyword_data,
                    x="Keyword",
                    y="Paper Count",
                    title="Keyword Distribution Across Research Papers",
                    text_auto=True
                ),
                use_container_width=True
            )

        else:

            st.info("No keyword information is available.")

        st.divider()

        st.subheader("5. Research Paper Connection Analysis")

        st.dataframe(
            paper_summary,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("6. Paper-to-Keyword Relationships")

        st.dataframe(
            relationship_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("7. Download Knowledge Graph Data")

        csv_data = relationship_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Knowledge Graph Relationships (CSV)",
            data=csv_data,
            file_name="Research_Knowledge_Graph_Relationships.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_knowledge_graph_csv"
        )

        keyword_csv = keyword_summary.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Research Keyword Summary (CSV)",
            data=keyword_csv,
            file_name="Research_Keyword_Summary.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_knowledge_graph_keywords"
        )

    else:

        st.markdown(
            """
            ### How to use the Research Knowledge Graph

            1. Upload at least one research paper.
            2. Choose the number of keywords to extract per paper.
            3. Click **Generate Research Knowledge Graph**.
            4. Explore the paper and keyword connections.
            5. Download the relationship data as CSV.
            """
        )


# ==================================================
# TAB 13 — RESEARCH WORKSPACE
# ==================================================

with tab13:

    st.header("📁 Research Workspace")

    st.write(
        """
        Save, load, manage and export your AI research projects.

        Your extracted paper data and generated AI reports
        can be preserved and reopened later.
        """
    )

    st.divider()

    # --------------------------------------------------
    # SAVE CURRENT PROJECT
    # --------------------------------------------------

    st.subheader("1. Save Current Research Project")

    project_name = st.text_input(
        "Research Project Name",
        value="",
        placeholder="Example: AI Healthcare Research",
        key="workspace_project_name"
    )

    st.caption(
        f"Current workspace contains {len(papers)} research paper(s)."
    )

    if st.button(
        "💾 Save Research Project",
        type="primary",
        key="save_research_project"
    ):

        if not project_name.strip():

            st.warning("Please enter a project name.")

        else:

            try:

                reports = {
                    "multi_paper_report": st.session_state.get(
                        "multi_paper_report", ""
                    ),
                    "multi_paper_report_files": st.session_state.get(
                        "multi_paper_report_files", []
                    ),
                    "literature_review_report": st.session_state.get(
                        "literature_review_report", ""
                    ),
                    "literature_review_report_files": st.session_state.get(
                        "literature_review_report_files", []
                    ),
                    "ai_comparison_report": st.session_state.get(
                        "ai_comparison_report", ""
                    ),
                    "ai_comparison_report_files": st.session_state.get(
                        "ai_comparison_report_files", []
                    ),
                    "advanced_analysis_report": st.session_state.get(
                        "advanced_analysis_report", ""
                    ),
                    "advanced_analysis_report_file": st.session_state.get(
                        "advanced_analysis_report_file", ""
                    )
                }

                result = save_project(
                    project_name.strip(),
                    papers,
                    reports
                )

                st.session_state.active_project_id = (
                    result["project_id"]
                )

                st.success(result["message"])

                st.info(
                    f"Project ID: {result['project_id']}"
                )

            except Exception as e:

                st.error(f"Unable to save project: {e}")

    st.divider()

    # --------------------------------------------------
    # LIST PROJECTS
    # --------------------------------------------------

    st.subheader("2. Saved Research Projects")

    try:

        projects = list_projects()

    except Exception as e:

        projects = []

        st.error(f"Unable to retrieve projects: {e}")

    if projects:

        project_table = pd.DataFrame([
            {
                "Project Name": item["project_name"],
                "Project ID": item["project_id"],
                "Papers": item["paper_count"],
                "Created": item.get("created_at", ""),
                "Updated": item.get("updated_at", "")
            }
            for item in projects
        ])

        st.dataframe(
            project_table,
            use_container_width=True,
            hide_index=True
        )

        project_options = {
            item["project_name"]: item["project_id"]
            for item in projects
        }

        selected_project_name = st.selectbox(
            "Select a saved project",
            list(project_options.keys()),
            key="workspace_selected_project"
        )

        selected_project_id = project_options[
            selected_project_name
        ]

        selected_project = next(
            item
            for item in projects
            if item["project_id"] == selected_project_id
        )

        st.divider()

        st.subheader("3. Selected Project Information")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Uploaded Papers",
            selected_project["paper_count"]
        )

        col2.metric(
            "Project",
            selected_project["project_name"]
        )

        col3.metric(
            "Last Updated",
            selected_project.get("updated_at", "")[:10]
            or "Unknown"
        )

        st.divider()

        # --------------------------------------------------
        # LOAD PROJECT
        # --------------------------------------------------

        st.subheader("4. Load Research Project")

        if st.button(
            "📂 Load Selected Project",
            type="primary",
            key="load_selected_project"
        ):

            try:

                restore_project(selected_project_id)

                st.success(
                    f"Loaded project: {selected_project_name}"
                )

                st.rerun()

            except Exception as e:

                st.error(f"Unable to load project: {e}")

        st.divider()

        # --------------------------------------------------
        # EXPORT PROJECT
        # --------------------------------------------------

        st.subheader("5. Export Complete Research Project")

        st.write(
            "Create a ZIP archive containing the saved project "
            "metadata, paper text and saved AI reports."
        )

        if st.button(
            "📦 Prepare ZIP Export",
            key="export_selected_project"
        ):

            try:

                zip_path = export_project(
                    selected_project_id
                )

                with open(zip_path, "rb") as file:

                    zip_data = file.read()

                st.download_button(
                    label="📥 Download Research Project ZIP",
                    data=zip_data,
                    file_name=zip_path.name,
                    mime="application/zip",
                    key="download_project_zip",
                    use_container_width=True
                )

                st.success("Project ZIP archive created successfully.")

            except Exception as e:

                st.error(f"Unable to export project: {e}")

        st.divider()

        # --------------------------------------------------
        # DELETE PROJECT
        # --------------------------------------------------

        st.subheader("6. Delete Research Project")

        st.warning(
            "Deleting a project permanently removes its saved "
            "project folder and JSON data."
        )

        confirm_delete = st.checkbox(
            f"I confirm that I want to delete {selected_project_name}",
            key="confirm_project_delete"
        )

        if st.button(
            "🗑️ Delete Selected Project",
            key="delete_selected_project",
            disabled=not confirm_delete
        ):

            try:

                result = delete_project(selected_project_id)

                if (
                    st.session_state.active_project_id
                    == selected_project_id
                ):

                    st.session_state.active_project_id = None

                st.success(result["message"])

                st.rerun()

            except Exception as e:

                st.error(f"Unable to delete project: {e}")

    else:

        st.info(
            "No saved research projects found. "
            "Save your current research to get started."
        )

    st.divider()

    st.caption(
        "Research Workspace stores extracted paper data and "
        "selected AI reports. Original PDF files and generated "
        "binary PDF/Excel downloads are not included in this version."
    )
