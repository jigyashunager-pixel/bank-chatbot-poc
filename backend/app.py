import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_core.messages import HumanMessage
from agent import bot_app
from qdrant_storage import index_pdf_document
from database import SessionLocal
from models import ActionModel
from sqlalchemy.orm import joinedload

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:5173",
            "http://127.0.0.1:5173"  # browser's exact origin
        ],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

SESSION_STORAGE = {}
UPLOAD_FOLDER = './temp_uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "")
    session_id = data.get("session_id", "user_1")
    page_context = data.get("page_context", "Main Dashboard")

    if session_id not in SESSION_STORAGE:
        SESSION_STORAGE[session_id] = {
            "messages": [], "page_context": page_context,
            "action_id": "", "category": "", "is_wizard_active": False, "session_id": session_id
        }

    state = SESSION_STORAGE[session_id]
    state["page_context"] = page_context

    if state["is_wizard_active"]:
        if not state["action_id"] and any(char.isdigit() for char in user_message):
            state["action_id"] = user_message.strip()
        elif state["action_id"] and not state["category"]:
            state["category"] = user_message.strip()

    state["messages"].append(HumanMessage(content=user_message))
    final_output = bot_app.invoke(state)
    SESSION_STORAGE[session_id] = final_output

    return jsonify({
        "reply": final_output["messages"][-1].content,
        "action_id": final_output["action_id"],
        "category": final_output["category"],
        "is_wizard_active": final_output["is_wizard_active"]
    })

@app.route("/api/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    session_id = request.form.get("session_id", "user_1")
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if file and file.filename.endswith('.pdf'):
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)
        
        # Index document directly into our local Qdrant collection instance
        index_pdf_document(file_path, session_id)
        return jsonify({"success": f"Successfully parsed '{file.filename}' and stored vectors in Qdrant."})
    
    return jsonify({"error": "Only PDF files supported for this basic proof-of-concept step."}), 400

@app.route("/api/dashboard-data", methods=["GET"])
def get_dashboard():
    # spin up a dedicated transaction thread with Oracle
    db = SessionLocal()
    try:
        actions = db.query(ActionModel).options(joinedload(ActionModel.variants)).all()

        output_list = []
        for action in actions:
            for variant in action.variants:
                output_list.append(
                    {
                        "action_id": action.action_id,
                        "status": action.status,
                        "variant_name": variant.variant_name,
                        "category": variant.category
                    }
                )
        
        return jsonify(output_list)
    
    except Exception as e:
        return jsonify({"error": f"Database transaction failed: {str(e)}"}), 500
    
    finally:
        db.close()


if __name__ == "__main__":
    app.run(port=5000, debug=True)