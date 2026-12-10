from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_community.tools import ShellTool
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain_experimental.tools import PythonREPLTool


def build(llm, df, vectorstore_path, embeddings):
    from langchain_community.vectorstores import FAISS

    # ruleid: langchain-dangerous-code-enabled
    agent = create_pandas_dataframe_agent(llm, df, allow_dangerous_code=True)
    # ruleid: langchain-dangerous-code-enabled
    store = FAISS.load_local(vectorstore_path, embeddings, allow_dangerous_deserialization=True)
    # ok: langchain-dangerous-code-enabled
    safe_agent = create_pandas_dataframe_agent(llm, df, allow_dangerous_code=False)
    return agent, store, safe_agent


def tools():
    return [
        # ruleid: agent-code-or-shell-tool
        PythonREPLTool(),
        # ruleid: agent-code-or-shell-tool
        ShellTool(),
        # ruleid: agent-code-or-shell-tool
        *load_tools(["terminal", "llm-math"]),
        # ok: agent-code-or-shell-tool
        *load_tools(["wikipedia"]),
    ]
