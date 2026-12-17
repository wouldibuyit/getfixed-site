# Get Fixed reel studio (not served on the website)

Setup in a fresh session:
    pip install cairocffi numpy pillow --break-system-packages
    mkdir -p ~/.fonts && cp _studio/fonts/*.ttf ~/.fonts && fc-cache -f
ffmpeg must be on PATH.

- engine.py: brand colours, Archivo text, pop-in headlines, cards, ticks/crosses, end card, sound, render().
- example_week1.py: five finished reels showing every pattern. Copy it to make a new week.
- `python3 weekN.py stills` draws key frames to check; `python3 weekN.py ABCDE` renders.

Rules: 1080x1920, 30 fps, 15-20 s, no 1/2/3 number circles, keep text between y=250 and y=1500
(Instagram covers the bottom), headlines auto-shrink to fit. Use only facts that have been checked.
Series: Fix it in 30 seconds, Don't DIY this, What is it?, Fair Price Friday, Sydney homes. Promo at most 1 in 5.

## Voiceovers (ElevenLabs)
1. Write one short line per scene (about 2.5 words a second) and save it as `_studio/voice/requests/wN-X.json`:
   {"voice":"IKne3meq5aSn9XLyUdCD","lines":{"X1":"...","X2":"..."}}  (voice = Charlie, Australian)
2. Commit and push. The GitHub workflow `voice.yml` makes `_studio/voice/out/wN-X/X1.mp3` etc. and pushes them back (about a minute). `git pull` to get them.
3. Render with `render(fit(scenes, durations), out, voice={scene_index: mp3_path})` (see example_voiced.py): scenes stretch to fit each line and the music ducks under the voice.

## Drip, the Get Fixed mascot (house style from 15 Dec 2026)
`drip.py` draws Drip, an original cartoon water drop who hosts the reels: moods talk/happy/angry/shock, waving arm,
blinking, squash and stretch, and a mouth that lip-syncs to the voiceover (ENV from the voice clips; set OFF per scene).
Scenes should be illustrated and moving (sinks, quotes, flying cash, price tags, confetti, phones), not text on flat colour.
Use expressive voice settings (stability 0.3, style 0.7). Improve Drip and the scenes a little every week.


## Brand (17 Dec 2026)

The official Get Fixed logo is `_studio/brand/getfixed-logo.png` (transparent PNG: stacked italic GET in white, FIXED. in
yellow with a drop as the full stop). Use it on every new video wherever Get Fixed appears; `engine.endcard()` and
`confessions/endcard.py` already draw it. Don't type "GET FIXED" as a stand-in for the logo.
