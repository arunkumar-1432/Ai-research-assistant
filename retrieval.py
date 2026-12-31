
import os

from dotenv import load_dotenv
from google import genai

from src.semantic_engine import (
    build_semantic_index,
    semantic_search
)

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client
client = genai.Client(api_key=api_key) if api_key else None

GEMINI_MODEL = "gemini-3.8-flash"


def answer_question(question, chunks, top_k=5):

    if not chunks:
        return {
            "answer": "No readable text was extracted from the uploaded documents.",
            "sources": []
        }

    if not question.strip():
        return {
            "answer": "Please enter a research question.",
            "sources": []
        }

    if client is None:
        return {
            "answer": "Gemini API key not found. Check your .env file.",
            "sources": []
        }

    try:
        # Step 1: Build semantic index
        index, metadata = build_semantic_index(chunks)

        # Step 2: Retrieve relevant passages
        results = semantic_search(
            question,
            index,
            metadata,
            top_k=top_k
        )

        if not results:
            return {
                "answer": "No relevant passages were found. Try rephrasing your question.",
                "sources": []
            }

        # Step 3: Prepare source information
        sources = []

        for result in results:
            sources.append({
                "file": result["filename"],
                "page": result["page"],
                "text": result["text"],
                "similarity": result["similarity"]
            })

        # Step 4: Prepare research context
        context_parts = []

        for i, source in enumerate(sources, start=1):
            context_parts.append(
                f"Source {i}\n"
                f"Paper: {source['file']}\n"
                f"Page: {source['page']}\n"
                f"Passage: {source['text']}"
            )

        context = "\n\n".join(context_parts)

        # Step 5: Generate an AI answer using Gemini
        prompt = f"""
You are an intelligent AI Research Assistant.

Answer the user's research question using ONLY the
research-paper passages provided below.

Instructions:
1. Give a clear and accurate answer.
2. Use simple academic language.
3. Organize the answer with suitable headings and points.
4. Do not invent facts or information.
5. If the passages do not contain enough information,
   clearly mention this limitation.
6. Include citations using the paper filename and page number.
7. Cite the relevant source immediately after the claim.

Research question:
{question}

Research-paper context:
{context}

Generate a detailed but focused answer.
"""

        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            answer = response.text

            if not answer:
                answer = "Gemini did not return a response."
    
        except Exception as e:

            answer = (
                "Gemini is temporarily unavailable.\n\n"
                "Here are the relevant research passages "
                "retrieved through semantic search:\n\n"
            )

            for i, source in enumerate(sources, start=1):
                answer += (
                    f"\n{i}. {source['file']} "
                    f"(Page {source['page']})\n"
                    f"{source['text']}\n"
                )

            answer += (
                "\nPlease try Gemini again later. "
                f"\nAPI error: {str(e)}"
            )

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        return {
            "answer": f"Question answering error: {str(e)}",
            "sources": []
        }
