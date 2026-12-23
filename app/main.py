from typing import Literal
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from .agent import chat
from .detector import SITES, check

app = FastAPI()

def basic_reply(q):
    words = ("fee", "pay", "certif", "certii", "money", "फीस", "शुल्क", "கட்டணம்", "ఫీజు")
    if any(w in q.lower() for w in words):
        text = ("My advice: do not pay yet. Genuine employers do not normally charge for selection or an internship certificate.\n"
                "1. Check for the fee on the organisation's official website.\n"
                "2. Confirm the offer with your college placement cell.\n"
                "3. Never send money to a personal UPI ID.\n"
                "If you already paid and suspect fraud, call 1930 or report at cybercrime.gov.in.")
    else:
        text = "I can give basic fee safety advice right now. Please ask about a fee or payment."
    return text + "\n(Basic mode: the AI chat is not connected.)"

class Link(BaseModel):
    url: str = Field(max_length=500)

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)

class Chat(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=20)

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/internships")
def internships():
    return SITES.to_dict("records")

@app.post("/api/check")
def check_link(body: Link):
    try:
        return check(body.url)
    except Exception as e:
        raise HTTPException(400, f"Could not check this site: {e}")

@app.post("/api/chat")
def chat_api(body: Chat):
    try:
        return {"reply": chat([m.model_dump() for m in body.messages])}
    except Exception as e:
        print("CHAT ERROR:", repr(e))
        return {"reply": basic_reply(body.messages[-1].content)}
