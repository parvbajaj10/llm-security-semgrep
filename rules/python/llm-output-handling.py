import os
import subprocess

import anthropic
import ollama
from openai import OpenAI

client = OpenAI()
claude = anthropic.Anthropic()


def run_generated_code(question):
    resp = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": question}])
    code = resp.choices[0].message.content
    # ruleid: llm-output-to-code-eval
    exec(code)


def calculator(expression_request):
    msg = claude.messages.create(model="claude-sonnet-4-5", max_tokens=200,
                                 messages=[{"role": "user", "content": expression_request}])
    # ruleid: llm-output-to-code-eval
    return eval(msg.content[0].text)


def agent_shell(task):
    out = ollama.chat(model="llama3", messages=[{"role": "user", "content": task}])
    command = out["message"]["content"].strip()
    # ruleid: llm-output-to-command-execution
    subprocess.run(command, shell=True)
    # ruleid: llm-output-to-command-execution
    os.system("bash -c '" + command + "'")


def langchain_agent(llm, task):
    result = llm.invoke(task)
    # ruleid: llm-output-to-command-execution
    subprocess.check_output(["sh", "-c", result.content])


ALLOWED_COMMANDS = {"status": ["systemctl", "status", "app"], "uptime": ["uptime"]}


def safe_dispatch(task):
    resp = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": task}])
    action = resp.choices[0].message.content.strip()
    try:
        argv = ALLOWED_COMMANDS[action]  # model output only selects from a fixed allowlist
    except KeyError:
        return None
    # ok: llm-output-to-command-execution
    return subprocess.run(argv)


def static_code():
    # ok: llm-output-to-code-eval
    eval("1 + 1")


def text_to_sql(conn, question):
    resp = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": question}])
    sql = resp.choices[0].message.content
    cur = conn.cursor()
    # ruleid: llm-output-to-sql
    cur.execute(sql)
    # ruleid: llm-output-to-sql
    cur.execute(f"SELECT * FROM orders WHERE status = '{sql}'")


def parameterised(conn, question):
    resp = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": question}])
    status = resp.choices[0].message.content
    # ok: llm-output-to-sql
    conn.cursor().execute("SELECT * FROM orders WHERE status = %s", (status,))


def render_answer(question):
    import streamlit as st
    from markupsafe import Markup

    answer = claude.messages.create(model="claude-sonnet-4-5", max_tokens=500,
                                    messages=[{"role": "user", "content": question}]).content[0].text
    # ruleid: llm-output-to-html
    st.markdown(answer, unsafe_allow_html=True)
    # ruleid: llm-output-to-html
    return Markup(answer)


def render_answer_safely(question):
    import nh3
    from markupsafe import Markup

    answer = claude.messages.create(model="claude-sonnet-4-5", max_tokens=500,
                                    messages=[{"role": "user", "content": question}]).content[0].text
    # ok: llm-output-to-html
    return Markup(nh3.clean(answer))


def browse(agent_llm, task):
    import requests

    url = agent_llm.invoke(f"Which URL should I open for: {task}").content
    # ruleid: llm-output-to-outbound-request
    return requests.get(url, timeout=10).text


SEARCH_ENDPOINTS = {"docs": "https://docs.example.com/search", "status": "https://status.example.com/api"}


def browse_allowlisted(agent_llm, task):
    import requests

    choice = agent_llm.invoke(f"Pick docs or status for: {task}").content.strip()
    # ok: llm-output-to-outbound-request
    return requests.get(SEARCH_ENDPOINTS[choice], timeout=10).text
