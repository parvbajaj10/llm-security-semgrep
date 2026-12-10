import os

import anthropic
import openai
from openai import OpenAI

# ruleid: hardcoded-llm-api-key
claude = anthropic.Anthropic(api_key="sk-ant-api03-EXAMPLEexampleEXAMPLE00")
# ruleid: hardcoded-llm-api-key
client = OpenAI(api_key="sk-proj-EXAMPLEexampleEXAMPLE0000")
# ruleid: hardcoded-llm-api-key
openai.api_key = "sk-proj-EXAMPLEexampleEXAMPLE0000"
# ruleid: hardcoded-llm-api-key
os.environ["HF_TOKEN"] = "hf_EXAMPLEexampleEXAMPLEexampleEX00"
# ok: hardcoded-llm-api-key
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
# ok: hardcoded-llm-api-key
local = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
