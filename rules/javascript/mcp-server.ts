import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { exec, execFile, execSync } from "node:child_process";
import { z } from "zod";

const server = new McpServer({ name: "demo", version: "1.0.0" });

server.tool("git_log", { branch: z.string() }, async ({ branch }) => {
  // ruleid: js-mcp-tool-command-injection
  const out = execSync(`git log --oneline -n 20 ${branch}`).toString();
  return { content: [{ type: "text", text: out }] };
});

server.registerTool("ping", { inputSchema: { host: z.string() } }, async (args) => {
  // ruleid: js-mcp-tool-command-injection
  exec("ping -c 1 " + args.host, () => {});
  return { content: [{ type: "text", text: "sent" }] };
});

server.tool("git_log_safe", { branch: z.string() }, async ({ branch }) => {
  // ok: js-mcp-tool-command-injection
  execFile("git", ["log", "--oneline", "-n", "20", "--", branch], () => {});
  return { content: [{ type: "text", text: "ok" }] };
});
