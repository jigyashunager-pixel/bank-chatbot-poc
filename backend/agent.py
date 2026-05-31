import os
import json
from typing import Annotated, List, TypedDict
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from qdrant_storage import search_documents  # Keeps your existing qdrant/faiss lookup engine intact
from duckduckgo_search import DDGS
from langchain_groq import ChatGroq
from intent_classifier import evaluate_template_intent


# Initialize the current-gen lightning fast Groq LLM model (temperature 0.0 for maximum consistency)
llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0.0)

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    page_context: str
    action_id: str
    category: str
    is_wizard_active: bool
    session_id: str

def supervisor_node(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1].content if messages else ""
    session_id = state.get("session_id", "default")
    
    # 1. Safely parse and unpack the incoming page_context object from React
    raw_context = state.get("page_context", "{}")
    screen_name = "AV Portal Dashboard"
    visible_table = []
    sync_count = 0

    if raw_context:
        try:
            context_data = json.loads(raw_context) if isinstance(raw_context, str) else raw_context
            if isinstance(context_data, dict):
                screen_name = context_data.get("screen_name", "AV Portal Dashboard")
                visible_table = context_data.get("visible_table_data", [])
                sync_count = context_data.get("pending_sync_count", 0)
        except Exception:
            pass

    # 2. Variable Initializations
    updated_action_id = state.get("action_id", "") or ""
    updated_category = state.get("category", "") or ""
    
    # Check if a phrase triggers the variant form creation wizard loop
    is_trigger = any(cmd in last_message.lower() for cmd in ["/create", "create a variant", "new offer"])
    is_wizard = bool(state.get("is_wizard_active", False) or is_trigger)

    # ---------------- ⚡ INTERCEPT EVALUATION COMMAND ---------------- #
    if last_message.lower().startswith("evaluate:"):
        template_to_test = last_message[len("evaluate:"):].strip()
        
        # Run the token-by-token validation pipeline instantly
        verdict_report = evaluate_template_intent(template_to_test)
        
        # Immediate Return: Bypasses banking prompt constraints completely
        return {
            "messages": [AIMessage(content=verdict_report)],
            "is_wizard_active": False,
            "action_id": updated_action_id,
            "category": updated_category
        }
    # ----------------------------------------------------------------- #

    # 3. Context Gathering Layer (RAG Documents vs Live Web Search)
    additional_context = ""
    if "doc:" in last_message.lower():
        query = last_message.lower().replace("doc:", "").strip()
        additional_context = f"\n[Retrieved Context from user-uploaded PDFs]:\n{search_documents(query, session_id)}"
    elif "search:" in last_message.lower():
        query = last_message.lower().replace("search:", "").strip()
        try:
            with DDGS() as ddgs:
                results = [r['body'] for r in ddgs.text(keywords=query, max_results=2)]
            additional_context = f"\n[Retrieved Context from Web Search]:\n" + "\n\n".join(results)
        except Exception as e:
            additional_context = f"\n[Web Search Failed]: {str(e)}"

    # 4. Enforce Strict, Point-To-Point System Prompt Layout
    system_instruction = (
        f"You are a strict, point-to-point assistant for the AV Banking Portal.\n"
        f"Current Screen Context: '{screen_name}'.\n\n"
        
        f"LIVE DATA MATRIX (ONLY use this if the user asks a question about records, counts, or IDs):\n"
        f"{json.dumps(visible_table, indent=2)}\n\n"
        
        f"METRICS:\n"
        f"- Pending Sync Count: {sync_count}\n\n"
        
        f"CRITICAL RULES FOR RESPONSES:\n"
        f"1. Be extremely brief, blunt, and direct. Use the minimum number of words possible.\n"
        f"2. GREETINGS: If the user says 'hi', 'hello', or greets you, reply with a short greeting like 'Hello! How can I help you today?' DO NOT mention, show, or summarize the data matrix unless they explicitly asked for it.\n"
        f"3. Do not over-explain, do not add filler words, and do not summarize the table automatically.\n"
        f"4. WEB SEARCH BYPASS: If '[Retrieved Context from Web Search]' is present below, ignore your banking role and answer using ONLY that data in one short sentence."
    )
    
    if is_wizard:
        system_instruction += (
            f"\n\nWIZARD MODE ACTIVE:\n"
            f"- Current State: Action ID: '{updated_action_id or 'MISSING'}', Category: '{updated_category or 'MISSING'}'.\n"
            f"- Rule: Only ask for the single next missing property in one short sentence. Do not chat.\n"
            f"- If Action ID is MISSING, ask the user to provide the Action ID code.\n"
            f"- If Action ID is present but Category is MISSING, ask the user to provide the Category name.\n"
            f"- If both are gathered, say: 'Ready. Type confirm to create.'"
        )
    
    if additional_context:
        system_instruction += f"\n\nContext Data:\n{additional_context}"

    # 5. Execute Groq Cloud LLM Handshake
    llm_inputs = [SystemMessage(content=system_instruction)] + messages
    try:
        llm_response = llm.invoke(llm_inputs)
        response_text = llm_response.content
    except Exception as e:
        response_text = f"⚠️ [LLM Core Communication Failure]: {str(e)}"

    return {
        "messages": [AIMessage(content=response_text)],
        "is_wizard_active": is_wizard,
        "action_id": updated_action_id,
        "category": updated_category
    }

# Build and Compile the LangGraph Application
workflow = StateGraph(AgentState)
workflow.add_node("agent", supervisor_node)
workflow.add_edge(START, "agent")
workflow.add_edge("agent", END)

bot_app = workflow.compile()