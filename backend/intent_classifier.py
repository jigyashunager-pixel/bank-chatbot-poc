import os
import numpy as np
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage

# 1. Initialize local embedding model and the strict Groq analyst
embeddings_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
llm_analyst = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0.0)

# 2. Mock Centroids (In production, replace with averages of your historical dataset)
MOCK_MARKETING_CENTROID = np.random.uniform(-0.1, 0.1, size=(384,))
MOCK_UTILITY_CENTROID = np.random.uniform(-0.1, 0.1, size=(384,))

def calculate_cosine_similarity(v1, v2):
    """Calculates vector closeness between the template and historical baselines."""
    dot_product = np.dot(v1, v2)
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    if not norm_v1 or not norm_v2:
        return 0.0
    return float(dot_product / (norm_v1 * norm_v2))

def evaluate_template_intent(template_body: str, button_text: str = "") -> str:
    """Analyzes text word-by-word via LLM to determine Marketing vs Utility intent."""
    
    # Generate the vector for the new template and score it against history
    template_vector = embeddings_model.embed_query(template_body)
    m_score = calculate_cosine_similarity(template_vector, MOCK_MARKETING_CENTROID)
    u_score = calculate_cosine_similarity(template_vector, MOCK_UTILITY_CENTROID)
    
    # Convert math scores to readable percentages
    base_m_pct = max(0.0, min(100.0, (m_score + 1) * 50))
    base_u_pct = max(0.0, min(100.0, (u_score + 1) * 50))
    
    # Enforce strict Markdown layout & structural rules
    analysis_prompt = (
        f"You are an expert NLP Linguistic Auditor specialized in WhatsApp Business banking compliance.\n"
        f"Analyze the following message text and button text at a deep token and structural level.\n\n"
        
        f"MESSAGE TO AUDIT:\n"
        f"\"\"\"\n{template_body}\n\"\"\"\n"
        f"BUTTON TEXT: '{button_text}'\n\n"
        
        f"HISTORICAL ANCHOR BASELINES (FAISS Vector Alignments):\n"
        f"- Marketing Vector Closeness: {base_m_pct:.1f}%\n"
        f"- Utility Vector Closeness: {base_u_pct:.1f}%\n\n"
        
        f"CRITICAL FORMATTING RULES:\n"
        f"1. Do NOT merge bullet points or write long inline strings wrapped with dashes.\n"
        f"2. Put each item on a brand new line using standard markdown bullet syntax (*).\n"
        f"3. Keep descriptions extremely short, direct, and scannable.\n"
        f"4. Always output the Final Intent Percentages using a clean Markdown Table.\n\n"
        
        f"EXPECTED OUTPUT SPECIFICATION TEMPLATE:\n"
        f"### 🪙 Word-Level High Impact Tokens\n"
        f"* **'token_1'**: CATEGORY $\\rightarrow$ Short definition.\n"
        f"* **'token_2'**: CATEGORY $\\rightarrow$ Short definition.\n\n"
        
        f"### 📝 Sentence-by-Sentence Intent Mapping\n"
        f"* \"Full Sentence Line 1\": CATEGORY $\\rightarrow$ Short justification.\n"
        f"* \"Full Sentence Line 2\": CATEGORY $\\rightarrow$ Short justification.\n\n"
        
        f"### 📊 Final Weighted Intent Percentages\n"
        f"| Intent Category | Percentage Weight |\n"
        f"| :--- | :--- |\n"
        f"| **Marketing** | X% |\n"
        f"| **Utility** | Y% |\n"
        f"| **Authentication** | Z% |\n\n"
        f"**Linguistic Verdict:** A single sentence concluding the operational compliance categorization."
    )
    
    try:
        response = llm_analyst.invoke([SystemMessage(content=analysis_prompt)])
        return response.content
    except Exception as e:
        return f"⚠️ Automated Granular Analysis Engine Failure: {str(e)}"