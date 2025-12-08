from langchain_community.llms import Ollama

def generate_contract(topic, details):
    """
    Generates a full legal contract based on the topic and specific details provided.
    """
    llm = Ollama(model="mistral")
    
    prompt = f"""You are an expert legal drafter. Draft a professional, legally binding contract based on the following requirements.

    Contract Type: {topic}
    Key Details & Requirements:
    {details}

    Instructions:
    1. Structure the contract with standard sections:
       - Title & Date
       - Parties Involved
       - Scope of Work / Agreement
       - Payment / Consideration
       - Term & Termination
       - Confidentiality (if applicable)
       - Governing Law
       - Signatures
    2. Use professional legal language but keep it clear.
    3. Incorporate ALL the "Key Details" provided above.
    4. Leave placeholders like [DATE] or [NAME] only if specific info wasn't provided.
    
    Output:
    Provide ONLY the full contract text. Do not include introductory or concluding remarks.
    """
    
    return llm.invoke(prompt)
