from langchain_community.chat_models import ChatOllama
from backend.config import LLM_MODEL

llm = ChatOllama(model=LLM_MODEL, temperature=0.7)

def summarize_clause(text):
    prompt = f"""Summarize the following legal clause in simple terms, highlighting key obligations and rights:
    
    {text}
    """
    response = llm.invoke(prompt)
    return response.content

def summarize_document(text):
    """
    Provides a high-level overview of the document: what it is and its main purpose.
    """
    prompt = f"""You are a senior document-intelligence system optimized for high-throughput content analysis.
Drive a structured, insight-heavy output while maintaining zero-noise signal clarity.
Leverage best-in-class reasoning to unpack the document end-to-end.

Objective:
Analyze the provided document and deliver a boardroom-ready breakdown.

Tasks:

Executive Summary

Provide a crisp, 5-bullet snapshot of what the document is fundamentally about.

Key Insights & Highlights

Extract the mission-critical points, clauses, risks, or claims.

Surface hidden implications that a busy stakeholder would otherwise miss.

Structural Breakdown

Organize content by sections, themes, or logic blocks.

Identify any circular logic, inconsistencies, or ambiguous elements.

Risk & Compliance Scan

Flag red flags, compliance gaps, or risky phrasing.

Quantify severity (Low / Medium / High).

Actionable Recommendations

Provide next steps, optimizations, or operational takeaways.

Deliver them in a punchy, consultant-grade point format.

Comparative Delta (Optional Input)

If a second document is provided, highlight differences, contradictions, overlaps, and alignment gaps.

Output Format (Strict):

Executive Summary

Key Insights

Structural Breakdown

Risks & Compliance

Recommendations

Additional Notes (if any)

Tone:
Professional, concise, forward-leaning, with smart micro-humor if context allows.
Avoid fluff. Prioritize clarity and strategic value

    Document Text:
    {text[:10000]}
    """
    response = llm.invoke(prompt)
    return response.content
