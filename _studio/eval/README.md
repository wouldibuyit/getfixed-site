# Diagnosis accuracy tests

cases.json: homeowner-style descriptions with the job ids that count as right (`ok`).
Run: insert into public.eval_runs via net.http_post to gf-api `diagnose` with the x-loader-token header
(skips the per-person limit, not the daily spend cap), then score top-1 / top-3 from net._http_response.

## Results
- r1 (30 Dec 2026, text only, 100 cases): top-1 100/100, top-3 100/100. 27 answered "not sure"; 26 of those came with a one-tap follow-up question.
  Text this clear is easy. The hard part is photos and vague wording: next set adds real photos.
