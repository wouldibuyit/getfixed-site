// Get Fixed: "Get a quote". A homeowner picks one tradie from their top 3; we send that tradie the job
// (problem, suburb, fair price, photo, timing) and the homeowner's contact details, and send the homeowner a copy.
// Actions: which {ids} -> ids that can take requests; send {...}; GET ?stop=<request id> -> tradie opts out of requests.
import { createClient } from "jsr:@supabase/supabase-js@2";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const RESEND = Deno.env.get("RESEND_API_KEY") ?? "";
const FROM = Deno.env.get("RESEND_FROM") ?? "Get Fixed <hello@getfixed.com.au>";
const FN = "https://ingvyewtalnxpykkjwqm.supabase.co/functions/v1/gf-quote";
const CORS = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type", "access-control-allow-methods": "POST, GET, OPTIONS" };
const json = (o: unknown, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...CORS, "content-type": "application/json" } });
const esc = (s: unknown) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
const money = (n: number) => "$" + Math.round(n).toLocaleString("en-AU");
const TIMING: Record<string, string> = { asap: "As soon as possible", week: "This week", month: "This month", pricing: "Just getting prices" };
const okMail = (e: string) => /^[^\s@]{1,64}@[^\s@]+\.[a-z]{2,}$/i.test(e) && e.length <= 120;
const normPhone = (p: string) => { let d = p.replace(/[^\d+]/g, ""); if (d.startsWith("+61")) d = "0" + d.slice(3); return /^0[2-478]\d{8}$/.test(d) ? d : ""; };
const prettyPhone = (d: string) => d.startsWith("04") ? `${d.slice(0, 4)} ${d.slice(4, 7)} ${d.slice(7)}` : `(${d.slice(0, 2)}) ${d.slice(2, 6)} ${d.slice(6)}`;

async function mail(to: string[], subject: string, html: string, extra: Record<string, unknown> = {}) {
  if (!RESEND) return "no RESEND_API_KEY";
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { authorization: `Bearer ${RESEND}`, "content-type": "application/json" },
    body: JSON.stringify({ from: FROM, to, subject, html, ...extra }), signal: AbortSignal.timeout(15000),
  });
  return r.ok ? "" : `resend ${r.status}: ${(await r.text()).slice(0, 200)}`;
}
const shell = (body: string) => `<div style="font-family:Arial,Helvetica,sans-serif;background:#EEF0FD;padding:24px 12px"><div style="max-width:560px;margin:0 auto;background:#fff;border-radius:18px;overflow:hidden">
<div style="background:#1F2FC9;color:#fff;padding:18px 22px;font-weight:900;font-size:20px;letter-spacing:.5px">GET <span style="color:#FFD23F">FIXED</span></div>
<div style="padding:22px;color:#0E1660;font-size:16px;line-height:1.5">${body}</div></div>
<p style="max-width:560px;margin:12px auto 0;color:#4A5190;font-size:12px;text-align:center">Get Fixed · getfixed.com.au · ABN 15 563 248 183</p></div>`;
const row = (k: string, v: string) => `<tr><td style="padding:6px 12px 6px 0;color:#4A5190;vertical-align:top;white-space:nowrap">${k}</td><td style="padding:6px 0;font-weight:700">${v}</td></tr>`;

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  const url = new URL(req.url);

  // tradie asks to stop getting requests (link in every request email)
  if (req.method === "GET") {
    const id = url.searchParams.get("stop") ?? "";
    const { data: q } = /^[0-9a-f-]{36}$/.test(id) ? await sb.from("quote_requests").select("tradie_id").eq("id", id).single() : { data: null };
    if (q?.tradie_id) await sb.from("tradies").update({ leads_opt_out: true }).eq("id", q.tradie_id);
    return new Response(shell(q ? "<b>Done.</b> We won't send you any more quote requests. Changed your mind? Reply to any of our emails." : "That link didn't work. Reply to the email and we'll sort it out."), { headers: { "content-type": "text/html; charset=utf-8" } });
  }

  const b = await req.json().catch(() => ({}));

  if (b.action === "which") {
    const ids = (Array.isArray(b.ids) ? b.ids : []).filter((x: string) => /^[0-9a-f-]{36}$/.test(x)).slice(0, 8);
    if (!ids.length) return json({ ids: [] });
    const { data } = await sb.from("tradies").select("id, email, leads_opt_out").in("id", ids).eq("status", "active");
    return json({ ids: (data ?? []).filter((t) => t.email && okMail(t.email) && !t.leads_opt_out).map((t) => t.id) });
  }

  const tok = (v: unknown) => (/^[0-9a-f-]{36}$/.test(String(v ?? "")) ? String(v) : "");
  const jobOf = async (pid: string | null) => {
    let job = "", price = "";
    if (pid) {
      const { data: p } = await sb.from("problems").select("problem").eq("id", pid).single();
      job = p?.problem ?? "";
      const { data: pr } = await sb.from("price_ranges").select("price_low, price_high, area_id").eq("problem_id", pid).limit(5);
      const r = (pr ?? []).find((x) => x.area_id === "eastern-suburbs") ?? (pr ?? [])[0];
      if (r) price = `${money(r.price_low)}–${money(r.price_high)}`;
    }
    return { job, price };
  };
  const QCOLS = "id, created_at, tradie_id, problem_id, suburb, name, phone, email, timing, note, had_photo, is_test, reply_kind, reply_at, visit_slot, visit_fee, visit_note, booked_at, tradie_viewed_at, cust_token, reply_token";

  // tradie opens the one-tap reply page
  if (b.action === "reply_info" || b.action === "reply") {
    const t0 = tok(b.token);
    const { data: q } = t0 ? await sb.from("quote_requests").select(QCOLS).eq("reply_token", t0).single() : { data: null };
    if (!q) return json({ error: "That link has expired." }, 404);
    const { data: t } = await sb.from("tradies").select("business_name, phone").eq("id", q.tradie_id).single();
    const { job, price } = await jobOf(q.problem_id);
    const first = String(q.name).split(" ")[0];
    if (b.action === "reply_info") {
      if (!q.tradie_viewed_at) await sb.from("quote_requests").update({ tradie_viewed_at: new Date().toISOString() }).eq("id", q.id);
      return json({ first, job, suburb: q.suburb, when: TIMING[q.timing] ?? "", note: q.note, price, had_photo: q.had_photo, posted: q.created_at,
        business: t?.business_name ?? "", reply: q.reply_kind, slot: q.visit_slot, fee: q.visit_fee, booked: !!q.booked_at, phone: q.phone });
    }
    const kind = ["call", "visit", "decline"].includes(b.kind) ? b.kind : "";
    if (!kind) return json({ error: "Pick an answer." }, 400);
    if (q.booked_at) return json({ error: `${first} has already booked your visit. Call them if you need to change it.` }, 409);
    const slot = kind === "visit" ? String(b.slot ?? "").trim().slice(0, 60) : null;
    const fee = kind === "visit" ? String(b.fee ?? "").trim().slice(0, 30) : null;
    const vnote = String(b.note ?? "").trim().slice(0, 300) || null;
    if (kind === "visit" && !slot) return json({ error: "Pick a time." }, 400);
    await sb.from("quote_requests").update({ reply_kind: kind, reply_at: new Date().toISOString(), visit_slot: slot, visit_fee: fee, visit_note: vnote, tradie_viewed_at: q.tradie_viewed_at ?? new Date().toISOString() }).eq("id", q.id);
    const biz = esc(t?.business_name ?? "The tradie");
    const tel = t?.phone ? `<a href="tel:${esc(String(t.phone).replace(/\s/g, ""))}" style="color:#1F2FC9;font-weight:900">${esc(t.phone)}</a>` : "";
    let subject = "", body = "";
    if (kind === "call") {
      subject = `${t?.business_name} will call you about your ${job || "job"}`;
      body = `<p style="font-size:22px;font-weight:900;margin:0 0 6px">${biz} will call you</p><p style="margin:0 0 12px">Hi ${esc(first)}, ${biz} has seen your ${esc(job || "request")} and will give you a call shortly.</p>${vnote ? `<p style="margin:0 0 12px;background:#EEF0FD;border-radius:12px;padding:12px">“${esc(vnote)}”</p>` : ""}${tel ? `<p style="margin:0">Missed it? Call them back on ${tel}.</p>` : ""}`;
    } else if (kind === "visit") {
      const yes = `https://getfixed.com.au/r/?c=${q.cust_token}`;
      subject = `${t?.business_name} can come ${slot} to take a look`;
      body = `<p style="font-size:22px;font-weight:900;margin:0 0 6px">${biz} can come and take a look</p><p style="margin:0 0 14px">Hi ${esc(first)}, they'd like to see your ${esc(job || "job")} before giving you a proper quote.</p>
<table style="border-collapse:collapse;font-size:16px">${row("When", esc(slot))}${row("Call-out fee", esc(fee || "Free"))}${price ? row("Fair price", price) : ""}</table>${vnote ? `<p style="margin:12px 0 0;background:#EEF0FD;border-radius:12px;padding:12px">“${esc(vnote)}”</p>` : ""}
<p style="margin:18px 0"><a href="${yes}" style="display:inline-block;background:#FFD23F;color:#0E1660;font-weight:900;font-size:18px;text-decoration:none;padding:14px 26px;border-radius:12px">Yes, book it</a></p>
${tel ? `<p style="margin:0;font-size:14px">That time doesn't suit? Call them on ${tel}.</p>` : ""}`;
    } else {
      subject = `${t?.business_name} can't take this one`;
      body = `<p style="font-size:22px;font-weight:900;margin:0 0 6px">${biz} can't take this one</p><p style="margin:0 0 14px">Hi ${esc(first)}, sorry, they're not able to help with this job right now. Your other top picks are still waiting.</p><p style="margin:0"><a href="https://getfixed.com.au/" style="display:inline-block;background:#FFD23F;color:#0E1660;font-weight:900;text-decoration:none;padding:12px 22px;border-radius:12px">See my other options</a></p>`;
    }
    const e = await mail([q.email], subject, shell(body));
    return json({ ok: !e, first, error: e ? "Saved, but we couldn't email them. Give them a call." : undefined });
  }

  // after the job: the tradie tells us what it actually was (teaches the diagnosis)
  if (b.action === "verdict_info" || b.action === "verdict") {
    const t0 = tok(b.token);
    const { data: q } = t0 ? await sb.from("quote_requests").select("id, problem_id, verdict_at").eq("reply_token", t0).single() : { data: null };
    if (!q) return json({ error: "That link has expired." }, 404);
    const { data: all } = await sb.from("problems").select("id, problem, trade_ids");
    const me = (all ?? []).find((p) => p.id === q.problem_id);
    if (b.action === "verdict_info") {
      const mine = new Set(me?.trade_ids ?? []);
      const near = (all ?? []).filter((p) => p.id !== q.problem_id && p.id !== "not-sure" && (p.trade_ids ?? []).some((t: string) => mine.has(t))).slice(0, 8).map((p) => ({ id: p.id, problem: p.problem }));
      return json({ problem: me?.problem ?? "", done: !!q.verdict_at, near });
    }
    const same = b.same === true;
    const actual = same ? q.problem_id : ((all ?? []).some((p) => p.id === b.actual_id) ? b.actual_id : null);
    const note = String(b.note ?? "").trim().slice(0, 300) || null;
    if (!same && !actual && !note) return json({ error: "Tap what it was, or type it." }, 400);
    await sb.from("quote_requests").update({ verdict_same: same, actual_problem_id: actual, actual_note: note, verdict_at: new Date().toISOString() }).eq("id", q.id);
    return json({ ok: true });
  }

  // homeowner taps "Yes, book it"
  if (b.action === "confirm_info" || b.action === "confirm") {
    const c0 = tok(b.token);
    const { data: q } = c0 ? await sb.from("quote_requests").select(QCOLS).eq("cust_token", c0).single() : { data: null };
    if (!q || q.reply_kind !== "visit") return json({ error: "That link has expired." }, 404);
    const { data: t } = await sb.from("tradies").select("business_name, phone, email").eq("id", q.tradie_id).single();
    const { job } = await jobOf(q.problem_id);
    const out = { business: t?.business_name ?? "", phone: t?.phone ?? null, job, slot: q.visit_slot, fee: q.visit_fee || "Free", booked: !!q.booked_at };
    if (b.action === "confirm_info" || q.booked_at) return json(out);
    await sb.from("quote_requests").update({ booked_at: new Date().toISOString() }).eq("id", q.id);
    const first = String(q.name).split(" ")[0];
    const { data: cfg } = await sb.from("server_config").select("key, value").eq("key", "lead_notify_email");
    const to = q.is_test ? [cfg?.[0]?.value || "hello@getfixed.com.au"] : [t?.email].filter(Boolean) as string[];
    if (to.length) await mail(to, `${q.is_test ? "[TEST] " : ""}Booked: ${first}, ${q.visit_slot}`, shell(`<p style="font-size:22px;font-weight:900;margin:0 0 6px">${esc(first)} said yes</p>
<table style="border-collapse:collapse;font-size:16px">${row("Job", esc(job || "Their request"))}${row("When", esc(q.visit_slot))}${row("Call-out fee", esc(q.visit_fee || "Free"))}${q.suburb ? row("Suburb", esc(q.suburb)) : ""}</table>
<p style="margin:16px 0 0">Call ${esc(first)} on <a href="tel:${q.phone}" style="color:#1F2FC9;font-weight:900">${prettyPhone(q.phone)}</a> for the address.</p>
<p style="margin:16px 0 0;font-size:14px;color:#4A5190">After you've seen it: <a href="https://getfixed.com.au/r/?t=${q.reply_token}&a=verdict" style="color:#1F2FC9;font-weight:700">was it ${esc((job || "what we said").toLowerCase())}?</a> One tap helps us send you the right jobs.</p>`), { reply_to: q.email });
    return json({ ...out, booked: true });
  }

  if (b.action !== "send") return json({ error: "Unknown action" }, 400);

  const name = String(b.name ?? "").trim().replace(/\s+/g, " ").slice(0, 60);
  const phone = normPhone(String(b.phone ?? ""));
  const email = String(b.email ?? "").trim().toLowerCase();
  const timing = TIMING[b.timing] ? b.timing : "asap";
  const note = String(b.note ?? "").trim().slice(0, 600);
  const suburb = String(b.suburb ?? "").trim().slice(0, 60);
  if (name.length < 2) return json({ error: "Add your name." }, 400);
  if (!phone) return json({ error: "Check your phone number. It should look like 0412 345 678." }, 400);
  if (!okMail(email)) return json({ error: "Check your email address." }, 400);
  if (b.consent !== true) return json({ error: "Tick the box so we can pass your details on." }, 400);
  if (!/^[0-9a-f-]{36}$/.test(String(b.tradie_id ?? ""))) return json({ error: "Pick a tradie first." }, 400);

  // test sends (from us) go to our own inbox instead of the tradie
  const { data: cfg } = await sb.from("server_config").select("key, value").in("key", ["loader_token", "lead_notify_email"]);
  const conf = Object.fromEntries((cfg ?? []).map((c) => [c.key, c.value]));
  const isTest = !!b.test && req.headers.get("x-loader-token") === conf.loader_token;

  // limits: one request per tradie per day from the same person, 4 a day in total
  const since = new Date(Date.now() - 864e5).toISOString();
  const { data: recent } = await sb.from("quote_requests").select("tradie_id").or(`phone.eq.${phone},email.eq."${email.replace(/["\\,()]/g, "")}"`).gte("created_at", since);
  if (!isTest && (recent ?? []).some((r) => r.tradie_id === b.tradie_id)) return json({ error: "You've already sent this tradie a request today. Give them a call if you haven't heard back." }, 429);
  if (!isTest && (recent ?? []).length >= 4) return json({ error: "That's a lot of requests for one day. Try calling them instead." }, 429);

  const { data: t } = await sb.from("tradies").select("id, business_name, email, phone, leads_opt_out, status").eq("id", b.tradie_id).single();
  if (!t || t.status !== "active") return json({ error: "We couldn't find that tradie." }, 404);
  if (!t.email || !okMail(t.email) || t.leads_opt_out) return json({ error: `${t.business_name} doesn't take requests online. Give them a call instead.`, call: t.phone ?? null }, 409);

  let job = "", price = "";
  if (b.problem_id) {
    const { data: p } = await sb.from("problems").select("problem").eq("id", b.problem_id).single();
    job = p?.problem ?? "";
    const { data: pr } = await sb.from("price_ranges").select("price_low, price_high, area_id").eq("problem_id", b.problem_id).limit(5);
    const r = (pr ?? []).find((x) => x.area_id === "eastern-suburbs") ?? (pr ?? [])[0];
    if (r) price = `${money(r.price_low)}–${money(r.price_high)}`;
  }

  const { data: q, error } = await sb.from("quote_requests").insert({
    tradie_id: t.id, problem_id: b.problem_id || null, suburb, name, phone, email, timing, note,
    had_photo: !!b.photo, consent: true, sid: String(b.sid ?? "").slice(0, 60), rank: Number.isInteger(b.rank) ? b.rank : null,
    is_test: isTest, checkin_due: new Date(Date.now() + 3 * 864e5).toISOString(),
  }).select("id, reply_token").single();
  if (error || !q) return json({ error: "Couldn't send that. Please try again." }, 500);

  // photo goes in the email only; we don't keep it
  const att: Record<string, unknown>[] = [];
  const m = String(b.photo ?? "").match(/^data:image\/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)$/);
  if (m && m[2].length < 4_000_000) att.push({ filename: `job-photo.${m[1] === "jpeg" ? "jpg" : m[1]}`, content: m[2] });

  const first = name.split(" ")[0];
  const tradieHtml = shell(`<p style="font-size:22px;font-weight:900;margin:0 0 6px">New job request${suburb ? ` in ${esc(suburb)}` : ""}</p>
<p style="margin:0 0 16px">${esc(first)} found you on Get Fixed, where you're ranked in the top 3 for this job, and wants a quote.</p>
<table style="border-collapse:collapse;font-size:15px">${row("Job", esc(job || "See their note"))}${suburb ? row("Suburb", esc(suburb)) : ""}${row("When", esc(TIMING[timing]))}${price ? row("Fair price", `${price} <span style="font-weight:400;color:#4A5190">(what we show them)</span>`) : ""}${note ? row("Their note", esc(note)) : ""}${att.length ? row("Photo", "Attached") : ""}</table>
<div style="background:#FFD23F;border-radius:14px;padding:16px;margin:18px 0">
<p style="margin:0 0 4px;font-size:13px;font-weight:700">CONTACT ${esc(first.toUpperCase())}</p>
<p style="margin:0;font-size:20px;font-weight:900">${esc(name)}</p>
<p style="margin:6px 0 0"><a href="tel:${phone}" style="color:#0E1660;font-weight:900;font-size:20px">${prettyPhone(phone)}</a></p>
<p style="margin:4px 0 0"><a href="mailto:${esc(email)}" style="color:#0E1660">${esc(email)}</a></p></div>
<p style="margin:0 0 8px;font-weight:900">Reply in one tap:</p>
<table style="border-collapse:collapse;width:100%;margin:0 0 16px"><tr><td style="padding:0 0 8px"><a href="https://getfixed.com.au/r/?t=${q.reply_token}&a=call" style="display:block;background:#2F6B3A;color:#fff;font-weight:900;font-size:17px;text-align:center;text-decoration:none;padding:14px;border-radius:12px">I'll call them</a></td></tr>
<tr><td style="padding:0 0 8px"><a href="https://getfixed.com.au/r/?t=${q.reply_token}&a=visit" style="display:block;background:#FFD23F;color:#0E1660;font-weight:900;font-size:17px;text-align:center;text-decoration:none;padding:14px;border-radius:12px">Book a time to see it</a></td></tr>
<tr><td><a href="https://getfixed.com.au/r/?t=${q.reply_token}&a=decline" style="display:block;border:2px solid #C9C4B8;color:#4A5190;font-weight:800;font-size:16px;text-align:center;text-decoration:none;padding:12px;border-radius:12px">Can't take it</a></td></tr></table>
<p style="margin:0 0 8px"><b>Quick replies rank higher.</b> We check in with ${esc(first)} in a few days to ask how it went.</p>
<p style="margin:0;font-size:13px;color:#4A5190">They gave us permission to pass on their details for this job only. Free, no lead fees. <a href="https://getfixed.com.au/r/?t=${q.reply_token}&a=verdict" style="color:#1F2FC9">After the job, tell us what it was</a> · <a href="https://getfixed.com.au/for-tradies/" style="color:#1F2FC9">See your Get Fixed score</a> · <a href="${FN}?stop=${q.id}" style="color:#4A5190">Stop getting requests</a></p>`);

  const notify = conf.lead_notify_email || "hello@getfixed.com.au";
  const toTradie = isTest ? [notify] : [t.email];
  const err1 = await mail(toTradie, `${isTest ? "[TEST] " : ""}New job request: ${job || "quote request"}${suburb ? `, ${suburb}` : ""}`, tradieHtml,
    { reply_to: email, attachments: att.length ? att : undefined, bcc: isTest ? undefined : [notify] });

  const custHtml = shell(`<p style="font-size:22px;font-weight:900;margin:0 0 6px">Sent to ${esc(t.business_name)}</p>
<p style="margin:0 0 16px">Hi ${esc(first)}, we've passed your request to ${esc(t.business_name)}. They'll call or email you to talk through the job and give you a quote.</p>
<table style="border-collapse:collapse;font-size:15px">${row("Job", esc(job || "Your request"))}${suburb ? row("Suburb", esc(suburb)) : ""}${row("When", esc(TIMING[timing]))}${price ? row("Fair price", price) : ""}</table>
${t.phone ? `<p style="margin:18px 0 0">Haven't heard back by tomorrow? Call them on <a href="tel:${esc(String(t.phone).replace(/\s/g, ""))}" style="color:#1F2FC9;font-weight:900">${esc(t.phone)}</a>.</p>` : ""}
<p style="margin:12px 0 0">We'll check in once in a few days to ask how it went. That helps us rank tradies fairly.</p>
<p style="margin:16px 0 0;font-size:13px;color:#4A5190">We only gave your details to ${esc(t.business_name)}. Nobody pays to be recommended on Get Fixed.</p>`);
  const err2 = await mail([email], `Your request is with ${t.business_name}`, custHtml);

  await sb.from("quote_requests").update({ status: err1 ? "error" : "sent", sent_at: err1 ? null : new Date().toISOString(), send_error: [err1, err2].filter(Boolean).join(" | ") || null }).eq("id", q.id);
  if (err1) return json({ error: "Couldn't reach them just now. Please call instead.", call: t.phone ?? null }, 502);
  return json({ ok: true, tradie: t.business_name, phone: t.phone ?? null, test: isTest });
});


