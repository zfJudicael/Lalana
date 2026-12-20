from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import Conversation, Message
from app.schemas.schema import ChatRequest, ConversationOut, MessageOut
from app.graph.chat import chat as run_chat, get_checkpointer
from app.core.models import utcnow

router = APIRouter(prefix="/conversations", tags=["conversations"])

def get_conv(db: Session, conv_id: str) -> Conversation:
    conv = db.get(Conversation, conv_id)
    if conv is None:
        raise HTTPException(404, "Conversation introuvable")
    return conv

@router.post("", response_model=ConversationOut)
def create_conversation(req: ChatRequest, db: Session = Depends(get_db)):
    conv = Conversation()
    conv.title = req.message[:60]
    db.add(conv)
    db.commit()
    
    return conv

@router.get("", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    stmt = select(Conversation).order_by(Conversation.updated_at.desc())
    return db.scalars(stmt).all()

@router.get("/{conv_id}/messages", response_model=list[MessageOut])
def get_messages(conv_id: str, db: Session = Depends(get_db)):
    return get_conv(db, conv_id).messages

@router.post("/{conv_id}")
async def chat(conv_id: str, req: ChatRequest, db: Session = Depends(get_db)):
    conv = get_conv(db, conv_id)

    user_msg = Message(conversation_id=conv.id, role="user", content=req.message)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    result = await run_chat(req.message, thread_id=str(conv.id))
    answer = result["reply"]
    sources = result["sources"]

    assistant_msg = Message(conversation_id=conv.id, role="assistant", content=answer, sources=sources)
    db.add(assistant_msg)
    conv.updated_at = utcnow()
    db.commit()
    db.refresh(assistant_msg)
    
    return {
        "user_message": user_msg,
        "assistant_message": assistant_msg
    }

@router.delete("/{conv_id}", status_code=204)
async def delete_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = get_conv(db, conv_id)
    db.delete(conv)
    db.commit()
    await get_checkpointer().adelete_thread(conv_id)   # nettoie aussi les checkpoints LangGraph