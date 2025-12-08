import json
import re
from langchain_community.llms import Ollama

def analyze_risk(text):
    """
    Analyzes the contract text for risks, provides a score, and offers negotiation suggestions.
    Returns a JSON object with the analysis.
    """
    llm = Ollama(model="mistral")
    
    prompt = f"""You are an expert legal risk analyst. Analyze the following contract text and provide a structured risk assessment.

    Instructions:
    1. Identify 3-5 high or medium risk clauses (e.g., Indemnity, Liability, Termination, Payment, IP).
    2. Assign an "Overall Risk Score" from 0 (Safe) to 100 (Extremely Risky).
    3. For each risky clause, provide:
       - The exact text of the clause.
       - Why it is risky (Risk Reason).
       - A "Negotiation Tip" (Counter-argument).
       - A "Better Version" (Revised clause text that favors the user).
    
    Output Format:
    Provide ONLY valid JSON in the following format, with no markdown or extra text:
    {{
        "overall_score": <number 0-100>,
        "risk_level": "<High/Medium/Low>",
        "risky_clauses": [
            {{
                "clause_topic": "<Topic, e.g., Indemnity>",
                "original_text": "<Snippet of original text>",
                "risk_reason": "<Explanation of risk>",
                "negotiation_tip": "<How to argue against it>",
                "better_version": "<Draft of a safer clause>"
            }}
        ]
    }}

    Contract Text:
    {text[:4000]}  # Limit text to avoid context window issues
    """
    
    try:
        response = llm.invoke(prompt)
        # Clean up response to ensure it's valid JSON
        json_str = re.search(r'\{.*\}', response, re.DOTALL).group()
        return json.loads(json_str)
    except Exception as e:
        # Fallback in case of parsing error
        return {
            "overall_score": 0,
            "risk_level": "Error",
            "risky_clauses": [],
            "error": str(e)
        }
