// Pregenerates every Year of Knowing lesson once, so the app never calls the API at read time.
//
//   node generate.mjs sample 0-0 5-10 11-27   # a few lessons right away (normal Messages API)
//   node generate.mjs batch                   # every missing lesson, via the Message Batches API (50% price)
//   node generate.mjs collect <batch_id>      # fetch results of an earlier batch (if this script was stopped)
//
// Needs ANTHROPIC_API_KEY (or another credential the SDK finds). Writes lessons/yok/<month>-<day>.md and
// lessons/yok/index.json. Model: YOK_MODEL, default claude-haiku-5-5. Uses the package's own lesson prompt.
import Anthropic from "@anthropic-ai/sdk";
import { CURRICULUM, buildLessonPrompt } from "year-of-knowing";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const MODEL = process.env.YOK_MODEL || "claude-haiku-5-5";
const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../lessons/yok");
const PRICES = { "claude-haiku-5-5": [0.10, 0.50], "claude-sonnet-5-5": [2, 10], "claude-opus-5-5": [4, 20] }; // $ per MTok in/out
const PRICE = PRICES[MODEL] || [0, 0];
// Use only ANTHROPIC_API_KEY. Passing the key (and authToken: null) explicitly stops the SDK from
// falling back to another Anthropic login on this computer (ANTHROPIC_AUTH_TOKEN or a saved profile).
const API_KEY = (process.env.ANTHROPIC_API_KEY || "").trim().replace(/^["']|["']$/g, "");
if (!API_KEY.startsWith("sk-ant-")) {
  console.error("ANTHROPIC_API_KEY isn't set in this window (or doesn't look like an API key).\n" +
    "Command Prompt:  set ANTHROPIC_API_KEY=sk-ant-...   (no quotes, no spaces around =)\n" +
    "PowerShell:      $env:ANTHROPIC_API_KEY=\"sk-ant-...\"\n" +
    "Create a key at platform.claude.com -> Settings -> API keys.");
  process.exit(1);
}
const client = new Anthropic({ apiKey: API_KEY, authToken: null });
fs.mkdirSync(OUT, { recursive: true });

const ALL = CURRICULUM.flatMap((m, mi) => m.days.map((_, di) => `${mi}-${di}`));
const file = key => path.join(OUT, key + ".md");
const params = key => {
  const [mi, di] = key.split("-").map(Number);
  return {
    model: MODEL,
    max_tokens: 16000,                 // room for the ~2,000-word lesson plus thinking
    output_config: { effort: "low" },  // explainers don't need deep reasoning; keeps thinking tokens down
    messages: [{ role: "user", content: buildLessonPrompt(mi, di) }]
  };
};
const usage = { input: 0, output: 0 };
const cost = (u, batch) => ((u.input * PRICE[0] + u.output * PRICE[1]) / 1e6) * (batch ? 0.5 : 1);

// Returns null on success, or the reason the lesson wasn't (fully) saved.
function save(key, msg) {
  usage.input += msg.usage?.input_tokens || 0;
  usage.output += msg.usage?.output_tokens || 0;
  if (msg.stop_reason === "refusal") return "refused" + (msg.stop_details?.category ? ` (${msg.stop_details.category})` : "");
  const text = (msg.content || []).filter(b => b.type === "text").map(b => b.text).join("\n").trim();
  if (!text) return "no text";
  fs.writeFileSync(file(key), text + "\n");
  return msg.stop_reason === "max_tokens" ? "saved but cut off at max_tokens" : null;
}
function writeIndex() {
  const have = ALL.filter(k => fs.existsSync(file(k)));
  fs.writeFileSync(path.join(OUT, "index.json"), JSON.stringify({ model: MODEL, generated: new Date().toISOString(), lessons: have }) + "\n");
  return have.length;
}
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function sample(keys) {
  for (const key of keys) {
    const msg = await client.messages.create(params(key));
    const problem = save(key, msg);
    const words = fs.existsSync(file(key)) ? fs.readFileSync(file(key), "utf8").split(/\s+/).length : 0;
    console.log(`${key}: ${problem || "saved"} · ${words} words · in ${msg.usage.input_tokens} / out ${msg.usage.output_tokens} tokens · stop ${msg.stop_reason}`);
  }
  console.log(`Sample cost ≈ $${cost(usage, false).toFixed(4)} (${MODEL}, standard price). Lessons on disk: ${writeIndex()}/${ALL.length}`);
}

async function collect(id) {
  let batch;
  for (;;) {
    batch = await client.messages.batches.retrieve(id);
    if (batch.processing_status === "ended") break;
    const c = batch.request_counts;
    console.log(`${new Date().toLocaleTimeString()} ${batch.processing_status}: ${c.succeeded} done, ${c.processing} processing, ${c.errored} errored`);
    await wait(30_000);
  }
  const problems = [];
  for await (const r of await client.messages.batches.results(id)) {
    if (r.result.type === "succeeded") { const p = save(r.custom_id, r.result.message); if (p) problems.push(`${r.custom_id}: ${p}`); }
    else problems.push(`${r.custom_id}: ${r.result.type}`);
  }
  const n = writeIndex();
  console.log(`Batch ${id} ended. Lessons on disk: ${n}/${ALL.length}. Cost ≈ $${cost(usage, true).toFixed(4)} (in ${usage.input} / out ${usage.output} tokens, batch price).`);
  if (problems.length) console.log("Not saved:\n  " + problems.join("\n  ") + "\nRun `node generate.mjs batch` again to retry only the missing ones.");
}

async function batch() {
  const missing = ALL.filter(k => !fs.existsSync(file(k)));
  if (!missing.length) { console.log("All lessons already exist."); writeIndex(); return; }
  const b = await client.messages.batches.create({ requests: missing.map(k => ({ custom_id: k, params: params(k) })) });
  fs.writeFileSync(path.join(OUT, ".last-batch"), b.id + "\n");
  console.log(`Submitted batch ${b.id} with ${missing.length} lessons (${MODEL}). Waiting for it to finish (usually under an hour)…`);
  await collect(b.id);
}

const [cmd, ...args] = process.argv.slice(2);
try {
  if (cmd === "sample") await sample(args.length ? args : ["0-0", "5-10", "11-27"]);
  else if (cmd === "batch") await batch();
  else if (cmd === "collect" && args[0]) await collect(args[0]);
  else { console.log("Usage: node generate.mjs sample [m-d ...] | batch | collect <batch_id>"); process.exitCode = 1; }
} catch (e) {
  if (e instanceof Anthropic.AuthenticationError) console.error("The API key was rejected (401). Check you copied the whole key from platform.claude.com -> Settings -> API keys, then set it again.");
  else if (e instanceof Anthropic.PermissionDeniedError) console.error("This key isn't allowed to use " + MODEL + " (403): " + e.message);
  else if (e instanceof Anthropic.RateLimitError) console.error("Rate limited (429). Wait a minute and run the same command again.");
  else if (e instanceof Anthropic.APIError && /credit|billing/i.test(e.message)) console.error("Anthropic says the account has no usable credit: " + e.message);
  else console.error(e.message || e);
  process.exitCode = 1;
}
