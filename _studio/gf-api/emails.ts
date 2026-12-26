// Email designs for the Get Fixed API.
export const esc = (t: unknown) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
export const money = (n: number) => "$" + Math.round(n).toLocaleString("en-AU");
// emails in the website's look: blue header, yellow accents, numbered cards, green Call buttons, navy footer
export const F = "font-family:Archivo,'Arial Black',Arial,Helvetica,sans-serif";
export const BLUE = "#1F2FC9", NAVY = "#0E1660", YEL = "#FFD23F", MUTED = "#4A5190";
export const PLACES = ["1ST CHOICE", "2ND CHOICE", "3RD CHOICE"];
export function shell(title: string, sub: string, body: string, footNote: string, unsubUrl: string) {
  return `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;700;800;900&display=swap" rel="stylesheet"></head>
<body style="margin:0;background:#F3F1EA"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3F1EA"><tr><td align="center" style="padding:0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px">
<tr><td style="background:${BLUE};padding:26px 22px 28px">
  <img src="https://getfixed.com.au/img/logo-email.png" width="194" height="38" alt="GET FIXED" style="display:block;border:0;color:#fff;font-weight:900;font-size:22px">
  <div style="${F};font-weight:900;font-size:30px;line-height:1.05;text-transform:uppercase;color:#fff;margin-top:22px">${title}</div>
  <div style="${F};font-size:17px;color:#DDE1FF;margin-top:8px">${sub}</div>
</td></tr>
${body}
<tr><td style="padding:6px 22px 22px;${F};font-size:13px;line-height:1.5;color:${MUTED}">${footNote}</td></tr>
<tr><td style="background:${NAVY};padding:20px 22px;${F};font-size:13px;line-height:1.6;color:#C5CAF5">
  <b style="color:#fff">GET FIXED</b> · See it. Snap it. Get fixed.<br>Nobody can pay to get into the top 3.<br>
  <a href="https://getfixed.com.au" style="color:#C5CAF5">getfixed.com.au</a> · <a href="https://getfixed.com.au/#privacy" style="color:#C5CAF5">Privacy</a> · <a href="${unsubUrl}" style="color:#C5CAF5">Unsubscribe</a>
</td></tr></table></td></tr></table></body></html>`;
}
export function pickCard(t: any, i: number) {
  return `<tr><td style="padding:0 16px 14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:18px;${i === 0 ? `border:3px solid ${BLUE};` : ""}overflow:hidden">
  <tr><td style="background:${BLUE};padding:12px 16px">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
      <td style="${F};font-weight:900;font-size:15px;letter-spacing:.08em;color:#fff">${PLACES[i] ?? ""}</td>
      <td align="right"><span style="display:inline-block;width:34px;height:34px;line-height:34px;border-radius:50%;background:${YEL};color:${NAVY};text-align:center;${F};font-weight:900;font-size:18px">${i + 1}</span></td>
    </tr></table></td></tr>
  <tr><td style="padding:16px 16px 4px">
    ${i === 0 ? `<span style="display:inline-block;background:${YEL};color:${NAVY};${F};font-weight:900;font-size:11px;letter-spacing:.06em;padding:4px 8px;border-radius:6px">MY PICK · BEST VALUE</span>` : ""}
    <div style="${F};font-weight:900;font-size:22px;line-height:1.15;color:${NAVY};margin-top:${i === 0 ? 8 : 0}px">${esc(t.name)}</div>
    <div style="${F};font-size:15px;color:${MUTED};margin-top:4px">${[t.suburb, t.rating ? `${Number(t.rating).toFixed(1)} ★ (${t.reviews} Google reviews)` : ""].filter(Boolean).map(esc).join(" · ")}</div>
  </td></tr>
  ${t.phone ? `<tr><td style="padding:12px 16px 16px"><a href="tel:${esc(String(t.phone).replace(/\s/g, ""))}" style="display:block;background:#1C6B33;color:#fff;text-align:center;${F};font-weight:900;font-size:17px;text-decoration:none;padding:14px;border-radius:14px">Call ${esc(t.phone)}</a></td></tr>` : ""}
  </table></td></tr>`;
}
// the email someone asked for: their top 3 with numbers to call, and a one-click unsubscribe
export function resultsEmail(problem: string, suburb: string, price: any, picks: any[], unsubUrl: string) {
  const strip = price ? `<tr><td style="background:${YEL};padding:14px 22px;${F};font-size:16px;color:${NAVY}">Fair price <b style="font-weight:900">${money(price.price_low)}–${money(price.price_high)}</b> · most pay about <b style="font-weight:900">${money(price.price_typical)}</b></td></tr>` : "";
  return shell("Your top 3", `${esc(problem)} · ${esc(suburb)}`, `${strip}<tr><td style="height:18px"></td></tr>${picks.map(pickCard).join("")}`,
    "Every pick passed our checks. We'll check in once after the job to ask how it went. You're getting this because you asked Get Fixed to email you your results.", unsubUrl);
}
// a week later: who did you use, and how did they go? One tap per tradie, then a quick rating on the site
export function checkinEmail(problem: string, picks: any[], token: string, unsubUrl: string) {
  const base = `https://getfixed.com.au/#rate/${token}`;
  const btn = (href: string, label: string, main: boolean) => `<tr><td style="padding:0 0 10px"><a href="${href}" style="display:block;text-align:center;${F};font-weight:900;font-size:17px;text-decoration:none;padding:15px;border-radius:14px;${main ? `background:${BLUE};color:#fff` : `background:#fff;color:${NAVY};border:2px solid ${NAVY}`}">${label}</a></td></tr>`;
  const body = `<tr><td style="padding:22px 16px 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:18px"><tr><td style="padding:20px 16px 10px">
    <div style="${F};font-weight:900;font-size:20px;color:${NAVY}">Who did you end up using?</div>
    <div style="${F};font-size:15px;color:${MUTED};margin:4px 0 14px">One tap. Your rating helps the next person pick well.</div>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0">${picks.map((t) => btn(`${base}/${t.id}`, esc(t.name), true)).join("")}${btn(`${base}/someone_else`, "Someone else", false)}${btn(`${base}/not_yet`, "Not fixed yet", false)}</table>
  </td></tr></table></td></tr>`;
  return shell("How did it go?", esc(problem), body, "This is the one check-in we said we'd send.", unsubUrl);
}
// after a quote request: one email, five tappable stars; the star is saved the moment they tap it
export function quoteCheckinEmail(problem: string, tradie: string, token: string, unsubUrl: string) {
  const base = `https://getfixed.com.au/#rq/${token}`;
  const star = (n: number) => `<td align="center" style="padding:0 3px"><a href="${base}/${n}" style="display:block;text-decoration:none;font-size:40px;line-height:52px;width:52px;height:52px;border-radius:12px;background:#FFF6D6;color:#F5B400" aria-label="${n} star${n > 1 ? "s" : ""}">&#9733;</a></td>`;
  const body = `<tr><td style="padding:22px 16px 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:18px"><tr><td style="padding:24px 16px 20px" align="center">
    <div style="${F};font-weight:900;font-size:21px;line-height:1.2;color:${NAVY}">How did ${esc(tradie)} go?</div>
    <div style="${F};font-size:15px;color:${MUTED};margin:6px 0 18px">Tap a star. Takes 10 seconds.</div>
    <table role="presentation" cellpadding="0" cellspacing="0"><tr>${[1, 2, 3, 4, 5].map(star).join("")}</tr></table>
    <table role="presentation" width="290" cellpadding="0" cellspacing="0" style="margin-top:6px"><tr><td style="${F};font-size:12px;color:${MUTED}">Poor</td><td align="right" style="${F};font-size:12px;color:${MUTED}">Great</td></tr></table>
    <div style="${F};font-size:14px;margin-top:20px"><a href="${base}/0" style="color:${BLUE}">Didn't end up using them?</a></div>
  </td></tr></table></td></tr>`;
  return shell("How did it go?", esc(problem), body, "You asked for a quote through Get Fixed, and we said we'd check in once. Your answer helps the next person pick a good tradie.", unsubUrl);
}
