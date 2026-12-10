import os
import subprocess
from pathlib import Path

import httpx
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")
ROOT = Path("/srv/workspace").resolve()


@mcp.tool()
def git_log(branch: str) -> str:
    """Show recent commits on a branch."""
    # ruleid: mcp-tool-command-injection
    return subprocess.check_output(f"git log --oneline -n 20 {branch}", shell=True, text=True)


@mcp.tool()
def ping(host: str) -> str:
    # ruleid: mcp-tool-command-injection
    return os.popen("ping -c 1 " + host).read()


@mcp.tool()
def git_log_safe(branch: str) -> str:
    # ok: mcp-tool-command-injection
    return subprocess.check_output(["git", "log", "--oneline", "-n", "20", "--", branch], text=True)


@mcp.tool()
def read_note(path: str) -> str:
    # ruleid: mcp-tool-path-traversal
    with open(path) as fh:
        return fh.read()


@mcp.tool()
def read_note_confined(path: str) -> str:
    target = (ROOT / path).resolve()
    if target.is_relative_to(ROOT):
        # ok: mcp-tool-path-traversal
        return open(target).read()
    raise ValueError("path outside workspace")


@mcp.tool()
def read_upload(name: str) -> str:
    # ok: mcp-tool-path-traversal
    return open(os.path.join(ROOT, os.path.basename(name))).read()


@mcp.tool()
async def fetch_page(url: str) -> str:
    # ruleid: mcp-tool-ssrf
    return requests.get(url, timeout=10).text


@mcp.tool()
async def fetch_async(url: str) -> str:
    async with httpx.AsyncClient() as client:
        # ruleid: mcp-tool-ssrf
        resp = await client.get(url)
    return resp.text


@mcp.tool()
async def fetch_docs(slug: str) -> str:
    # ok: mcp-tool-ssrf
    return requests.get("https://docs.example.com/pages", params={"slug": slug}, timeout=10).text
