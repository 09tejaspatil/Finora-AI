
import logging

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.agents.orchestrator import process_question

from backend.database import (
    init_db,
    create_conversation,
    save_chat,
    get_conversations,
    get_chat_history,
    delete_conversation,
    conversation_exists
)


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()
    yield


app = FastAPI(
    title="Finora AI",
    description="Agentic RAG-Based Financial Intelligence Assistant",
    version="2.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    conversation_id: str | None = None


# HOME ENDPOINT

@app.get("/")
def home():

    return {
        "application": "Finora AI",
        "version": "2.0.0",
        "architecture": "Agentic RAG",
        "status": "running"
    }


# HEALTH CHECK

@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "service": "Finora AI Backend",
        "architecture": "Agentic RAG"
    }


# CREATE CONVERSATION

@app.post("/api/conversations")
def new_conversation():

    conversation_id = create_conversation()

    return {
        "success": True,
        "conversation_id": conversation_id
    }


# LIST CONVERSATIONS

@app.get("/api/conversations")
def list_conversations():

    return {
        "success": True,
        "conversations": get_conversations()
    }


# GET CONVERSATION HISTORY

@app.get("/api/conversations/{conversation_id}")
def conversation_history(conversation_id: str):

    if not conversation_exists(conversation_id):

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "conversation_id": conversation_id,
        "history": get_chat_history(conversation_id)
    }


# DELETE CONVERSATION

@app.delete("/api/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):

    if not delete_conversation(conversation_id):

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "message": "Conversation deleted."
    }


# PREPARE CONVERSATIONAL MEMORY

def prepare_memory(conversation_id):

    if not conversation_id:
        return []

    records = get_chat_history(conversation_id)

    history = []

    # Last 3 exchanges = 6 messages

    for record in records[-3:]:

        history.append({
            "role": "user",
            "content": record["question"]
        })

        history.append({
            "role": "assistant",
            "content": record["answer"]
        })

    return history


# MAIN CHAT ENDPOINT

@app.post("/api/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    conversation_id = request.conversation_id

    if conversation_id is not None:

        if not conversation_exists(conversation_id):

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

    try:

        # STEP 1: Load previous conversation

        history = prepare_memory(
            conversation_id
        )

        # STEP 2: Execute Master Agent

        result = process_question(
            question=question,
            history=history
        )

        # STEP 3: Handle agent failures

        if result.get("answer_type") == "error":

            raise HTTPException(
                status_code=503,
                detail=(
                    "Finora AI is temporarily unavailable. "
                    "Please try again."
                )
            )

        answer = result.get("answer", "").strip()
        sources = result.get("sources") or []

        if not answer:

            raise HTTPException(
                status_code=502,
                detail="The agent returned an empty answer."
            )

        # STEP 4: Create conversation if needed

        if conversation_id is None:

            conversation_id = create_conversation(
                question[:60]
            )

        # STEP 5: Save conversation

        save_chat(
            conversation_id,
            question,
            answer,
            sources
        )

        # STEP 6: Return complete response

        return {
            "success": True,
            "conversation_id": conversation_id,
            "question": question,
            "answer": answer,
            "sources": sources,

            "answer_type": result.get(
                "answer_type", "unknown"
            ),

            "route": result.get("route"),

            "tools_used": result.get(
                "tools_used", []
            ),

            "complexity": result.get(
                "complexity", "simple"
            ),

            "rewritten_query": result.get(
                "rewritten_query", question
            ),

            "verified": result.get(
                "verified", False
            ),

            "evidence_supported": result.get(
                "evidence_supported", False
            ),

            "validation": result.get(
                "validation"
            ),

            "calculation": result.get(
                "calculation"
            ),

            "parameters": result.get(
                "parameters"
            ),

            "search_queries": result.get(
                "search_queries", []
            ),

            "notice": result.get("notice")
        }

    except HTTPException:
        raise

    except Exception as e:

        logger.error(
            "Chat request failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate or save the answer."
        ) from None
