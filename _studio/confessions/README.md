# House Confessions: series guide

A reality-TV parody. Each episode, a different thing in an Australian home sits down for a talking-head
confession. Entertainment first: no prices, no sales talk, no "download" in the video. Get Fixed appears
only as a small sign-off on the end card. The useful fact goes in naturally, because the character IS the problem.

## Format (20 to 25 seconds)

1. Name label for the first 3 seconds: "HOUSE CONFESSIONS" + "<THE CHARACTER>, <age>" (age = a funny number).
2. Clip A (about 8 s): the hook confession. The first line must land in the first second and be quotable.
3. Clip B (about 9 to 10 s): the twist, then the character admits what actually beats them (the real fix).
4. End card (2.8 s): "NEXT WEEK / <next character> / has something to say…" + GET FIXED + "Follow for more house drama".
5. Captions burned in, timed from a transcript of the clip.

## Rules

- Every fact must be true. Check anything you're not sure of against an official Australian source
  (state Fair Trading, Sydney Water, health departments) before writing the line.
- Never mock a real business, person or brand. No brand names in prompts or lines.
- No unsafe DIY: anything electrical, gas or structural ends with the character fearing "a licensed sparky",
  "a licensed plumber", etc.
- One character per episode. Each character gets its own look (character sheet image first) and its own
  voice, both written into this file once made, so it can come back in later episodes.
- Transcripts sometimes come back with whole-second timestamps. If the captions look off, time them against the
  clip's audio level (quiet gaps between phrases) and correct `clip_X_words.json` before assembling.
- Caption: episode title, the real tip in one or two plain sentences, a question for comments
  ("Whose house should confess next?"), 5 or 6 hashtags incl. #housedrama. Mark as AI-generated.

## Cast so far

| Ep | Character | Look | Voice | Status | Views (IG / TikTok) |
| --- | --- | --- | --- | --- | --- |
| 1 | The Shower Grout, 34 | Smug fuzzy dark-green mould blob, heavy-lidded eyes, lounges in a shower corner | Smug, drawling Australian | Made, draft for Sun 20 Dec | not posted yet |
| 2 | The Switchboard, 58 | Cream-painted 1970s metal switchboard; hinged door is his face (bulging anxious eyes, bushy brows, sweat drops), row of white ceramic fuses under his chin, tangled-wire hair that sparks and smokes, stubby arms; on a dark timber hallway wall (`out/confessions-02-switchboard/switchboard_sheet.png`) | Frazzled, fast, breathless Australian male | Made, draft for Sun 27 Dec | not posted yet |
| 3 | The Pool | (to design) green and proud of it | (to decide) | Next (teased on ep 2's end card) | |

## Ideas for later episodes

The Gutter (laid-back surfer, "haven't been cleaned since 2019"), The Termites (a gang, whispering),
The Dripping Tap (Terry, guilt-ridden), The Hot Water System (dramatic, about to quit),
The Smoke Alarm (paranoid, beeping at 3am), The Rising Damp (creeping, poetic),
The Hedge (ego the size of a house), The Aircon (hasn't been serviced, coughing).

## How to make one (all automatic)

1. Write `_studio/veo/requests/confessions-NN-<slug>.json` with jobs, exactly like `confessions-01-grout.json`:
   `<slug>_sheet` (image), `conf_frame` (image, refs the sheet), `clip_a` and `clip_b`
   (video, model `gemini-omni-1.2-flash`, image = conf_frame, the character SPEAKS the lines, lip-synced,
   in the prompt), then `clip_a_words` and `clip_b_words` (type `transcribe`, media = the clip).
2. Commit and push: the "Veo video and images (Gemini)" workflow makes everything into `_studio/veo/out/confessions-NN-<slug>/`.
   Images run first, so if a clip needs conf_frame, it is made in the same run.
3. `python3 _studio/confessions/assemble.py confessions-NN-<slug> "THE <CHARACTER>, <AGE>" "<Next character>" out.mp4 clip_a=8.0 clip_b=9.6`
   (set each cut about 0.6 s after the last spoken word in that clip's transcript).
4. Watch frames, check the captions match. Buffer's direct file upload is blocked from the cloud sandbox, so commit
   the finished mp4 to `_studio/confessions/episodes/` and give Buffer `upload_asset` the raw.githubusercontent URL
   at that commit (the repo is public). Then make Buffer drafts for Instagram (reel, isAiGenerated true)
   and TikTok (isAiGenerated true). Drafts only: Jayden approves.

Cost: about US$1.50 an episode.
