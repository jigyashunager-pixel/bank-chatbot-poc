import os
import json
from typing import Annotated, List, TypedDict
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from qdrant_storage import search_documents
from duckduckgo_search import DDGS
from langchain_groq import ChatGroq

# Initialize the current-gen lightning fast Groq LLM model
llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0.2)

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
            # Handle if it's already a dictionary or needs JSON parsing
            context_data = json.loads(raw_context) if isinstance(raw_context, str) else raw_context
            if isinstance(context_data, dict):
                screen_name = context_data.get("screen_name", "AV Portal Dashboard")
                visible_table = context_data.get("visible_table_data", [])
                sync_count = context_data.get("pending_sync_count", 0)
            else:
                screen_name = str(raw_context)
        except Exception:
            screen_name = str(raw_context)

    # 2. Variable Initializations (Fixes the NameErrors completely!)
    updated_action_id = state.get("action_id", "") or ""
    updated_category = state.get("category", "") or ""
    
    # Check if a phrase triggers the variant form creation wizard loop
    is_trigger = any(cmd in last_message.lower() for cmd in ["/create", "create a variant", "new offer"])
    is_wizard = bool(state.get("is_wizard_active", False) or is_trigger)
    
    # 3. Context Gathering Layer (RAG Documents vs Live Web Search)
    additional_context = ""
    if "doc:" in last_message.lower():
        query = last_message.lower().replace("doc:", "").strip()
        additional_context = f"\n[Retrieved Context from user-uploaded PDFs]:\n{search_documents(query, session_id)}"
    elif "search:" in last_message.lower():
        query = last_message.lower().replace("search:", "").strip()
        try:
            with DDGS() as ddgs:
                results = [r['body'] for r in ddgs.text(query, max_results=2)]
            additional_context = f"\n[Retrieved Context from Web Search]:\n" + "\n\n".join(results)
        except Exception as e:
            additional_context = f"\n[Web Search Failed]: {str(e)}"

    # 4. System Prompt Formulation with live dynamic AV table data row awareness
    system_instruction = (
        f"You are the internal assistant for the AV Banking Platform administrative portal.\n"
        f"The user is viewing the screen: '{screen_name}'.\n\n"
        f"Live JSON data rows displayed directly in the user's AV viewport matrix:\n"
        f"{json.dumps(visible_table, indent=2)}\n\n"
        f"Core Business Logic Metrics:\n"
        f"- Records marked 'Ready to Sync' to the core engines: {sync_count}\n"
        f"- To see if an Action ID is pending sync, look for rows where status is 'Ready to Sync'.\n"
        f"Always answer user questions with absolute accuracy using this dataset."
    )
    
    if is_wizard:
        system_instruction += (
            f"\n\nCRITICAL: The user wants to configure a new Variant Offer.\n"
            f"Current extracted structural form properties:\n"
            f"- Action ID: '{updated_action_id if updated_action_id else 'MISSING'}'\n"
            f"- Category: '{updated_category if updated_category else 'MISSING'}'\n"
            f"If Action ID is missing, politely prompt them to supply a valid alphanumeric configuration code.\n"
            f"If Action ID is present but Category is missing, ask them to assign it to a product line category (e.g., Credit Cards, Loans).\n"
            f"Once BOTH are collected, summarize the configurations clearly and prompt them to type 'confirm' to process creation."
        )
    
    if additional_context:
        system_instruction += f"\n\nUse this retrieved document data to help fulfill requests:\n{additional_context}"

    # 5. Execute Groq Cloud LLM Handshake
    llm_inputs = [SystemMessage(content=system_instruction)] + messages
    try:
        llm_response = llm.invoke(llm_inputs)
        response_text = llm_response.content
    except Exception as e:
        response_text = f"⚠️ [LLM Core Communication Failure]: {str(e)}\n\nMake sure your GROQ_API_KEY is exported correctly in your running terminal."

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