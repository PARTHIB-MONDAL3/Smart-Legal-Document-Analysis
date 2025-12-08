from langchain_community.llms import Ollama

def extract_clause(text, clause_type):
    """
    Extracts the specific text of a requested clause type from the document.
    """
    llm = Ollama(model="mistral")
    
    prompt = f"""You are an expert legal assistant. Your task is to extract the EXACT text of a specific clause from the provided contract.

    Clause to Extract: {clause_type}
    
    Instructions:
    1. Scan the document and locate the section related to "{clause_type}".
    2. Extract the full text of that clause verbatim (word-for-word).
    3. If the clause does not exist, reply with "Clause not found in this document."
    4. Do not add any explanation or conversational text. Just the extracted clause.
    5.Provide the output (if points)in bullet points for clarity line by line.

    Contract Text:
    {text[:4000]}  # Limit text to avoid context window issues
    """
    
    return llm.invoke(prompt)
