// Generates the Teach cards (2-minute bilingual chats for two girls, 6 and 7) from topics.json.
//
//   node generate.mjs sample [id ...]   # a few cards right away (default: 3 regular + 1 Chinese corner)
//   node generate.mjs batch             # every missing card via the Message Batches API (50% price), then build
//   node generate.mjs collect <id>      # fetch an earlier batch's results (if this script was stopped), then build
//   node generate.mjs build             # (re)assemble teach/YYYY-MM.json from week1.json + out/*.json
//
// Needs ANTHROPIC_API_KEY. Model: TEACH_MODEL, default claude-haiku-5-5. Week 1 is hand-written (week1.json).
import Anthropic from "@anthropic-ai/sdk";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, "out");                       // one JSON per generated card (kept for resuming)
const SITE = path.resolve(HERE, "../../teach");             // what the app loads: teach/YYYY-MM.json
const MODEL = process.env.TEACH_MODEL || "claude-haiku-5-5";
const PRICES = { "claude-haiku-5-5": [0.10, 0.50], "claude-sonnet-5-5": [2, 10], "claude-opus-5-5": [4, 20] };
const PRICE = PRICES[MODEL] || [0, 0];
const TOPICS = JSON.parse(fs.readFileSync(path.join(HERE, "topics.json"), "utf8"));
const WEEK1 = JSON.parse(fs.readFileSync(path.join(HERE, "week1.json"), "utf8"));
fs.mkdirSync(OUT, { recursive: true });

// ---- the prompt -------------------------------------------------------------------------------
const LANG = {
  type: "object", additionalProperties: false,
  required: ["question", "explain", "tryIt", "wow", "ask", "ask7", "word", "wordMeaning"],
  properties: {
    question:    { type: "string", description: "The opening question to ask the girls (one sentence)." },
    explain:     { type: "string", description: "2-3 short sentences a 6-year-old understands." },
    tryIt:       { type: "string", description: "Something to do or notice in under a minute, with things at home." },
    wow:         { type: "string", description: "One surprising, true fact (1-2 sentences)." },
    ask:         { type: "string", description: "An easy question to ask afterwards." },
    ask7:        { type: "string", description: "A slightly harder 'why do you think...' question for the 7-year-old." },
    word:        { type: "string", description: "One new word from the topic." },
    wordMeaning: { type: "string", description: "What the new word means, in child-friendly words (one sentence)." }
  }
};
const schemaFor = chinese => ({
  type: "object", additionalProperties: false,
  required: chinese ? ["emoji", "en", "hu", "forParent", "zh"] : ["emoji", "en", "hu", "forParent"],
  properties: {
    emoji: { type: "string", description: "One emoji that fits the topic." },
    en: LANG,
    hu: LANG,
    forParent: { type: "string", description: "English, 1-3 sentences of accurate background for the parent." },
    ...(chinese ? { zh: {
      type: "object", additionalProperties: false, required: ["chars", "pinyin", "meaning"],
      properties: {
        chars:   { type: "string", description: "A Chinese word or short phrase from the topic, simplified characters." },
        pinyin:  { type: "string", description: "Pinyin with tone marks." },
        meaning: { type: "string", description: "English meaning." }
      } } } : {})
  }
});

const example = JSON.stringify({ emoji: WEEK1.d002.emoji, en: WEEK1.d002.en, hu: WEEK1.d002.hu, forParent: WEEK1.d002.forParent }, null, 1);
const SYSTEM = `You write one daily "Teach" card for a parent to share with two girls, aged 6 and 7.
The family: Dad is Hungarian, Mum is Chinese, and they live in Australia. The girls speak English and Hungarian.
The card is a 2-minute chat: the parent asks the question, explains, does a tiny "try it", shares the wow fact, then asks the questions.

Rules:
- Facts must be true and current. Keep explanations simple but never wrong.
- Short sentences and everyday words. Warm and playful, never preachy.
- "tryIt" takes under a minute and uses things at home or around them (look, touch, count, act out, draw). On "Make & do" days it may be a short craft or experiment (about 5-10 minutes).
- Safety: no fire, candles, matches, knives, hot water, the stove, chemicals or climbing. Kids' scissors only. Nothing scary or upsetting; handle sad or serious topics (remembrance, illness) gently and briefly.
- Australian context: the seasons are southern-hemisphere seasons, and use Australian examples (animals, places, school life) where they fit.
- Hungarian: natural, everyday Hungarian the way a Hungarian parent talks to children, not a word-for-word translation. Use "ti/te" forms and correct Hungarian spelling. Keep the same meaning as the English.
- Chinese corner cards: friendly, accurate culture and history for young children; let Mum show and say the Chinese word. Avoid politics.
- No preamble and no markdown in the strings. "forParent" is English only.

Example of a finished card (theme "How things work", topic "Why do magnets stick to the fridge but not the table?"):
${example}`;

const SEASON = m => [12, 1, 2].includes(m) ? "summer" : [3, 4, 5].includes(m) ? "autumn" : [6, 7, 8].includes(m) ? "winter" : "spring";
function userPrompt(t) {
  const d = new Date(t.date + "T00:00:00Z");
  const when = d.toLocaleDateString("en-AU", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  return `Date: ${when} (${SEASON(d.getUTCMonth() + 1)} in Australia).\nTheme: ${t.theme}${t.bonus ? " (Chinese culture, traditions, festivals and a little history; include a Chinese word in zh)" : ""}.\nTopic: ${t.topic}\n\nWrite the card.`;
}
const params = t => ({
  model: MODEL,
  max_tokens: 8000,
  system: SYSTEM,
  output_config: { effort: "low", format: { type: "json_schema", schema: schemaFor(!!t.bonus) } },
  messages: [{ role: "user", content: userPrompt(t) }]
});

// ---- client (only ANTHROPIC_API_KEY; ignores other Anthropic logins on this computer) -----------
const API_KEY = (process.env.ANTHROPIC_API_KEY || "").trim().replace(/^["']|["']$/g, "");
function client() {
  if (!API_KEY.startsWith("sk-ant-")) {
    console.error("ANTHROPIC_API_KEY isn't set in this window.\nCommand Prompt:  set ANTHROPIC_API_KEY=sk-ant-...\nPowerShell:      $env:ANTHROPIC_API_KEY=\"sk-ant-...\"");
    process.exit(1);
  }
  return new Anthropic({ apiKey: API_KEY, authToken: null });
}

// ---- saving -------------------------------------------------------------------------------------
const usage = { input: 0, output: 0 };
const cost = (batch) => ((usage.input * PRICE[0] + usage.output * PRICE[1]) / 1e6) * (batch ? 0.5 : 1);
const topicById = Object.fromEntries(TOPICS.map(t => [t.id, t]));
const outFile = id => path.join(OUT, id + ".json");
function save(id, msg) {
  usage.input += msg.usage?.input_tokens || 0;
  usage.output += msg.usage?.output_tokens || 0;
  if (msg.stop_reason === "refusal") return "refused";
  if (msg.stop_reason === "max_tokens") return "cut off (max_tokens)";
  const text = (msg.content || []).filter(b => b.type === "text").map(b => b.text).join("").trim();
  let card; try { card = JSON.parse(text); } catch { return "not valid JSON"; }
  const t = topicById[id];
  const missing = ["en", "hu"].flatMap(l => LANG.required.filter(k => !card[l] || !String(card[l][k] || "").trim()).map(k => l + "." + k));
  if (missing.length) return "missing " + missing.join(", ");
  // Reject placeholders ("x") and replies that put the rest of the card inside one field.
  const junk = ["en", "hu"].flatMap(l => LANG.required.filter(k => String(card[l][k]).trim().length < 3 || /"(en|hu|zh|forParent)"\s*:/.test(card[l][k])).map(k => l + "." + k));
  if (junk.length) return "malformed " + junk.join(", ");
  if (t.bonus && (!card.zh || !/[\u4e00-\u9fff]/.test(card.zh.chars))) return "malformed zh";
  if (t.bonus && !card.zh) return "missing zh";
  fs.writeFileSync(outFile(id), JSON.stringify({ ...card, model: MODEL }, null, 1));
  return null;
}

// ---- assemble what the app loads: teach/YYYY-MM.json ------------------------------------------
function build() {
  fs.mkdirSync(SITE, { recursive: true });
  const months = {};
  let have = 0;
  for (const t of TOPICS) {
    const card = WEEK1[t.id] || (fs.existsSync(outFile(t.id)) ? JSON.parse(fs.readFileSync(outFile(t.id), "utf8")) : null);
    if (!card) continue;
    have++;
    const { model, source, ...content } = card;
    (months[t.date.slice(0, 7)] ||= []).push({ id: t.id, date: t.date, theme: t.theme, topic: t.topic, bonus: !!t.bonus, ...content });
  }
  for (const [m, cards] of Object.entries(months)) fs.writeFileSync(path.join(SITE, m + ".json"), JSON.stringify(cards) + "\n");
  fs.writeFileSync(path.join(SITE, "index.json"), JSON.stringify({ start: TOPICS[0].date, end: TOPICS[TOPICS.length - 1].date, cards: have, months: Object.keys(months).sort() }) + "\n");
  console.log(`Built teach/: ${have}/${TOPICS.length} cards in ${Object.keys(months).length} monthly files.`);
  return have;
}

const missing = () => TOPICS.filter(t => !WEEK1[t.id] && !fs.existsSync(outFile(t.id)));
const wait = ms => new Promise(r => setTimeout(r, ms));

async function sample(ids) {
  const c = client();
  for (const id of ids) {
    const t = topicById[id]; if (!t) { console.log(id + ": unknown id"); continue; }
    const msg = await c.messages.create(params(t));
    const p = save(id, msg);
    console.log(`${id} ${t.date} ${t.theme}: ${p || "saved"} · in ${msg.usage.input_tokens} / out ${msg.usage.output_tokens} tokens`);
    if (!p) { const card = JSON.parse(fs.readFileSync(outFile(id), "utf8")); console.log(`   EN: ${card.en.question}\n   HU: ${card.hu.question}${card.zh ? `\n   ZH: ${card.zh.chars} (${card.zh.pinyin}) ${card.zh.meaning}` : ""}`); }
  }
  console.log(`Sample cost ≈ $${cost(false).toFixed(4)} (${MODEL}).`);
  build();
}

async function collect(id) {
  const c = client();
  let b;
  for (;;) {
    b = await c.messages.batches.retrieve(id);
    if (b.processing_status === "ended") break;
    const n = b.request_counts;
    console.log(`${new Date().toLocaleTimeString()} ${b.processing_status}: ${n.succeeded} done, ${n.processing} processing, ${n.errored} errored`);
    await wait(30_000);
  }
  const problems = [];
  for await (const r of await c.messages.batches.results(id)) {
    if (r.result.type === "succeeded") { const p = save(r.custom_id, r.result.message); if (p) problems.push(`${r.custom_id}: ${p}`); }
    else problems.push(`${r.custom_id}: ${r.result.type}`);
  }
  console.log(`Batch ${id} ended. Cost ≈ $${cost(true).toFixed(4)} (in ${usage.input} / out ${usage.output} tokens, batch price).`);
  if (problems.length) console.log("Not saved:\n  " + problems.join("\n  ") + "\nRun `node generate.mjs batch` again to retry only these.");
  build();
}

async function batch() {
  const todo = missing();
  if (!todo.length) { console.log("Every card already exists."); build(); return; }
  const b = await client().messages.batches.create({ requests: todo.map(t => ({ custom_id: t.id, params: params(t) })) });
  fs.writeFileSync(path.join(HERE, ".last-batch"), b.id + "\n");
  console.log(`Submitted batch ${b.id} with ${todo.length} cards (${MODEL}). Waiting for it to finish…`);
  await collect(b.id);
}

const [cmd, ...args] = process.argv.slice(2);
try {
  if (cmd === "sample") await sample(args.length ? args : ["d007", "d009", "d014", "d004-cn"]);
  else if (cmd === "batch") await batch();
  else if (cmd === "collect" && args[0]) await collect(args[0]);
  else if (cmd === "build") build();
  else { console.log("Usage: node generate.mjs sample [id ...] | batch | collect <batch_id> | build"); process.exitCode = 1; }
} catch (e) {
  if (e instanceof Anthropic.AuthenticationError) console.error("The API key was rejected (401). Set it again in this window.");
  else if (e instanceof Anthropic.RateLimitError) console.error("Rate limited (429). Wait a minute and run the same command again.");
  else console.error(e.message || e);
  process.exitCode = 1;
}
