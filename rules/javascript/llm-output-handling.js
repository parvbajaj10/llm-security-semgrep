import Anthropic from "@anthropic-ai/sdk";
import { generateText } from "ai";
import { exec, execSync } from "node:child_process";
import DOMPurify from "dompurify";
import OpenAI from "openai";

const openai = new OpenAI();
const anthropic = new Anthropic();

export async function runGenerated(task) {
  const resp = await openai.chat.completions.create({ model: "gpt-4o", messages: [{ role: "user", content: task }] });
  const code = resp.choices[0].message.content;
  // ruleid: js-llm-output-to-code-execution
  return eval(code);
}

export async function shellAgent(task, model) {
  const { text } = await generateText({ model, prompt: `Write one shell command to: ${task}` });
  // ruleid: js-llm-output-to-code-execution
  execSync(text);
  // ruleid: js-llm-output-to-code-execution
  exec(`bash -c "${text}"`, () => {});
}

export async function renderAnswer(question, el) {
  const msg = await anthropic.messages.create({ model: "claude-sonnet-4-5", max_tokens: 500, messages: [{ role: "user", content: question }] });
  const answer = msg.content[0].text;
  // ruleid: js-llm-output-to-html
  el.innerHTML = answer;
  // ok: js-llm-output-to-html
  el.innerHTML = DOMPurify.sanitize(answer);
  // ok: js-llm-output-to-html
  el.textContent = answer;
}

export function staticEval() {
  // ok: js-llm-output-to-code-execution
  return eval("1 + 1");
}
