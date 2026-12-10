# llm-security-semgrep

[![CI](https://github.com/parvbajaj10/llm-security-semgrep/actions/workflows/ci.yml/badge.svg)](https://github.com/parvbajaj10/llm-security-semgrep/actions/workflows/ci.yml)
[![Rules](https://img.shields.io/badge/rules-17-blue)](#rules)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Semgrep rules for the vulnerabilities that show up when applications call LLMs, run agents
or expose MCP tools.** Taint-tracking rules follow model output into `exec`, shells, SQL, HTML
and outbound requests; follow request data into system prompts; and follow MCP tool arguments
into commands, file paths and URLs. Every rule maps to CWE and the
[OWASP Top 10 for LLM Applications (2025)](https://genai.owasp.org/llm-top-10/) and ships
with positive and negative test cases.

```text
$ semgrep --config dist/llm-security.yaml server.py

  server.py
  ❯❯❱ mcp-tool-command-injection
        An MCP tool argument reaches f"git log --oneline -n 20 {branch}". Tool arguments are
        written by the model, so anything that can influence the model (a prompt injection in a
        document, page or other tool result) controls them. ...

         17┆ return subprocess.check_output(f"git log --oneline -n 20 {branch}", shell=True, text=True)
```

## Why

Most LLM application vulnerabilities are classic bugs with a new source of untrusted input:

- **Model output is untrusted input.** Anyone who can put text in front of the model (a user,
  a retrieved document, a web page, an email, another tool's result) can shape what it emits.
  Passing that output to `eval`, a shell, a SQL string or `innerHTML` is injection, one prompt
  away. (OWASP LLM05, Improper Output Handling.)
- **MCP tool arguments are untrusted input.** They are written by the model, so the same
  reasoning applies to every `@mcp.tool()` handler. (LLM06, Excessive Agency.)
- **The system prompt is a trust boundary.** Interpolating request data into it is direct
  prompt injection by construction. (LLM01, LLM07.)

Generic SAST rulesets do not treat LLM SDK calls as taint sources or MCP decorators as entry
points, so these flows go unreported. This pack adds exactly those sources and keeps the sinks
the community already agrees on.

## Rules

| Rule | Lang | Finds | CWE | OWASP LLM |
|---|---|---|---|---|
| `llm-output-to-code-eval` | py | LLM output into `eval` / `exec` / `compile` | 94 | LLM05 |
| `llm-output-to-command-execution` | py | LLM output into `os.system`, `subprocess`, shell | 78 | LLM05, LLM06 |
| `llm-output-to-sql` | py | LLM output concatenated into SQL (text-to-SQL) | 89 | LLM05 |
| `llm-output-to-html` | py | LLM output into `Markup`, `mark_safe`, Streamlit/Gradio raw HTML | 79 | LLM05 |
| `llm-output-to-outbound-request` | py | LLM-chosen URLs in `requests` / `httpx` / `urlopen` | 918 | LLM06 |
| `user-input-in-system-prompt` | py | Flask / Django / FastAPI input in system messages or `system=` | 1427 | LLM01, LLM07 |
| `langchain-dangerous-code-enabled` | py | `allow_dangerous_code/requests/deserialization=True` | 94 | LLM06, LLM05 |
| `agent-code-or-shell-tool` | py | `PythonREPLTool`, `ShellTool`, `load_tools(["terminal"])` | 250 | LLM06 |
| `hf-trust-remote-code` | py | `trust_remote_code=True` without a pinned `revision` | 494 | LLM03 |
| `unsafe-model-deserialization` | py | `torch.load` without `weights_only`, `allow_pickle=True`, `joblib.load` | 502 | LLM03, LLM04 |
| `hardcoded-llm-api-key` | py | Anthropic, OpenAI, Gemini, Groq, Hugging Face, Replicate keys in code | 798 | LLM02 |
| `mcp-tool-command-injection` | py | MCP tool arguments into shells / `eval` (FastMCP, low-level server) | 78 | LLM06 |
| `mcp-tool-path-traversal` | py | MCP tool arguments used as paths without root confinement | 22 | LLM06 |
| `mcp-tool-ssrf` | py | MCP tool arguments used as fetch URLs | 918 | LLM06 |
| `js-llm-output-to-code-execution` | js/ts | OpenAI, Anthropic, Vercel AI SDK, LangChain.js output into `eval`, `Function`, `vm`, `child_process` | 94 | LLM05 |
| `js-llm-output-to-html` | js/ts | LLM output into `innerHTML`, `insertAdjacentHTML`, `dangerouslySetInnerHTML` | 79 | LLM05 |
| `js-mcp-tool-command-injection` | ts/js | `server.tool` / `registerTool` handler arguments into `exec` / `execSync` | 78 | LLM06 |

Sources covered: OpenAI (chat completions, completions, responses), Anthropic (messages),
Google Gemini (`generate_content` / `generateContent`), LiteLLM, Ollama, LangChain and LangGraph
runnables (`invoke` / `ainvoke`), and the Vercel AI SDK (`generateText` / `generateObject`).

## Usage

```bash
# Whole pack, one file
semgrep --config https://raw.githubusercontent.com/parvbajaj10/llm-security-semgrep/main/dist/llm-security.yaml .

# Or from a clone, alongside your usual rulesets
semgrep --config p/default --config rules/ .
```

In CI with SARIF upload to GitHub code scanning:

```yaml
- run: pipx run semgrep scan --config dist/llm-security.yaml --sarif --output semgrep.sarif --metrics=off .
- uses: github/codeql-action/upload-sarif@819595899d1cfe1cc8699600736abce75d59edb3 # v4.39.6
  with:
    sarif_file: semgrep.sarif
```

## Design decisions

- **Taint mode, not grep.** Findings require a data-flow path from an LLM call (or request, or
  MCP argument) to the sink, so `eval("1 + 1")` or a parameterised query with model output as a
  bound value are not reported.
- **Precise sources.** Generic method names are dangerous as sources: an early draft treated
  `$X.run(...)` as a LangChain call and it matched `subprocess.run` itself. LangChain `invoke`
  sources are therefore restricted by receiver name (`llm`, `chat`, `agent`, `chain`, ...),
  which also keeps AWS Lambda `client.invoke` out.
- **Allowlist dispatch is recognised as safe.** Indexing an `UPPER_CASE` constant mapping with
  model output (`ALLOWED_COMMANDS[action]`) is the recommended pattern for letting a model pick
  an action, so it is modelled as a sanitizer.
- **Sanitizers where they are real.** `nh3.clean`, `bleach.clean`, `html.escape`,
  `DOMPurify.sanitize`, `is_relative_to` root checks and `os.path.basename` clear taint for the
  relevant rules; nothing else does.
- **Every rule is tested both ways.** Each rule file has a sibling test file annotated with
  `# ruleid:` (must fire) and `# ok:` (must not fire); `semgrep --test` runs in CI.

## Fixing findings

[docs/remediation.md](docs/remediation.md) has secure patterns for every rule class: allowlist
dispatch for model-chosen actions, layered controls for text-to-SQL, sanitized rendering,
SSRF-safe fetching, root-confined MCP file access and safe model loading.

## Pairs with

[mcp-audit](https://github.com/parvbajaj10/mcp-audit) covers the *configuration* side of MCP
(secrets, unpinned servers, tool poisoning in tool descriptions). This pack covers the *code*
side: what your application and your own MCP servers do with model output and tool arguments.

## Limitations

- Intra-procedural taint (Semgrep OSS). A flow that crosses function or module boundaries can be
  missed; Semgrep Pro's inter-file analysis will find more with the same rules.
- Rules recognise the common SDK call shapes; wrappers around those calls need the wrapper added
  as a source.
- `user-input-in-system-prompt` covers Flask, Django and FastAPI request patterns.

## Development

```bash
pipx install semgrep
semgrep --validate --config rules/ --metrics=off
semgrep --test rules/                   # 17 rules, every one with ruleid and ok cases
python3 scripts/bundle.py               # regenerate dist/llm-security.yaml
```

To add a rule, put `rules/<lang>/<name>.yaml` next to a `<name>.<ext>` test file containing at
least one `ruleid:` and one `ok:` case, then rebuild the bundle.

## License

MIT. See [LICENSE](LICENSE).
