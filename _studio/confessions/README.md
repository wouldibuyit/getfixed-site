# The Eastern Suburbs Share House: series bible

(Formerly "House Confessions". Ep 1, the Shower Grout, was the one-off pilot in the old talking-head format.)

A weekly animated comedy series. The things that go wrong in an old Bondi share house are the housemates:
cute, funny, a bit unhinged, and they all have opinions about each other. Think reality-TV share-house drama
(scenes plus confession-booth cutaways) with ongoing storylines, so people want the next episode.
Changed 16 Dec 2026 on Jayden's direction: the talking-head-only format was "not exciting, no story".

Entertainment first. The video is a story, not an ad. Get Fixed only appears on the end card:
"Need it fixed? GET FIXED getfixed.com.au". Once the audience is hooked (Jayden's call, based on the numbers),
we can lean into selling a little more, e.g. a housemate getting "evicted" by a tradie found on Get Fixed.

## The hook rule (most important)

If we don't grab them in the first 1 to 2 seconds, we lose them. Every episode OPENS on a wow or shock moment,
mid-action, with no set-up: a blackout with sparks, water bursting through the ceiling, a housemate screaming,
something crashing. The first line is shouted or gasped and is quotable. No slow intros, no establishing shots.
Something new happens on screen every 1 to 2 seconds.

## Format (35 to 40 seconds)

1. **Cold open, clip A (about 8 s):** a scene in the house, the chaos already happening, the shock-hook line in
   the first second. Name strip for 3 s: "EASTERN SUBURBS SHARE HOUSE" + "<THE CHARACTER>, <age>".
2. **Confession, clip B (about 8 to 9 s):** the episode's star in the confession booth, telling their side and
   throwing shade at a housemate (this is what links the episodes).
3. **Housemate cameo, clip C (about 9 to 10 s):** another housemate in their own booth reacts. This is where the
   real fact usually lands, said as a burn. Use a returning character (their saved conf_frame) whenever possible.
4. **Climax, clip D (about 9 to 10 s):** back to the scene, it escalates, then a cliffhanger (a knock at the door,
   a van's headlights, a new housemate arriving, a whisper from inside the walls).
5. **End card (3.5 s):** "Need it fixed? GET FIXED getfixed.com.au" + "NEXT WEEK IN THE SHARE HOUSE / <next> / has something to say…".
6. Captions burned in, timed from each clip's transcript.

## Season 1 storyline (Summer in Bondi)

Running mystery: something is living in the walls. Every few episodes ends with a creepy whisper or a crack in
the plaster, and no one believes it. Season finale reveal: **The Termites** (a whispering gang). Keep it building.

| Ep | Star | Story | Status |
| --- | --- | --- | --- |
| 1 (pilot) | The Shower Grout | Talking-head pilot | Draft for Sun 20 Dec |
| 2 | The Switchboard | 40-degree night, everyone runs everything, Grout mocks him, a sparky knocks | Draft for Sun 27 Dec |
| 3 | The Pool | New housemate arrives for summer: green, proud, a party animal. Kicks off a rivalry with Grout ("which of us is greener"). | Next |
| 4 | The Dripping Tap (Terry) | Guilt-ridden, can't stop. Hears a whisper in the walls; nobody believes him. | Planned |
| 5 | The Gutter | Laid-back surfer, hasn't been cleaned since 2019; a storm hits and the ceiling starts dripping. | Planned |
| 6 | The Smoke Alarm | Paranoid, chirping at 3am, convinced something is in the walls. | Planned |
| 7 | The Termites (finale) | The reveal. | Planned |

Viewer comment requests beat this list; fit them into the storyline. Bench for later: the Hot Water System
(dramatic, about to quit), the Rising Damp (creeping, poetic), the Hedge (ego the size of a house),
the Aircon (unserviced, coughing).

## Rules

- Funny and cute first. Each housemate has a clear personality and a catchphrase-able way of talking.
- Every fact must be true. Check anything you're not sure of against an official Australian source
  (state Fair Trading, Sydney Water, SafeWork, health departments) before writing the line.
- Never mock a real business, person or brand. No brand names in prompts or lines.
- No unsafe DIY: anything electrical, gas or structural ends with the housemate fearing "a licensed sparky",
  "a licensed plumber", etc.
- Each character gets its own look (character sheet image first) and voice, written into the cast table once made.
  Reuse saved sheets and conf_frames to keep characters consistent and save money.
- Transcripts sometimes come back with whole-second timestamps or misheard names ("Grant" for Grout). Time captions
  against the clip's audio level and fix the text in `clip_X_words.json` before assembling.
- Caption: "Eastern Suburbs Share House, ep N: <The Character>" + one line of story + the fact in one plain sentence
  + a question for comments + 5 or 6 hashtags incl. #housedrama #sharehouse. Mark as AI-generated.

## Cast

| Character | Look | Voice | Saved assets | Episodes (views IG / TikTok) |
| --- | --- | --- | --- | --- |
| The Shower Grout, 34 | Smug fuzzy dark-green mould blob, heavy-lidded eyes, lounges in a white-tiled shower corner | Smug, drawling Australian ("Babe…") | `out/confessions-01-grout/grout_sheet.png`, `conf_frame.png` | 1 (not posted yet), cameo in 2 |
| The Switchboard, 58 | Cream-painted 1970s metal switchboard; hinged door is his face (bulging anxious eyes, bushy brows, sweat drops), white ceramic fuses under his chin, tangled-wire hair that sparks and smokes, stubby arms and legs; dark timber hallway | Frazzled, fast, breathless Australian male | `out/confessions-02-switchboard/switchboard_sheet.png`, `conf_frame.png`; hallway scene `out/confessions-02-switchboard-v2/scene_frame.png` | 2 (not posted yet) |
| The Pool | (to design) green and proud of it | (to decide) | | 3 |

## How to make one (all automatic)

1. Write `_studio/veo/requests/share-house-NN-<slug>.json` like `confessions-02-switchboard-v2.json`: image jobs
   for anything new (`<slug>_sheet`, `conf_frame` refs the sheet, `scene_frame` refs the sheet), then `clip_a`..`clip_d`
   (video, model `gemini-omni-1.2-flash`, image = the scene or confession frame, the character SPEAKS the lines
   lip-synced, in the prompt; clips can use frames from earlier episodes' out folders), then `clip_X_words`
   (type `transcribe`, media = the clip).
2. Commit and push: the "Veo video and images (Gemini)" workflow makes everything into `_studio/veo/out/<request name>/`.
   Images run first, so a clip can use a frame made in the same run.
3. `python3 _studio/confessions/assemble.py <request name> "THE <CHARACTER>, <AGE>" "<Next character>" out.mp4 clip_a=7.8 clip_b=8.9 "clip_c=10.0@THE SHOWER GROUT, 34" clip_d=9.6`
   (cut about 0.6 s after the last spoken word; `@LABEL` adds a name strip when another housemate appears).
4. Watch frames and check the captions match. Buffer's direct file upload is blocked from the cloud sandbox, so
   commit the finished mp4 to `_studio/confessions/episodes/` and give Buffer `upload_asset` the
   raw.githubusercontent URL at that commit (the repo is public). Then make Buffer drafts for Instagram
   (reel, isAiGenerated true) and TikTok (isAiGenerated true). Drafts only: Jayden approves.

Cost: about US$3 an episode with 4 lip-synced clips (about US$0.75 each; images and transcripts cost cents).
