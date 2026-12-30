// Get Fixed public API for the website.
//   POST {action:"catalog"}                          -> jobs list with price ranges, area suburbs
//   POST {action:"diagnose", text?, image?}          -> best-matching job (AI on a photo when a key is set)
//   POST {action:"results", problem_id, suburb, mode} -> fair price + top 3 with the facts behind each pick
import { createClient } from "jsr:@supabase/supabase-js@2";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const AKEY = Deno.env.get("ANTHROPIC_API_KEY") ?? "";
const GKEY = Deno.env.get("GOOGLE_PLACES_KEY") ?? "";
const GEM = Deno.env.get("GEMINI_API_KEY") ?? "";
const GEM_MODEL = Deno.env.get("GEMINI_MODEL") ?? "gemini-3.8-flash";
const MODEL = Deno.env.get("ANTHROPIC_MODEL") ?? "claude-sonnet-5-5"; // backup when the fast check isn't sure
const FAST = Deno.env.get("ANTHROPIC_FAST_MODEL") ?? "claude-haiku-5-5"; // first look: fast and cheap
const AREA = "eastern-suburbs";
const RESEND = Deno.env.get("RESEND_API_KEY") ?? "";
const FROM = Deno.env.get("RESEND_FROM") ?? "Get Fixed <hello@getfixed.com.au>";
const FN_URL = (Deno.env.get("SUPABASE_URL") ?? "") + "/functions/v1/gf-api";
import { BLUE, F, MUTED, NAVY, PLACES, YEL, checkinEmail, esc, money, pickCard, quoteCheckinEmail, resultsEmail, shell } from "./emails.ts";
import { HIGH_RISK, SPONSOR_MIN, SOFT_GATES, DOES } from "./rules.ts";
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "content-type" };
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "content-type": "application/json" } });

let cache: { at: number; problems: any[]; prices: Record<string, any>; suburbs: string[]; areaOf: Record<string, string>; trades: Record<string, string> } | null = null;
async function catalog() {
  if (cache && Date.now() - cache.at < 300_000) return cache;
  const [{ data: problems }, { data: prices }, { data: area }] = await Promise.all([
    sb.from("problems").select("id, problem, category, trade_label, trade_ids, nsw_licence_needed, urgency, usually_includes, usually_excludes, price_drivers, search_keywords, safety_first, first_trade, first_why, then_trade, then_why").eq("active", true),
    sb.from("price_ranges").select("problem_id, price_low, price_typical, price_high, basis, sample_size").eq("area_id", AREA),
    sb.from("areas").select("id, suburbs"),
  ]);
  const { data: trades } = await sb.from("trades").select("id, name");
  const tm: Record<string, string> = {};
  for (const t of trades ?? []) tm[t.id] = t.name;
  const pm: Record<string, any> = {};
  for (const p of prices ?? []) pm[p.problem_id] = p;
  // every Sydney suburb maps to one area; the Eastern Suburbs win any overlap (that's where most tradies were loaded first)
  const areaOf: Record<string, string> = {};
  const areas = [...(area ?? [])].sort((a: any, b: any) => (a.id === AREA ? -1 : b.id === AREA ? 1 : a.id.localeCompare(b.id)));
  for (const a of areas) for (const sub of (a.suburbs ?? [])) { const k = String(sub).toLowerCase(); if (!areaOf[k]) areaOf[k] = a.id; }
  const subs = [...new Set(areas.flatMap((a: any) => a.suburbs ?? []))].sort() as string[];
  cache = { at: Date.now(), problems: problems ?? [], prices: pm, suburbs: subs, areaOf, trades: tm };
  return cache;
}

// plain keyword match: count keyword and word hits from the person's words
function keywordMatch(text: string, problems: any[]) {
  const words = text.toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter((w) => w.length > 2);
  const stem = (w: string) => w.replace(/(ing|ed|es|s)$/, "");
  const ws = new Set(words.map(stem));
  return problems.map((p) => {
    const kw = (p.search_keywords ?? []).map((k: string) => stem(k.toLowerCase()));
    const title = p.problem.toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter((w: string) => w.length > 2).map(stem);
    let s = 0;
    for (const k of kw) if (ws.has(k)) s += 2;
    for (const t of title) if (ws.has(t)) s += 1;
    return { id: p.id, s };
  }).filter((x) => x.s > 0).sort((a, b) => b.s - a.s).slice(0, 4);
}

async function aiDiagnose(text: string, images: string[], problems: any[], model: string) {
  const list = problems.filter((p) => p.id !== "not-sure").map((p) => `${p.id}: ${p.problem} [trades: ${(p.trade_ids ?? []).join(", ")}; usual first call: ${p.first_trade ?? p.trade_ids?.[0]}]`).join("\n");
  const content: any[] = [];
  for (const image of images) {
    const m = image.match(/^data:(image\/(?:jpeg|png|webp));base64,(.+)$/);
    if (m) content.push({ type: "image", source: { type: "base64", media_type: m[1], data: m[2] } });
  }
  const image = images.length ? images[0] : null;
  content.push({ type: "text", text:
`A person in Sydney needs help with something at home.${text ? `\nTheir words: "${text.slice(0, 500)}"` : ""}${images.length > 1 ? `\nThey sent ${images.length} photos above of the same problem.` : image ? "\nThey sent the photo above." : ""}

Pick the job from this list that best matches. Use only ids from the list.
${list}

Reply with JSON only, no other text:
{"problem_id": "<id or none>", "confidence": "high|medium|low", "what_it_is": "<one or two plain sentences, no jargon, what this most likely is and why>", "alternatives": ["<id>", "<id>"], "urgent": true|false, "call_first": "<one trade id from that job's trades: the best person to call first for an opinion, given what you see>", "first_why": "<one short plain sentence, under 20 words: why call them first for this>", "unsure_line": "<only if confidence is not high: one plain sentence, under 25 words, saying what decides between your pick and the alternatives, e.g. \"If it gets worse after rain it's likely the roof; if it's under a bathroom, more likely a pipe.\" Otherwise empty>", "alt_hints": {"<alternative id>": "<under 10 words: when it's more likely this one>"}, "ask": {"q": "<only if confidence is not high: ONE question a homeowner can answer just by looking or remembering, that best decides between your pick and the alternatives, under 12 words, e.g. \"Does it get worse after rain?\". Otherwise empty>", "options": [{"label": "<1 to 4 words, e.g. Yes>", "id": "<the job id this answer points to: your pick or one of your alternatives>"}]}, "label_note": "<only if a brand plate, sticker, label or model number is readable in a photo: one plain sentence on what it tells us (brand, rough age, type) and what that means for this job, e.g. \"Rheem, made around 2011: at about 15 years old, replacing usually beats repairing.\" Never guess numbers you can't read. Otherwise empty>", "more_photo": "<only if a photo was sent, you are not highly confident, and a different photo would clearly settle it: under 10 words saying what to photograph, e.g. \"Step back so we can see the whole ceiling\". Otherwise empty>"}
Be honest about confidence: use high only when the photo or words clearly show one job. If it could reasonably be more than one job, use medium or low and list the others as alternatives.
If the photo or words don't show a home problem, use "none". Don't guess beyond what you can see or read.` });
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": AKEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model, max_tokens: 1800, messages: [{ role: "user", content }] }),
    signal: AbortSignal.timeout(20000),
  });
  if (!r.ok) throw new Error("ai " + r.status + " " + (await r.text()).slice(0, 200));
  const j = await r.json();
  const out = (j.content ?? []).map((c: any) => c.text ?? "").join("");
  const raw = out.slice(out.indexOf("{"), out.lastIndexOf("}") + 1);
  let parsed: any;
  try { parsed = JSON.parse(raw); }
  catch { try { parsed = JSON.parse(raw.replace(/,\s*([}\]])/g, "$1")); } catch { throw new Error("bad json (" + j.stop_reason + "): " + out.slice(0, 160)); } }
  const ids = new Set(problems.map((p) => p.id));
  return {
    problem_id: ids.has(parsed.problem_id) ? parsed.problem_id : null,
    confidence: ["high", "medium", "low"].includes(parsed.confidence) ? parsed.confidence : "low",
    what_it_is: String(parsed.what_it_is ?? "").slice(0, 400),
    alternatives: (parsed.alternatives ?? []).filter((a: string) => ids.has(a) && a !== parsed.problem_id).slice(0, 3),
    urgent: !!parsed.urgent,
    call_first: typeof parsed.call_first === "string" ? parsed.call_first : null,
    first_why: shortSentence(String(parsed.first_why ?? "")),
    unsure_line: parsed.confidence === "high" ? null : (String(parsed.unsure_line ?? "").trim().slice(0, 220) || null),
    alt_hints: Object.fromEntries(Object.entries(parsed.alt_hints ?? {}).filter(([k, v]) => ids.has(k) && typeof v === "string").map(([k, v]) => [k, String(v).trim().slice(0, 90)])),
    label_note: String(parsed.label_note ?? "").trim().slice(0, 220) || null,
    more_photo: parsed.confidence === "high" ? null : (String(parsed.more_photo ?? "").trim().slice(0, 80) || null),
    ask: (() => {
      const a = parsed.ask; if (parsed.confidence === "high" || !a || typeof a.q !== "string" || !a.q.trim() || !Array.isArray(a.options)) return null;
      const opts = a.options.filter((o: any) => o && typeof o.label === "string" && ids.has(o.id)).slice(0, 3).map((o: any) => ({ label: String(o.label).trim().slice(0, 30), id: o.id }));
      return opts.length >= 2 ? { q: a.q.trim().slice(0, 90), options: opts } : null;
    })(),
    model,
  };
}

// Reads a quote (photo or typed words) into the job, the total and what it says is included.
async function aiReadQuote(text: string, image: string | null, problems: any[], model: string) {
  const list = problems.filter((p) => p.id !== "not-sure").map((p) => `${p.id}: ${p.problem}`).join("\n");
  const content: any[] = [];
  if (image) {
    const m = image.match(/^data:(image\/(?:jpeg|png|webp));base64,(.+)$/);
    if (m) content.push({ type: "image", source: { type: "base64", media_type: m[1], data: m[2] } });
  }
  content.push({ type: "text", text:
`A person in Sydney got a quote from a tradie and wants to know if it's fair.${text ? `\nTheir words: "${text.slice(0, 800)}"` : ""}${image ? "\nThe photo above is the quote." : ""}

Read only what is written. Pick the job from this list that the quote is mainly for (ids only):
${list}

Reply with JSON only:
{"problem_id": "<id or none>", "confidence": "high|medium|low", "job_in_words": "<what the quote is for, in 12 words or fewer>", "total": <total in dollars as a number, or null if not shown>, "gst": "included|extra|not shown", "callout_fee": <number or null>, "items": ["<each line item as written, short>"], "more_than_one_job": true|false}
If it isn't a quote or job description for home work, use "none". Never invent a number that isn't written.` });
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": AKEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model, max_tokens: 900, messages: [{ role: "user", content }] }),
    signal: AbortSignal.timeout(25000),
  });
  if (!r.ok) throw new Error("ai " + r.status);
  const j = await r.json();
  const out = (j.content ?? []).map((c: any) => c.text ?? "").join("");
  const q = JSON.parse(out.slice(out.indexOf("{"), out.lastIndexOf("}") + 1));
  const ids = new Set(problems.map((p) => p.id));
  const num = (v: any) => (typeof v === "number" && isFinite(v) && v > 0 && v < 1e6 ? Math.round(v) : null);
  return {
    problem_id: ids.has(q.problem_id) ? q.problem_id : null,
    confidence: ["high", "medium", "low"].includes(q.confidence) ? q.confidence : "low",
    job_in_words: String(q.job_in_words ?? "").slice(0, 120),
    total: num(q.total), gst: ["included", "extra", "not shown"].includes(q.gst) ? q.gst : "not shown",
    callout_fee: num(q.callout_fee),
    items: (Array.isArray(q.items) ? q.items : []).map((x: any) => String(x).slice(0, 100)).slice(0, 12),
    more_than_one_job: !!q.more_than_one_job,
  };
}

// Where a price sits against the fair range for the job.
function quoteVerdict(total: number, pr: any) {
  if (!pr) return null;
  const lo = Number(pr.price_low), ty = Number(pr.price_typical), hi = Number(pr.price_high);
  if (total < lo * 0.8) return { level: "low", label: "Lower than usual", say: "That's under the usual range. Check what's included, so there are no surprise extras later." };
  if (total <= ty) return { level: "good", label: "Good price", say: "That's at or under what most people pay for this job." };
  if (total <= hi) return { level: "fair", label: "Fair price", say: "That's inside the usual range for this job." };
  if (total <= hi * 1.25) return { level: "high", label: "On the high side", say: "That's a bit above the usual range. It can be fair if the job is bigger or harder, so ask why." };
  return { level: "very-high", label: "Higher than usual", say: "That's well above the usual range. Ask what's driving the price, and get another quote." };
}

// keep the AI's reason to one complete sentence, never cut mid-word
function shortSentence(t: string) {
  const first = t.trim().split(/(?<=[.!?])\s/)[0] ?? "";
  if (first.length <= 160) return first;
  const cut = first.slice(0, 160);
  const comma = cut.lastIndexOf(", ");
  const end = comma > 60 ? comma : cut.lastIndexOf(" ");
  return cut.slice(0, end).replace(/[,;:\s]+$/, "") + ".";
}

// Real Google reviews per tradie, shown live in the reviewer's own words with their name (never stored or rewritten).
// Picks the review that best matches this job, plus one that talks about price and one about service if Google gave us any.
const PRICE_RE = /\b(price[sd]?|pricing|cost|costs|charged?|quoted?|quotes?|value|cheap(er)?|affordable|reasonabl[ey]|fair|expensive|overcharg\w*|invoice|bill)\b/i;
const SERVICE_RE = /\b(on time|punctual|turned up|showed up|same day|quick(ly)?|fast|prompt(ly)?|responsive|tidy|clean(ed)? up|explained|honest|friendly|professional|communicat\w*|reliable)\b/i;
function trimReview(text: string, re?: RegExp) {
  if (text.length <= 230) return text;
  // keep the sentence that matters (about price or service) in view
  const sentences = text.split(/(?<=[.!?])\s+/);
  if (re) {
    const i = sentences.findIndex((x) => re.test(x));
    if (i > 0) { const out = sentences.slice(i).join(" "); text = "…" + out; if (text.length <= 230) return text; }
  }
  const cut = text.slice(0, 230);
  const stop = Math.max(cut.lastIndexOf(". "), cut.lastIndexOf("! "));
  return stop > 90 ? cut.slice(0, stop + 1) : cut.slice(0, cut.lastIndexOf(" ")) + "…";
}
async function liveReviews(placeId: string | null, words: string[]) {
  if (!placeId || !GKEY) return null;
  try {
    const r = await fetch(`https://places.googleapis.com/v1/places/${placeId}?languageCode=en`, {
      headers: { "X-Goog-Api-Key": GKEY, "X-Goog-FieldMask": "reviews" }, signal: AbortSignal.timeout(3500),
    });
    if (!r.ok) return null;
    const j = await r.json();
    const all = (j.reviews ?? []).map((v: any) => {
      const text = String(v.text?.text ?? v.originalText?.text ?? "").replace(/\s+/g, " ").trim();
      const low = text.toLowerCase();
      const hits = words.filter((w) => w && low.includes(w)).length;
      return { v, text, score: hits * 10 + (v.rating >= 5 ? 3 : 0) + Math.min(text.length, 300) / 100 };
    }).filter((x: any) => x.text.length >= 30);
    const shape = (x: any, re?: RegExp) => {
      const a = x.v.authorAttribution ?? {};
      return { text: trimReview(x.text, re), rating: x.v.rating, author: a.displayName ?? null, uri: a.uri ?? null, when: x.v.relativePublishTimeDescription ?? null };
    };
    const main = all.filter((x: any) => x.v.rating >= 4 && x.text.length >= 40).sort((a: any, b: any) => b.score - a.score)[0] ?? null;
    const used = new Set(main ? [main] : []);
    // any star rating: a 2-star review about price is exactly what someone needs to see
    const price = all.filter((x: any) => !used.has(x) && PRICE_RE.test(x.text)).sort((a: any, b: any) => b.text.length - a.text.length)[0] ?? null;
    if (price) used.add(price);
    const service = all.filter((x: any) => !used.has(x) && SERVICE_RE.test(x.text)).sort((a: any, b: any) => b.score - a.score)[0] ?? null;
    return {
      main: main ? shape(main) : null,
      price: price ? shape(price, PRICE_RE) : null,
      service: service ? shape(service, SERVICE_RE) : null,
      read: all.length,
    };
  } catch { return null; }
}

// What ALL of a tradie's Google reviews say, read by Google's own Gemini with Grounding with Google Maps.
// Shown live, never stored. Google requires the Google Maps sources to be shown right after the text.
const SUM_LABELS: Record<string, string> = { PRICE: "price", RELIABILITY: "reliability", QUALITY: "quality", COMMUNICATION: "communication", COMPLAINTS: "complaints" };
async function geminiSummary(t: any) {
  const prompt = `Look up this business on Google Maps: "${t.business_name}", ${t.suburb ?? ""} NSW, Australia${t.phone ? `, phone ${t.phone}` : ""}.
Based on its Google reviews, tell a homeowner in plain, short Australian English:
PRICE: what customers say about price and value for money.
RELIABILITY: turning up on time, responding, same-day availability.
QUALITY: quality of the work and whether problems were fixed properly.
COMMUNICATION: explaining the problem, honesty, friendliness.
COMPLAINTS: any complaint that comes up more than once, or "None that repeat".
One short sentence each (under 25 words), starting with the label and a colon. No markdown. Only say what the reviews support. If the reviews say nothing on a point, write "Not mentioned".`;
  const send = (thinking: boolean) => fetch(`https://generativelanguage.googleapis.com/v1beta/models/${GEM_MODEL}:generateContent`, {
    method: "POST",
    headers: { "x-goog-api-key": GEM, "content-type": "application/json" },
    body: JSON.stringify({
      contents: [{ role: "user", parts: [{ text: prompt }] }],
      tools: [{ googleMaps: {} }],
      ...(t.lat ? { toolConfig: { retrievalConfig: { latLng: { latitude: t.lat, longitude: t.lng } } } } : {}),
      ...(thinking ? { generationConfig: { thinkingConfig: { thinkingLevel: "low" } } } : {}),
    }),
    signal: AbortSignal.timeout(30000),
  });
  let r = await send(true);
  if (r.status === 400) r = await send(false); // model without a thinking setting
  if (!r.ok) return { summary: null };
  const j = await r.json();
  const cand = j.candidates?.[0];
  const text = (cand?.content?.parts ?? []).map((p: any) => p.text ?? "").join("");
  const lines: Record<string, string> = {};
  for (const raw of text.split(/\n+/)) {
    const m = raw.replace(/\*/g, "").trim().match(/^(PRICE|RELIABILITY|QUALITY|COMMUNICATION|COMPLAINTS)\s*:\s*(.+)$/i);
    if (m) lines[SUM_LABELS[m[1].toUpperCase()]] = m[2].trim().slice(0, 240);
  }
  const sources = (cand?.groundingMetadata?.groundingChunks ?? []).filter((c: any) => c.maps?.uri)
    .map((c: any) => ({ title: String(c.maps.title ?? "Google Maps"), uri: String(c.maps.uri) })).slice(0, 10);
  // no sources means it wasn't grounded in the reviews: show nothing rather than an unsupported summary
  if (!sources.length || Object.keys(lines).length < 3) return { summary: null };
  return { summary: lines, sources, disclosure: "Summarized with Gemini" };
}

// Gemini reads ALL the Google reviews of the top candidates in one go and judges price and repeat complaints.
// Used live to adjust the score and to fill each card's summary; never stored.
const PRICE_PTS: Record<string, number> = { "great value": 17, "fair": 15, "mixed": 11, "pricey": 7, "not mentioned": 12 };
const COMPLAINT_PENALTY: Record<string, number> = { none: 0, minor: 2, serious: 6 };
async function geminiCompare(list: { id: string; business_name: string; suburb: string | null; phone: string | null }[], lat?: number, lng?: number, job = "") {
  const lines = list.map((t, i) => `${i + 1}. "${t.business_name}", ${t.suburb ?? ""} NSW${t.phone ? `, phone ${t.phone}` : ""}`).join("\n");
  const prompt = `Look up each of these Sydney tradie businesses on Google Maps and read their Google reviews:
${lines}

For EACH business, in the same order, write a block exactly like this (plain text, no markdown):
ID: <number from the list>
PRICE_VERDICT: great value | fair | mixed | pricey | not mentioned
COMPLAINTS_VERDICT: none | minor | serious
JOB_FIT: yes | some | no
JOB: one short sentence on whether customers' reviews (or the business itself) show they do this job: "${job}"
PRICE: one short sentence on what customers say about price and value
RELIABILITY: one short sentence on turning up on time, responding, same-day availability
QUALITY: one short sentence on the quality of the work
COMMUNICATION: one short sentence on explaining things, honesty, friendliness
COMPLAINTS: one short sentence on any complaint that comes up more than once, or "None that repeat"

JOB_FIT "yes" means several reviews or the business clearly show this kind of job; "some" means related work only; "no" means the reviews show a different kind of business or work.
"serious" means repeated no-shows, poor or unsafe work, overcharging or dishonesty. "minor" means a repeated small gripe. Judge each business only on its own reviews, the same way for all of them. If reviews say nothing on a point, write "Not mentioned".`;
  const send = (thinking: boolean) => fetch(`https://generativelanguage.googleapis.com/v1beta/models/${GEM_MODEL}:generateContent`, {
    method: "POST",
    headers: { "x-goog-api-key": GEM, "content-type": "application/json" },
    body: JSON.stringify({
      contents: [{ role: "user", parts: [{ text: prompt }] }],
      tools: [{ googleMaps: {} }],
      ...(lat ? { toolConfig: { retrievalConfig: { latLng: { latitude: lat, longitude: lng } } } } : {}),
      ...(thinking ? { generationConfig: { thinkingConfig: { thinkingLevel: "low" } } } : {}),
    }),
    signal: AbortSignal.timeout(40000),
  });
  let r = await send(true);
  if (r.status === 400) r = await send(false);
  if (!r.ok) return {};
  const j = await r.json();
  const cand = j.candidates?.[0];
  const text = (cand?.content?.parts ?? []).map((p: any) => p.text ?? "").join("").replace(/\*/g, "");
  const chunks = (cand?.groundingMetadata?.groundingChunks ?? []).filter((c: any) => c.maps?.uri)
    .map((c: any) => ({ title: String(c.maps.title ?? "Google Maps"), uri: String(c.maps.uri) }));
  const out: Record<string, any> = {};
  for (const block of text.split(/\n(?=\s*ID\s*:)/i)) {
    const id = Number((block.match(/ID\s*:\s*(\d+)/i) ?? [])[1]);
    const t = list[id - 1];
    if (!t) continue;
    const get = (k: string) => ((block.match(new RegExp(`^\\s*${k}\\s*:\\s*(.+)$`, "im")) ?? [])[1] ?? "").trim();
    const pv = get("PRICE_VERDICT").toLowerCase(), cv = get("COMPLAINTS_VERDICT").toLowerCase();
    const summary: Record<string, string> = {};
    for (const [k, key] of [["JOB", "job"], ["PRICE", "price"], ["RELIABILITY", "reliability"], ["QUALITY", "quality"], ["COMMUNICATION", "communication"], ["COMPLAINTS", "complaints"]]) {
      const v = get(k); if (v) summary[key] = v.slice(0, 240);
    }
    // sources for this business: Google Maps links whose title names it (distinctive words from its name)
    const words = t.business_name.toLowerCase().replace(/[’']s\b/g, "").split(/[^a-z]+/).filter((w) => w.length >= 4 && !/plumb|electric|service|sydney|solution|group|pty|roof|build/.test(w));
    const key = words[0] ?? t.business_name.toLowerCase().split(/\s+/)[0];
    const sources = chunks.filter((c: any) => c.title.toLowerCase().replace(/[’']/g, "'").includes(key)).slice(0, 8);
    // only trust a verdict that Google tied to this business's own reviews
    if (!sources.length || !(pv in PRICE_PTS) || !(cv in COMPLAINT_PENALTY)) continue;
    const jf = get("JOB_FIT").toLowerCase();
    out[t.id] = { price_verdict: pv, complaints_verdict: cv, job_fit: ["yes", "some", "no"].includes(jf) ? jf : null, summary, sources, disclosure: "Summarized with Gemini" };
  }
  return out;
}

// who to call first for an opinion on this job, and who usually comes after
function advice(p: any, tradeNames: Record<string, string>, aiTrade?: string | null, aiWhy?: string | null) {
  const ids: string[] = p.trade_ids ?? [];
  const first = aiTrade && ids.includes(aiTrade) ? aiTrade : (p.first_trade ?? ids[0] ?? null);
  if (!first) return { first: null, then: null };
  const why = aiTrade === first && aiWhy ? aiWhy : (first === p.first_trade ? p.first_why : null);
  const thenId = p.then_trade && p.then_trade !== first ? p.then_trade : (first !== p.first_trade ? p.first_trade : null);
  const thenWhy = thenId === p.then_trade ? p.then_why : null;
  return {
    first: { trade: first, label: tradeNames[first] ?? first, why: why ?? null },
    then: thenId ? { trade: thenId, label: tradeNames[thenId] ?? thenId, why: thenWhy } : null,
  };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  const unsubT = new URL(req.url).searchParams.get("unsub");
  if (unsubT !== null) {
    // one-click unsubscribe from the link in our emails (a click, or a mail app's one-click POST)
    const t = unsubT;
    if (/^[0-9a-f-]{36}$/.test(t)) {
      const { data: row } = await sb.from("result_sends").select("email").eq("unsub_token", t).maybeSingle();
      if (row) await sb.from("result_sends").update({ unsubscribed: true }).ilike("email", row.email);
      const { data: qr } = row ? { data: null } : await sb.from("quote_requests").select("email").eq("rate_token", t).maybeSingle();
      if (qr) { await sb.from("quote_requests").update({ unsubscribed: true }).ilike("email", qr.email); await sb.from("result_sends").update({ unsubscribed: true }).ilike("email", qr.email); }
    }
    return new Response(`<!doctype html><meta name="viewport" content="width=device-width"><body style="font:18px Arial;padding:40px;color:#0e1660"><h1 style="font-size:24px">You're unsubscribed.</h1><p>We won't email you again. <a href="https://getfixed.com.au">Back to Get Fixed</a></p>`, { headers: { "content-type": "text/html; charset=utf-8" } });
  }
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  const raw = await req.text();
  if (raw.length > 3_000_000) return json({ error: "Photo too large" }, 413);
  let b: any; try { b = JSON.parse(raw); } catch { return json({ error: "Bad request" }, 400); }
  const ip = (req.headers.get("x-forwarded-for") ?? "unknown").split(",")[0].trim();
  const cat = await catalog();

  if (b.action === "catalog") {
    return json({
      suburbs: cat.suburbs,
      ai: !!AKEY,
      problems: cat.problems.map((p) => ({ id: p.id, problem: p.problem, category: p.category, trade: p.trade_label, price: cat.prices[p.id] ? { low: cat.prices[p.id].price_low, high: cat.prices[p.id].price_high } : null })),
    });
  }

  if (b.action === "diagnose") {
    const text = String(b.text ?? "").slice(0, 500);
    const images = (Array.isArray(b.images) ? b.images : [b.image]).filter((x: unknown) => typeof x === "string" && x.startsWith("data:image/")).slice(0, 3) as string[];
    const image = images[0] ?? null;
    if (!text.trim() && !image) return json({ error: "Tell us what's wrong or add a photo" }, 400);
    let ai: any = null;
    if (AKEY) {
      // our own accuracy tests (with the loader token) skip the per-person limit, not the daily spend cap
      const evalTok = req.headers.get("x-loader-token");
      const { data: lt } = evalTok ? await sb.from("server_config").select("value").eq("key", "loader_token").maybeSingle() : { data: null };
      const isEval = !!evalTok && evalTok === lt?.value;
      const { data: okHit } = isEval ? { data: true } : await sb.rpc("api_hit", { p_key: "ai:" + ip, p_max: 25 });
      // hard daily cap across all users; past it we fall back to keyword matching
      const { data: okSpend } = okHit ? await sb.rpc("spend_ok", { p_service: "claude_diagnose" }) : { data: false };
      if (okHit && okSpend) {
        // photos are hard: start the stronger model at the same time, so a second look costs no extra wait.
        // words: the fast model is enough; when it's unsure, the one-tap question settles it.
        const strongP = images.length ? aiDiagnose(text, images, cat.problems, MODEL).catch(() => null) : null;
        try { ai = await aiDiagnose(text, images, cat.problems, FAST); } catch (e) { console.error("fast diagnose failed:", String(e).slice(0, 300)); ai = null; }
        if (!ai || !ai.problem_id || ai.confidence === "low") {
          let second: any = null;
          if (strongP) second = await strongP;
          else if (!ai || !ai.problem_id) { try { second = await aiDiagnose(text, images, cat.problems, MODEL); } catch { second = null; } }
          if (second && (second.problem_id || !ai)) ai = second;
        }
      }
    }
    const kw = keywordMatch(text, cat.problems);
    const best = ai?.problem_id ?? kw[0]?.id ?? null;
    const alts = [...new Set(ai ? ai.alternatives : kw.map((k) => k.id))].filter((x) => x !== best).slice(0, 3);
    const byId = (id: string) => cat.problems.find((p) => p.id === id);
    return json({
      method: ai ? "ai" : "keywords",
      model: ai?.model ?? null,
      match: best ? { id: best, problem: byId(best)?.problem, trade: byId(best)?.trade_label, ...advice(byId(best), cat.trades, ai?.problem_id === best ? ai?.call_first : null, ai?.problem_id === best ? ai?.first_why : null), confidence: ai?.confidence ?? (kw[0]?.s >= 4 ? "medium" : "low"), what_it_is: ai?.what_it_is ?? null, unsure_line: ai?.problem_id === best ? ai?.unsure_line ?? null : null, ask: ai?.problem_id === best ? ai?.ask ?? null : null, label_note: ai?.label_note ?? null, more_photo: ai?.problem_id === best ? ai?.more_photo ?? null : null, urgent: ai?.urgent ?? false } : null,
      alternatives: alts.map((id) => ({ id, problem: byId(id)?.problem, trade: byId(id)?.trade_label, hint: ai?.alt_hints?.[id] ?? null })),
      needs_photo_help: !!image && !ai,
    });
  }

  if (b.action === "quote_check") {
    // Free "Is my quote fair?" checker: read a quote (photo or words), or take a job and price, then compare with the fair range.
    const text = String(b.text ?? "").slice(0, 800);
    const image = typeof b.image === "string" ? b.image : null;
    let q: any = null;
    if ((text.trim() || image) && AKEY) {
      const { data: okHit } = await sb.rpc("api_hit", { p_key: "ai:" + ip, p_max: 25 });
      const { data: okSpend } = okHit ? await sb.rpc("spend_ok", { p_service: "claude_diagnose" }) : { data: false };
      if (okHit && okSpend) {
        try { q = await aiReadQuote(text, image, cat.problems, FAST); } catch { q = null; }
        if (!q || !q.problem_id || q.confidence === "low" || (image && q.total === null)) {
          try { const s2 = await aiReadQuote(text, image, cat.problems, MODEL); if (s2.problem_id || !q) q = s2; } catch { /* keep first */ }
        }
      }
    }
    const pid = (typeof b.problem_id === "string" && cat.problems.some((p) => p.id === b.problem_id)) ? b.problem_id : (q?.problem_id ?? (text ? keywordMatch(text, cat.problems)[0]?.id : null) ?? null);
    const p = pid ? cat.problems.find((x) => x.id === pid) : null;
    const total = Number(b.price) > 0 ? Math.round(Number(b.price)) : (q?.total ?? null);
    const pr = p ? cat.prices[p.id] ?? null : null;
    return json({
      read: q ? { job_in_words: q.job_in_words, total: q.total, gst: q.gst, callout_fee: q.callout_fee, items: q.items, more_than_one_job: q.more_than_one_job, confidence: q.confidence } : null,
      job: p ? { id: p.id, problem: p.problem, trade: p.trade_label, includes: p.usually_includes ?? [], excludes: p.usually_excludes ?? [], drivers: p.price_drivers ?? [], licence: p.nsw_licence_needed ?? null } : null,
      price: pr ? { low: pr.price_low, typical: pr.price_typical, high: pr.price_high } : null,
      total,
      verdict: total && pr ? quoteVerdict(total, pr) : null,
    });
  }

  if (b.action === "results") {
    const p = cat.problems.find((x) => x.id === b.problem_id);
    if (!p) return json({ error: "Unknown job" }, 400);
    const suburb = String(b.suburb ?? "").trim();
    const inArea = cat.suburbs.some((s) => s.toLowerCase() === suburb.toLowerCase());
    const AR = cat.areaOf[suburb.toLowerCase()] ?? AREA;
    const mode = ["value", "experience", "fastest"].includes(b.mode) ? b.mode : "value";
    const { data: okHit } = await sb.rpc("api_hit", { p_key: "res:" + ip, p_max: 300 });
    if (!okHit) return json({ error: "Too many searches today. Please try again tomorrow" }, 429);
    const pr = cat.prices[p.id] ?? null;
    const adv = advice(p, cat.trades, typeof b.trade === "string" ? b.trade : null, typeof b.why === "string" ? b.why.slice(0, 240) : null);
    const trade = adv.first?.trade ?? null;
    const job = {
      first: adv.first, then: adv.then,
      id: p.id, problem: p.problem, trade: p.trade_label, licence: p.nsw_licence_needed, safety: p.safety_first,
      includes: p.usually_includes, excludes: p.usually_excludes, drivers: p.price_drivers,
      price: pr ? { low: pr.price_low, typical: pr.price_typical, high: pr.price_high, basis: pr.basis, quotes: pr.sample_size } : null,
    };
    if (!inArea) return json({ job, in_area: false, picks: [] });

    const run = (t: string | null) => Promise.all([
      sb.rpc("fix_top3", { p_problem: p.id, p_area: AR, p_suburb: suburb, p_mode: mode, p_trade: t }),
      sb.rpc("fix_score_candidates", { p_problem: p.id, p_area: AR, p_suburb: suburb, p_trade: t }),
    ]);
    // fill to 3 with highly rated businesses we couldn't confirm yet, clearly labelled, low-risk trades only
    const fillFrom = (cs: any[] | null, have: number, trades: string[], unchecked: Set<string>) => {
      if (have >= 3) return [];
      const risky = trades.some((t) => HIGH_RISK.includes(t));
      return (cs ?? [])
        .filter((c: any) => !c.passed_gates && SOFT_GATES.includes(c.gate_fail_reason) && Number(c.rating) >= 4.5 && c.review_count >= 20
          && (!risky || (c.gate_fail_reason === "Licence not yet confirmed" && unchecked.has(c.tradie_id)))
          && trades.some((t: string) => DOES[t]?.test(c.business_name ?? "")))
        .sort((a: any, b: any) => Number(b.total) - Number(a.total))
        .slice(0, 3 - have)
        .map((c: any, i: number) => ({ rank: have + i + 1, tradie_id: c.tradie_id, business_name: c.business_name, total: c.total, reason: null, trusted: false, unconfirmed: c.gate_fail_reason }));
    };
    // top 3 for the trade to call first; only if that trade has nobody at all, widen to every trade for this job
    // businesses the NSW register hasn't been asked about yet (no licence on file at all, current or otherwise)
    const uncheckedOf = async (cs: any[] | null) => {
      const ids = (cs ?? []).filter((c: any) => c.gate_fail_reason === "Licence not yet confirmed").map((c: any) => c.tradie_id);
      if (!ids.length) return new Set<string>();
      const { data: rows } = await sb.from("tradie_licences").select("tradie_id").in("tradie_id", ids);
      const seen = new Set((rows ?? []).map((r: any) => r.tradie_id));
      return new Set<string>(ids.filter((i: string) => !seen.has(i)));
    };
    let [{ data: top }, { data: cands }]: any = await run(trade);
    let focused = !!trade && (p.trade_ids ?? []).length > 1;
    let fill = fillFrom(cands, (top ?? []).length, focused ? [trade!] : (p.trade_ids ?? []), await uncheckedOf(cands));
    if (trade && !(top ?? []).length && !fill.length) {
      [{ data: top }, { data: cands }] = await run(null); focused = false;
      fill = fillFrom(cands, (top ?? []).length, p.trade_ids ?? [], await uncheckedOf(cands));
    }
    // Deep check (value mode): Gemini reads all Google reviews of the top 5 and the score is adjusted for price and repeat complaints
    let verdicts: Record<string, any> = {};
    if (b.deep && mode === "value" && GEM && (cands ?? []).filter((c: any) => c.passed_gates).length >= 2) {
      const passed = (cands ?? []).filter((c: any) => c.passed_gates).sort((a: any, z: any) => Number(z.total) - Number(a.total)).slice(0, 10);
      const { data: pinfo } = await sb.from("tradies").select("id, business_name, suburb, phone, website, fixable_trusted, lat, lng").in("id", passed.map((c: any) => c.tradie_id));
      const seenKey = new Set<string>(), pool: any[] = [];
      for (const c of passed) {
        const i = (pinfo ?? []).find((x: any) => x.id === c.tradie_id); if (!i) continue;
        const k = String(i.phone ?? "").replace(/\D/g, "") || String(i.website ?? "").toLowerCase().replace(/^https?:\/\/(www\.)?/, "").split("/")[0] || i.id;
        if (seenKey.has(k)) continue; seenKey.add(k); pool.push({ c, i });
        if (pool.length === 6) break;
      }
      const { data: okG } = await sb.rpc("spend_ok", { p_service: "gemini_maps", p_units: 6 });
      if (okG && pool.length >= 2) {
        try { verdicts = await geminiCompare(pool.map((x) => x.i), pool[0].i.lat, pool[0].i.lng, p.problem); } catch { verdicts = {}; }
        if (Object.keys(verdicts).length) {
          const adj = pool.map(({ c, i }) => {
            const v = verdicts[c.tradie_id];
            // reviews show they really do this job: a little extra; related work only: a little less
            const jobAdj = v?.job_fit === "yes" ? 3 : v?.job_fit === "some" ? -3 : 0;
            const total = v ? Number(c.total) - Number(c.price_pts) + PRICE_PTS[v.price_verdict] - COMPLAINT_PENALTY[v.complaints_verdict] + jobAdj : Number(c.total);
            return { c, i, total, out: v?.job_fit === "no" };
          });
          // near-ties share a band of 3 points and their order rotates daily, same as the main ranking
          const topT = Math.max(...adj.map((x) => x.total)), day = new Date().toISOString().slice(0, 10);
          const hsh = (s: string) => { let h = 0; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) | 0; return h; };
          adj.sort((a, z) => Math.floor((topT - a.total) / 3) - Math.floor((topT - z.total) / 3) || hsh(a.c.tradie_id + day) - hsh(z.c.tradie_id + day));
          // remember what the reviews showed, so a business that doesn't do this work stays out next time too
          const learn = pool.map(({ c }) => ({ id: c.tradie_id, v: verdicts[c.tradie_id]?.job_fit })).filter((x) => x.v === "yes" || x.v === "no");
          if (learn.length && trade) await sb.from("tradie_trade_fit").upsert(learn.map((x) => ({ tradie_id: x.id, trade, verdict: x.v, checked_at: new Date().toISOString() })), { onConflict: "tradie_id,trade" });
          // anyone whose reviews show a different kind of work drops out of the top 3 (unless that would leave nobody)
          const kept = adj.filter((x) => !x.out);
          adj.splice(0, adj.length, ...(kept.length ? kept : adj).slice(0, 3));
          top = adj.map((x, n) => ({ rank: n + 1, tradie_id: x.c.tradie_id, business_name: x.c.business_name, total: Math.round(x.total * 10) / 10,
            reason: x.c.review_count > 0 ? `${x.c.rating}★ from ${x.c.review_count} reviews` : null, trusted: !!x.i.fixable_trusted, is_sample: false }));
          fill = [];
        }
      }
    }
    const all: any[] = [...(top ?? []), ...fill];
    // one newer local business that passed every check but has few reviews so far, shown after the top 3 and clearly labelled
    if (all.length) {
      const inTop = new Set(all.map((t: any) => t.tradie_id));
      // Rising local: a smaller local business with excellent reviews that passed every check, not already in the top 3
      const minTop = Math.min(...all.map((t: any) => Number(t.total) || 0));
      const nb = (cands ?? []).filter((c: any) => c.passed_gates && !inTop.has(c.tradie_id) && verdicts[c.tradie_id]?.job_fit !== "no"
          && c.review_count >= 5 && c.review_count <= 60 && Number(c.rating) >= 4.7 && Number(c.fit_pts) >= 19 && Number(c.total) >= minTop - 12)
        .sort((a: any, z: any) => Number(z.blended_rating) - Number(a.blended_rating) || Number(z.total) - Number(a.total))[0];
      if (nb) all.push({ rank: null, tradie_id: nb.tradie_id, business_name: nb.business_name, total: nb.total, reason: null, trusted: false, newcomer: true });
    }
    // one paid spot UNDER the top 3, always labelled: only for a business that passed every check with a strong score,
    // for this job's trade and this area, and never one already in the top 3. Paying never changes anyone's rank.
    if (all.length) {
      const inAll = new Set(all.map((t: any) => t.tradie_id));
      const ok = (cands ?? []).filter((c: any) => c.passed_gates && Number(c.total) >= SPONSOR_MIN && !inAll.has(c.tradie_id) && verdicts[c.tradie_id]?.job_fit !== "no");
      if (ok.length) {
        const today = new Date().toISOString().slice(0, 10);
        const { data: sp } = await sb.from("sponsorships").select("tradie_id, trades, area_ids, ends_on").eq("active", true).lte("starts_on", today)
          .in("tradie_id", ok.map((c: any) => c.tradie_id));
        const tradesNow = focused && trade ? [trade] : (p.trade_ids ?? []);
        const live = (sp ?? []).filter((s: any) => (!s.ends_on || s.ends_on >= today) && (!s.area_ids || s.area_ids.includes(AR))
          && (!s.trades || s.trades.some((t: string) => tradesNow.includes(t))));
        // more than one sponsor for the same job and area: share the spot fairly, at random
        const pickS = live.length ? live[Math.floor(Math.random() * live.length)] : null;
        const c = pickS ? ok.find((x: any) => x.tradie_id === pickS.tradie_id) : null;
        if (c) all.push({ rank: null, tradie_id: c.tradie_id, business_name: c.business_name, total: c.total, reason: null, trusted: false, sponsored: true });
      }
    }
    const ids = all.map((t: any) => t.tradie_id);
    const [{ data: info }, { data: lics }, { data: area }, { data: recs }] = await Promise.all([
      sb.from("tradies").select("id, business_name, suburb, phone, website, lat, lng, trusted_disclosure, fixable_trusted, google_place_id").in("id", ids.length ? ids : ["00000000-0000-0000-0000-000000000000"]),
      sb.from("tradie_licences").select("tradie_id, licence_number, licence_class, status, expiry_date").in("tradie_id", ids.length ? ids : ["00000000-0000-0000-0000-000000000000"]).eq("status", "current"),
      sb.from("areas").select("centre_lat, centre_lng").eq("id", AR).single(),
      sb.from("tradie_records").select("tradie_id, kind, record_date, serious").in("tradie_id", ids.length ? ids : ["00000000-0000-0000-0000-000000000000"]).eq("kind", "cancellations").eq("serious", false),
    ]);
    const km = (a: any) => {
      if (a?.lat == null || area?.centre_lat == null) return null;
      const R = 6371, t = Math.PI / 180, dLat = (a.lat - area.centre_lat) * t, dLng = (a.lng - area.centre_lng) * t;
      const h = Math.sin(dLat / 2) ** 2 + Math.cos(area.centre_lat * t) * Math.cos(a.lat * t) * Math.sin(dLng / 2) ** 2;
      return Math.round(2 * R * Math.asin(Math.sqrt(h)) * 10) / 10;
    };
    const words = [...(p.search_keywords ?? []), ...String(p.problem).toLowerCase().split(/\W+/).filter((w: string) => w.length > 3)].map((w: string) => String(w).toLowerCase());
    // live Google reviews cost money per lookup: capped per day across all users, cards still work without them
    const { data: okReviews } = all.length ? await sb.rpc("spend_ok", { p_service: "google_reviews", p_units: all.length }) : { data: false };
    const quotes = await Promise.all(all.map((t: any) => !okReviews ? null : liveReviews(((info ?? []).find((x: any) => x.id === t.tradie_id) ?? {}).google_place_id ?? null, words)));
    const picks = all.map((t: any, idx: number) => {
      const c = (cands ?? []).find((x: any) => x.tradie_id === t.tradie_id) ?? {};
      const i = (info ?? []).find((x: any) => x.id === t.tradie_id) ?? {};
      const l = (lics ?? []).filter((x: any) => x.tradie_id === t.tradie_id);
      const why: string[] = [];
      const oldC = (recs ?? []).filter((x: any) => x.tradie_id === t.tradie_id && x.record_date).map((x: any) => Number(String(x.record_date).slice(0, 4)));
      if (l.length) { why.push(`${l[0].licence_class} licence current on the NSW register`); why.push("No serious record on the NSW register"); }
      else if (!job.licence || /^none/i.test(job.licence)) why.push("No NSW licence needed for this job");
      if (t.unconfirmed) why.length = 0;
      if (c.years_in_business >= 1) why.push(`Licensed for ${Math.floor(c.years_in_business)} years`);
      if (c.review_count > 0) why.push(`${c.rating}★ from ${c.review_count} Google reviews`);
      if (t.newcomer) why.push("Rising local: a smaller local business with excellent reviews, checked like the rest");
      if (c.similar_jobs > 0) why.push(`${c.similar_jobs} of ${c.reviews_read} recent reviews mention this kind of job`);
      return {
        id: t.tradie_id, rank: t.rank, name: t.business_name, suburb: i.suburb ?? null, km: km(i), score: Math.round(Number(t.total)),
        headline: t.reason || null, why, rating: c.rating ?? null, reviews: c.review_count ?? 0,
        licence: l[0] ? { number: l[0].licence_number, cls: l[0].licence_class, expires: l[0].expiry_date } : null,
        phone: i.phone ?? null, website: i.website ?? null,
        trusted: !!t.trusted, disclosure: t.trusted ? i.trusted_disclosure : null,
        confirmed: !t.unconfirmed,
        newcomer: !!t.newcomer,
        sponsored: !!t.sponsored,
        review: quotes[idx]?.main ?? null,
        on_price: quotes[idx]?.price ?? null,
        on_service: quotes[idx]?.service ?? null,
        parts: c.tradie_id ? (() => {
          const v = verdicts[t.tradie_id];
          return { reviews: Number(c.reviews_pts ?? 0) - (v ? COMPLAINT_PENALTY[v.complaints_verdict] : 0), trust: Number(c.legit_pts ?? 0), fit: Number(c.fit_pts ?? 0),
                   price: v ? PRICE_PTS[v.price_verdict] : Number(c.price_pts ?? 0), price_basis: v && v.price_verdict !== "not mentioned" ? "reviews" : null };
        })() : null,
        gsum: verdicts[t.tradie_id] ? { summary: verdicts[t.tradie_id].summary, sources: verdicts[t.tradie_id].sources, disclosure: verdicts[t.tradie_id].disclosure, price_verdict: verdicts[t.tradie_id].price_verdict, job_fit: verdicts[t.tradie_id].job_fit ?? null } : null,
        note: null, // past non-serious cancellations still count in the checks, but aren't shown on public cards
        caution: t.unconfirmed ? (t.unconfirmed === "Licence not yet confirmed" ? "Licence not yet checked. Ask for their licence number and check it on the NSW Fair Trading website before work starts." : "Business registration not yet confirmed. Ask for their ABN before work starts.") : null,
      };
    });
    const checked = (cands ?? []).length, passed = (cands ?? []).filter((x: any) => x.passed_gates).length, unconfirmed = fill.length;
    return json({ job, in_area: true, mode, focused, picks, checked, passed, unconfirmed, deep: Object.keys(verdicts).length > 0 });
  }
  if (b.action === "send") {
    // email someone their top 3: no account, just the address they typed
    const email = String(b.email ?? "").trim().toLowerCase();
    if (!/^[^\s@]{1,64}@[^\s@]+\.[a-z]{2,}$/.test(email) || email.length > 200) return json({ error: "That email doesn't look right." }, 400);
    const p = cat.problems.find((x) => x.id === b.problem_id);
    const ids = (Array.isArray(b.tradie_ids) ? b.tradie_ids : []).filter((x: any) => /^[0-9a-f-]{36}$/.test(String(x))).slice(0, 3);
    if (!p || !ids.length) return json({ error: "Nothing to send yet." }, 400);
    const { data: okHit } = await sb.rpc("api_hit", { p_key: "send:" + ip, p_max: 10 });
    if (!okHit) return json({ error: "That's a lot of emails for today. Try again tomorrow." }, 429);
    const { count } = await sb.from("result_sends").select("id", { count: "exact", head: true }).ilike("email", email).gte("created_at", new Date(Date.now() - 864e5).toISOString());
    if ((count ?? 0) >= 5) return json({ error: "We've already sent a few to that address today." }, 429);
    const [{ data: ts }, { data: sig }] = await Promise.all([
      sb.from("tradies").select("id, business_name, phone, suburb").in("id", ids).eq("status", "active"),
      sb.from("tradie_review_signals").select("tradie_id, rating, review_count").in("tradie_id", ids),
    ]);
    const picks = ids.map((id: string) => {
      const t = (ts ?? []).find((x: any) => x.id === id); if (!t) return null;
      const g = (sig ?? []).find((x: any) => x.tradie_id === id);
      return { id, name: t.business_name, phone: t.phone, suburb: t.suburb, rating: g?.rating ?? null, reviews: g?.review_count ?? 0 };
    }).filter(Boolean);
    if (!picks.length) return json({ error: "Nothing to send yet." }, 400);
    const suburb = String(b.suburb ?? "").slice(0, 60);
    const due = new Date(Date.now() + 7 * 864e5).toISOString().slice(0, 10);
    const { data: row, error } = await sb.from("result_sends").insert({ email, problem_id: p.id, suburb, picks, consent: "Send my top 3; check in once after the job", checkin_due: due }).select("id, unsub_token").single();
    if (error || !row) return json({ error: "Couldn't save that. Please try again." }, 500);
    const { data: blocked } = await sb.from("result_sends").select("id").ilike("email", email).eq("unsubscribed", true).limit(1);
    if (blocked?.length) { await sb.from("result_sends").update({ unsubscribed: true }).eq("id", row.id); return json({ ok: true }); }
    if (!RESEND) return json({ ok: true, queued: true });
    const { data: okSpend } = await sb.rpc("spend_ok", { p_service: "resend_email" });
    if (!okSpend) { await sb.from("result_sends").update({ send_error: "daily cap" }).eq("id", row.id); return json({ ok: true, queued: true }); }
    const unsubUrl = `${FN_URL}?unsub=${row.unsub_token}`;
    try {
      const r = await fetch("https://api.resend.com/emails", {
        method: "POST", headers: { authorization: `Bearer ${RESEND}`, "content-type": "application/json" },
        body: JSON.stringify({ from: FROM, to: [email], subject: `Your top 3 for ${p.problem.toLowerCase()}`, html: resultsEmail(p.problem, suburb, cat.prices[p.id], picks, unsubUrl),
          headers: { "List-Unsubscribe": `<${unsubUrl}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" } }),
        signal: AbortSignal.timeout(10000),
      });
      if (!r.ok) { await sb.from("result_sends").update({ send_error: `resend ${r.status}: ${(await r.text()).slice(0, 200)}` }).eq("id", row.id); return json({ ok: true, queued: true }); }
      await sb.from("result_sends").update({ sent_at: new Date().toISOString() }).eq("id", row.id);
      return json({ ok: true, sent: true });
    } catch (e) { await sb.from("result_sends").update({ send_error: String(e).slice(0, 200) }).eq("id", row.id); return json({ ok: true, queued: true }); }
  }
  if (b.action === "checkins") {
    // run once a day by the database's scheduler: the check-in email, a week after someone's top 3 was sent
    const { data: cfg } = await sb.from("server_config").select("value").eq("key", "loader_token").single();
    if (!cfg || req.headers.get("x-loader-token") !== cfg.value) return json({ error: "forbidden" }, 403);
    if (!RESEND) return json({ sent: 0, note: "no Resend key" });
    const today = new Date().toISOString().slice(0, 10);
    const { data: due } = await sb.from("result_sends").select("id, email, problem_id, picks, unsub_token, rate_token")
      .not("sent_at", "is", null).is("checkin_sent_at", null).is("outcome", null).eq("unsubscribed", false).lte("checkin_due", today).order("created_at").limit(40);
    let sent = 0; const seen = new Set<string>(); const errors: string[] = [];
    for (const r of due ?? []) {
      // one check-in per person at a time, about their latest job
      if (seen.has(r.email)) { await sb.from("result_sends").update({ checkin_sent_at: new Date().toISOString(), send_error: "skipped: newer check-in" }).eq("id", r.id); continue; }
      seen.add(r.email);
      const { data: unsub } = await sb.from("result_sends").select("id").ilike("email", r.email).eq("unsubscribed", true).limit(1);
      if (unsub?.length) { await sb.from("result_sends").update({ checkin_sent_at: new Date().toISOString(), send_error: "unsubscribed" }).eq("id", r.id); continue; }
      const { data: okSpend } = await sb.rpc("spend_ok", { p_service: "resend_email" }); if (!okSpend) break;
      const p = cat.problems.find((x) => x.id === r.problem_id); if (!p) continue;
      const unsubUrl = `${FN_URL}?unsub=${r.unsub_token}`;
      const res = await fetch("https://api.resend.com/emails", {
        method: "POST", headers: { authorization: `Bearer ${RESEND}`, "content-type": "application/json" },
        body: JSON.stringify({ from: FROM, to: [r.email], subject: `How did your ${p.problem.toLowerCase()} go?`, html: checkinEmail(p.problem, r.picks ?? [], r.rate_token, unsubUrl),
          headers: { "List-Unsubscribe": `<${unsubUrl}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" } }),
      }).catch((e) => ({ ok: false, status: 0, text: async () => String(e) } as any));
      if (!res.ok) { errors.push(`${res.status}`); continue; }
      await sb.from("result_sends").update({ checkin_sent_at: new Date().toISOString() }).eq("id", r.id); sent++;
    }
    // quote check-ins (star email): only once switched on in server_config
    const { data: live } = await sb.from("server_config").select("value").eq("key", "quote_checkins_live").maybeSingle();
    let qsent = 0;
    if (live?.value === "true") {
      const { data: qd } = await sb.from("quote_requests").select("id, email, problem_id, tradie_id, rate_token")
        .eq("is_test", false).eq("status", "sent").is("checkin_sent_at", null).is("rated_at", null).eq("unsubscribed", false)
        .lte("checkin_due", new Date().toISOString()).order("created_at").limit(40);
      for (const q of qd ?? []) {
        if (seen.has(q.email)) { await sb.from("quote_requests").update({ checkin_sent_at: new Date().toISOString(), send_error: "skipped: one check-in per day" }).eq("id", q.id); continue; }
        seen.add(q.email);
        const [{ data: u1 }, { data: u2 }] = await Promise.all([
          sb.from("result_sends").select("id").ilike("email", q.email).eq("unsubscribed", true).limit(1),
          sb.from("quote_requests").select("id").ilike("email", q.email).eq("unsubscribed", true).limit(1),
        ]);
        if (u1?.length || u2?.length) { await sb.from("quote_requests").update({ checkin_sent_at: new Date().toISOString(), send_error: "unsubscribed" }).eq("id", q.id); continue; }
        const { data: okSpend } = await sb.rpc("spend_ok", { p_service: "resend_email" }); if (!okSpend) break;
        const p = cat.problems.find((x) => x.id === q.problem_id);
        const { data: t } = await sb.from("tradies").select("business_name").eq("id", q.tradie_id).maybeSingle();
        const unsubUrl = `${FN_URL}?unsub=${q.rate_token}`;
        const res = await fetch("https://api.resend.com/emails", {
          method: "POST", headers: { authorization: `Bearer ${RESEND}`, "content-type": "application/json" },
          body: JSON.stringify({ from: FROM, to: [q.email], subject: `How did ${t?.business_name ?? "your tradie"} go?`, html: quoteCheckinEmail(p?.problem ?? "Your job", t?.business_name ?? "the tradie", q.rate_token, unsubUrl),
            headers: { "List-Unsubscribe": `<${unsubUrl}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" } }),
        }).catch((e) => ({ ok: false, status: 0 } as any));
        if (!res.ok) { errors.push(`q${res.status}`); continue; }
        await sb.from("quote_requests").update({ checkin_sent_at: new Date().toISOString() }).eq("id", q.id); qsent++;
      }
    }
    return json({ sent, qsent, errors });
  }
  if (b.action === "rate_info" || b.action === "rate") {
    // the check-in link: a verified rating from someone we actually sent to these tradies
    const tok = String(b.token ?? "");
    if (!/^[0-9a-f-]{36}$/.test(tok)) return json({ error: "That link isn't right." }, 400);
    const { data: s } = await sb.from("result_sends").select("id, email, problem_id, suburb, picks, outcome, rated_tradie").eq("rate_token", tok).maybeSingle();
    if (!s) return json({ error: "That link has expired." }, 404);
    const p = cat.problems.find((x) => x.id === s.problem_id);
    const picks = (s.picks ?? []).map((t: any) => ({ id: t.id, name: t.name }));
    if (b.action === "rate_info") return json({ problem: p?.problem ?? "your job", picks, done: !!s.outcome });
    const outcome = ["used", "someone_else", "not_yet"].includes(b.outcome) ? b.outcome : null;
    if (!outcome) return json({ error: "Pick an answer." }, 400);
    if (outcome !== "used") { await sb.from("result_sends").update({ outcome, rated_at: new Date().toISOString() }).eq("id", s.id); return json({ ok: true }); }
    const tid = String(b.tradie_id ?? ""), stars = Math.round(Number(b.stars));
    if (!picks.some((t: any) => t.id === tid)) return json({ error: "Pick who you used." }, 400);
    if (!(stars >= 1 && stars <= 5)) return json({ error: "Tap a star rating." }, 400);
    const yn = (v: any, good: number, bad: number) => v === true ? good : v === false ? bad : stars;
    let { data: cust } = await sb.from("customers").select("id").ilike("email", s.email).maybeSingle();
    if (!cust) ({ data: cust } = await sb.from("customers").insert({ email: s.email, suburb: s.suburb }).select("id").single());
    if (!cust) return json({ error: "Couldn't save that. Please try again." }, 500);
    await sb.from("ratings").delete().eq("customer_id", cust.id).eq("tradie_id", tid).eq("source", "email_checkin");
    const { error } = await sb.from("ratings").insert({
      customer_id: cust.id, tradie_id: tid, quality: stars, communication: stars, respect: stars,
      price: yn(b.fair_price, 5, 2), on_time: yn(b.on_time, 5, 2), hire_again: stars >= 4,
      comment: String(b.comment ?? "").trim().slice(0, 600) || null, verified: true, published: true, source: "email_checkin",
    });
    if (error) return json({ error: "Couldn't save that. Please try again." }, 500);
    await sb.from("result_sends").update({ outcome, rated_tradie: tid, rated_at: new Date().toISOString() }).eq("id", s.id);
    return json({ ok: true });
  }
  if (b.action === "qrate_info" || b.action === "qrate") {
    // the star link from the quote check-in email: saved a step at a time, so even one tap counts
    const tok = String(b.token ?? "");
    if (!/^[0-9a-f-]{36}$/.test(tok)) return json({ error: "That link isn't right." }, 400);
    const { data: q } = await sb.from("quote_requests").select("id, email, name, problem_id, suburb, tradie_id, is_test, rated_at, outcome").eq("rate_token", tok).maybeSingle();
    if (!q) return json({ error: "That link has expired." }, 404);
    const p = cat.problems.find((x) => x.id === q.problem_id);
    const { data: t } = await sb.from("tradies").select("business_name, google_place_id").eq("id", q.tradie_id).maybeSingle();
    const pr = q.problem_id ? cat.prices[q.problem_id] : null;
    const { data: existing } = await sb.from("ratings").select("id, quality, on_time, paid, went_ahead, hire_again, tags").eq("quote_request_id", q.id).maybeSingle();
    const TAGS = ["On time", "Tidy", "Fair price", "Friendly", "Explained it well", "Fixed it first time"];
    if (b.action === "qrate_info") {
      return json({ tradie: t?.business_name ?? "the tradie", problem: p?.problem ?? "your job",
        price: pr ? { low: pr.price_low, typical: pr.price_typical, high: pr.price_high } : null, outcome: q.outcome,
        done: !!(existing && existing.hire_again !== null) || q.outcome === "not_used", stars: existing?.quality ?? null,
        tags: existing?.tags ?? [], paid: existing?.paid ?? null, suburb: q.suburb ?? "",
        review_url: t?.google_place_id ? `https://search.google.com/local/writereview?placeid=${encodeURIComponent(t.google_place_id)}` : null });
    }
    if (b.not_used === true) {
      await sb.from("quote_requests").update({ outcome: "not_used", rated_at: new Date().toISOString() }).eq("id", q.id);
      return json({ ok: true });
    }
    const patch: Record<string, unknown> = {};
    const stars = Math.round(Number(b.stars));
    if (stars >= 1 && stars <= 5) Object.assign(patch, { quality: stars, communication: stars, respect: stars });
    const OT: Record<string, number> = { on_time: 5, late: 3, no_show: 1 };
    if (typeof b.on_time === "string" && OT[b.on_time]) patch.on_time = OT[b.on_time];
    if (b.paid === 0 || b.paid === "none") { patch.went_ahead = false; patch.paid = null; }
    else if (Number.isFinite(Number(b.paid)) && Number(b.paid) > 0 && Number(b.paid) < 200000) { patch.went_ahead = true; patch.paid = Math.round(Number(b.paid)); }
    if (typeof b.again === "boolean") patch.hire_again = b.again;
    if (typeof b.diag_right === "boolean") patch.diag_right = b.diag_right;
    if (Array.isArray(b.tags)) { patch.tags = b.tags.filter((x: unknown) => TAGS.includes(String(x))).slice(0, 6); if ((patch.tags as string[]).includes("On time") && !patch.on_time) patch.on_time = 5; }
    if (!Object.keys(patch).length) return json({ error: "Pick an answer." }, 400);
    if (!existing && !patch.quality) return json({ error: "Tap a star rating first." }, 400);
    if (patch.paid && pr && pr.price_high) patch.price = Number(patch.paid) <= pr.price_high ? 5 : Number(patch.paid) <= pr.price_high * 1.3 ? 3 : 1;
    if (existing) {
      const { error } = await sb.from("ratings").update(patch).eq("id", existing.id);
      if (error) return json({ error: "Couldn't save that. Please try again." }, 500);
    } else {
      let { data: cust } = await sb.from("customers").select("id").ilike("email", q.email).maybeSingle();
      if (!cust) ({ data: cust } = await sb.from("customers").insert({ email: q.email, name: q.name, suburb: q.suburb }).select("id").single());
      if (!cust) return json({ error: "Couldn't save that. Please try again." }, 500);
      const { error } = await sb.from("ratings").insert({ ...patch, customer_id: cust.id, tradie_id: q.tradie_id, quote_request_id: q.id, problem_id: q.problem_id, suburb: q.suburb,
        verified: true, published: !q.is_test, flagged: !!q.is_test, source: "quote_checkin" });
      if (error) return json({ error: "Couldn't save that. Please try again." }, 500);
    }
    await sb.from("quote_requests").update({ outcome: "used", rated_at: new Date().toISOString() }).eq("id", q.id);
    return json({ ok: true });
  }
  if (b.action === "checkin_test") {
    // sends the quote check-in for our latest test request to our own inbox, so we can see it before it goes live
    const { data: cfg } = await sb.from("server_config").select("key, value").in("key", ["loader_token", "lead_notify_email"]);
    const conf = Object.fromEntries((cfg ?? []).map((c: any) => [c.key, c.value]));
    if (req.headers.get("x-loader-token") !== conf.loader_token) return json({ error: "forbidden" }, 403);
    const { data: q } = await sb.from("quote_requests").select("id, problem_id, tradie_id, rate_token").eq("is_test", true).order("created_at", { ascending: false }).limit(1).maybeSingle();
    if (!q) return json({ error: "no test request" }, 404);
    await sb.from("quote_requests").update({ rated_at: null, outcome: null }).eq("id", q.id);
    await sb.from("ratings").delete().eq("quote_request_id", q.id);
    const p = cat.problems.find((x) => x.id === q.problem_id);
    const { data: t } = await sb.from("tradies").select("business_name").eq("id", q.tradie_id).maybeSingle();
    const to = String(b.to ?? conf.lead_notify_email ?? "hello@getfixed.com.au");
    const unsubUrl = `${FN_URL}?unsub=${q.rate_token}`;
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST", headers: { authorization: `Bearer ${RESEND}`, "content-type": "application/json" },
      body: JSON.stringify({ from: FROM, to: [to], subject: `[TEST] How did ${t?.business_name ?? "it"} go?`, html: quoteCheckinEmail(p?.problem ?? "Your job", t?.business_name ?? "the tradie", q.rate_token, unsubUrl) }),
    });
    return json({ ok: r.ok, to, status: r.status });
  }
  if (b.action === "summary") {
    // loaded by each card after the results show, so the page never waits for it
    const id = String(b.tradie_id ?? "");
    if (!GEM || !/^[0-9a-f-]{36}$/.test(id)) return json({ summary: null });
    const { data: okHit } = await sb.rpc("api_hit", { p_key: "sum:" + ip, p_max: 60 });
    if (!okHit) return json({ summary: null });
    const { data: t } = await sb.from("tradies").select("business_name, suburb, phone, lat, lng, status").eq("id", id).single();
    if (!t || t.status !== "active") return json({ summary: null });
    const { data: okSpend } = await sb.rpc("spend_ok", { p_service: "gemini_maps" });
    if (!okSpend) return json({ summary: null });
    try { return json(await geminiSummary(t)); } catch { return json({ summary: null }); }
  }
  if (b.action === "ask") {
    // a follow-up question about this job, answered like a knowledgeable tradie mate
    const q = String(b.question ?? "").trim().slice(0, 300);
    const p = cat.problems.find((x) => x.id === b.problem_id);
    if (!q || !p) return json({ error: "Ask a question about your job" }, 400);
    if (!AKEY) return json({ answer: "I can't answer questions just yet. Give one of the tradies a call, they'll talk you through it." });
    const { data: okHit } = await sb.rpc("api_hit", { p_key: "ask:" + ip, p_max: 30 });
    if (!okHit) return json({ error: "That's a lot of questions for one day. Try again tomorrow." }, 429);
    const { data: okSpend } = await sb.rpc("spend_ok", { p_service: "claude_ask" });
    if (!okSpend) return json({ answer: "I've answered a lot of questions today. Give one of the tradies a call, they'll talk you through it." });
    const pr = cat.prices[p.id];
    const names = (Array.isArray(b.tradies) ? b.tradies : []).slice(0, 5).map((t: any) => String(t).slice(0, 80)).join(", ");
    const ctx = `Job: ${p.problem}. Trade: ${p.trade_label}. NSW licence needed: ${p.nsw_licence_needed ?? "none"}. Fair price in Sydney:${pr ? `$${pr.price_low} to $${pr.price_high}, typical $${pr.price_typical}` : "not known"}. Usually includes: ${(p.usually_includes ?? []).join("; ")}. Usually extra: ${(p.usually_excludes ?? []).join("; ")}. Price depends on: ${(p.price_drivers ?? []).join("; ")}. Safety note: ${p.safety_first ?? "none"}. Tradies we recommended: ${names || "none yet"}.`;
    try {
      const r = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "x-api-key": AKEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
        body: JSON.stringify({ model: FAST, max_tokens: 1000, system:
`You are "your Get Fixed mate": a friendly, straight-talking Sydney tradie helping a homeowner. Reply in 1 to 3 short sentences of plain Australian English, no jargon, no lists, no markdown.
Rules: Never tell anyone to do electrical, gas, or licensed plumbing work themselves; in NSW that must be done by a licensed tradie, so say so kindly. Simple safe DIY (like turning off a tap's isolation valve) is fine to mention. If there is danger (gas smell, sparks, water near power, structural cracks), say to stay safe and call a professional now, and 000 for an emergency. Use the price and context given; don't invent other prices. Don't recommend businesses other than the ones listed. If the question isn't about their home job, say you can only help with this job.`,
          messages: [{ role: "user", content: `${ctx}\n\nTheir question: "${q}"` }] }),
        signal: AbortSignal.timeout(15000),
      });
      const j = await r.json();
      let answer = (j.content ?? []).map((c: any) => c.text ?? "").join("").trim();
      if (j.stop_reason === "max_tokens" || answer.length > 600) { const cut = answer.slice(0, 600); const end = Math.max(cut.lastIndexOf(". "), cut.lastIndexOf("! "), cut.lastIndexOf("? ")); answer = end > 40 ? cut.slice(0, end + 1) : cut; }
      return json({ answer: answer || "Best to ask one of the tradies, they'll know once they see it." });
    } catch { return json({ answer: "I couldn't think that one through just now. Give one of the tradies a call, they'll sort you out." }); }
  }
  return json({ error: "Unknown action" }, 400);
});

