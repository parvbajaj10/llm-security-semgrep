import anthropic
from fastapi import FastAPI
from flask import Flask, request
from langchain_core.messages import HumanMessage, SystemMessage
from openai import OpenAI

app = Flask(__name__)
api = FastAPI()
client = OpenAI()
claude = anthropic.Anthropic()

SYSTEM_PROMPT = "You are a support assistant for Example Corp. Only answer billing questions."


@app.post("/chat")
def chat():
    persona = request.args.get("persona")
    question = request.get_json()["question"]
    return client.chat.completions.create(model="gpt-4o", messages=[
        # ruleid: user-input-in-system-prompt
        {"role": "system", "content": f"You are {persona}. Be helpful."},
        # ok: user-input-in-system-prompt
        {"role": "user", "content": question},
    ])


@app.post("/claude")
def claude_chat():
    tone = request.form.get("tone")
    return claude.messages.create(
        model="claude-sonnet-4-5", max_tokens=500,
        # ruleid: user-input-in-system-prompt
        system=SYSTEM_PROMPT + " Respond in a " + tone + " tone.",
        messages=[{"role": "user", "content": "hi"}],
    )


@api.post("/lc")
def langchain_chat(role: str, question: str):
    return [
        # ruleid: user-input-in-system-prompt
        SystemMessage(content=f"Act as {role}"),
        HumanMessage(content=question),
    ]


@app.post("/safe")
def safe_chat():
    question = request.get_json()["question"]
    return client.chat.completions.create(model="gpt-4o", messages=[
        # ok: user-input-in-system-prompt
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"<user_question>{question}</user_question>"},
    ])
