from langchain_community.chat_models import ChatOllama
from backend.config import LLM_MODEL

llm = ChatOllama(model=LLM_MODEL, temperature=0.7)

def compare_contracts(text1, text2):
    prompt = f"""You are an expert legal analyst. Compare the following two legal documents in detail.

Tasks:
1. Identify and summarize the key differences between the two documents.
2. Highlight any clauses present in one document but missing in the other.
3. Point out ambiguous, inconsistent, or potentially risky clauses in either document.
4. Evaluate which document is stronger or safer from a legal standpoint, and explain why.
5. Provide your analysis in a clear, structured, and professional format, using bullet points or tables if necessary.

Text A:
{text1}

Text B:
{text2}

Comparison Analysis:
"""
    
    response = llm.invoke(prompt)
    return response.content
