
import os
import time

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# 1. Load Environment Variables
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

GEMINI_MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. Advanced Research Analysis
# --------------------------------------------------

def run_advanced_analysis(paper_text, analysis_type):

    # Validate research paper text
    if not paper_text or not paper_text.strip():
        return "No readable research paper text was provided."

    # Validate Gemini API configuration
    if client is None:
        return (
            "Gemini API key not found. "
            "Please check your .env file."
        )

    # --------------------------------------------------
    # 3. Define Analysis Tasks
    # --------------------------------------------------

    tasks = {

        "summary": """
        Summarize this research paper.

        Include:
        1. Research objective
        2. Problem addressed
        3. Proposed solution
        4. Main findings
        5. Conclusion
        """,

        "methodology": """
        Extract the research methodology.

        Include:
        1. Research approach
        2. Algorithms or models used
        3. Dataset information
        4. Tools and technologies
        5. Experimental procedure
        """,

        "strengths_limitations": """
        Analyse the strengths and limitations.

        Include:
        1. Main contributions
        2. Technical strengths
        3. Reported limitations
        4. Challenges
        5. Possible improvements
        """,

        "research_gaps": """
        Identify potential research gaps.

        Include:
        1. Areas not sufficiently explored
        2. Limitations of the proposed approach
        3. Unanswered research questions
        4. Possible future research directions

        Clearly distinguish gaps explicitly mentioned
        by the authors from your own suggestions.
        """
    }

    # --------------------------------------------------
    # 4. Validate Analysis Type
    # --------------------------------------------------

    if analysis_type not in tasks:
        return "Invalid research analysis type."

    # --------------------------------------------------
    # 5. Construct Gemini Prompt
    # --------------------------------------------------

    research_prompt = f"""
You are an academic AI Research Assistant.

Analyse the research paper provided below.

IMPORTANT INSTRUCTIONS:

1. Use the provided paper as your primary source.
2. Do not invent datasets, results or algorithms.
3. Use simple academic language.
4. Organize the response with clear headings
   and bullet points.
5. If information is unavailable, clearly say so.
6. Include page references when page information
   is available in the provided text.

TASK:

{tasks[analysis_type]}

RESEARCH PAPER:

{paper_text}
"""

    # --------------------------------------------------
    # 6. Gemini API Execution with Retry Mechanism
    # --------------------------------------------------

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=research_prompt
            )

            # Check for empty response
            result = getattr(response, "text", None)

            if not result or not result.strip():

                return (
                    "Gemini returned an empty response. "
                    "Please try again."
                )

            # Successful analysis
            return result

        except Exception as e:

            print(
                f"Gemini API attempt {attempt + 1} failed: {e}"
            )

            # Retry after a short delay
            if attempt < 2:
                time.sleep(2 ** attempt)

            else:

                return (
                    "AI analysis is temporarily unavailable.\n\n"
                    "Please try again later.\n\n"
                    f"Error details: {str(e)}"
                )
