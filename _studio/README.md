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
