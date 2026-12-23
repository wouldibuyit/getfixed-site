"""The Real House Breaks of Sydney: six episodes with the new cast (scripts approved by Jayden, 23 Dec 2026).
One set per episode, fixed voice per character, shot/reverse-shot. Writes ../veo/requests/hb-NN-<slug>.json."""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
O = '_studio/veo/out'
S2 = lambda n, k: f'{O}/3am-sound-{n:02d}/sheet_{k}.png'
SHEET = {'tina': S2(5, 'tina'), 'carol': S2(6, 'carol'), 'frank': S2(7, 'frank'), 'sharon': S2(8, 'sharon'),
         'pete': S2(9, 'pete'), 'gloria': S2(10, 'gloria'), 'barry': f'{O}/confessions-02-switchboard/switchboard_sheet.png'}
LOOK = {
 'tina': 'Tina the Termite: pale cream termite with big lashy eyes, two long antennae, gold hoop earrings, sparkly sequinned mini-dress, red feathered wrap',
 'carol': 'Carol the Aircon: glossy white wall-mounted split-system air conditioner with a face on its front panel, huge false lashes, pink lips, pearl necklace, little arms',
 'frank': 'Frank the Fridge: retro mint-green fridge with a face on the door, chrome handle moustache, thick gold chain, little arms',
 'sharon': 'Sharon the Smoke Alarm: round white ceiling smoke alarm with a face, oversized white sunglasses pushed up, a tiny red light like a beauty spot',
 'pete': 'Pete the Possum: grey brushtail possum, bushy black tail, burgundy velvet blazer, cheeky grin',
 'gloria': 'Gloria the Gutter: metal roof gutter with a face, gown of wet brown leaves and twigs, gum-leaf tiara, mascara streaks',
 'barry': "Barry the Switchboard: cream-painted 1970s metal switchboard, the hinged door is his face with bulging anxious eyes and bushy brows, "
          "sweat drops, white ceramic fuses under his chin, tangled-wire hair that sparks, stubby arms",
}
VOICE = {
 'tina': "a breathy, posh Eastern Suburbs Australian woman's voice",
 'carol': "a dramatic, teary, high-pitched Australian woman's voice",
 'frank': "a deep, cocky, laid-back Australian man's voice",
 'barry': "a frazzled, fast, breathless Australian man's voice",
 'sharon': "a sharp, petty, nasal Australian woman's voice",
 'pete': "a cheeky, smooth, larrikin Australian man's voice",
 'gloria': "a husky, theatrical, weepy Australian woman's voice",
}
STYLE = ('Pixar-quality 3D animated film still, vertical 9:16, glossy reality-TV comedy, cinematic soft light, shallow depth of field. '
         'Original character designs from the attached sheet, not based on any real person or existing character. No text, no logos.')
CLIP = ('3D animated reality-TV comedy, Pixar quality, like a housewives show. {who} speaks in {voice}, lip-synced, with big catty '
        'expressions and hand gestures, talking to someone off screen {side}. The camera does a slow push-in. ')
NEG = 'text, subtitles, captions, logos, watermark, music, real people, a second talking face'

# (slug, star, [(speaker, set description for the frame, side they look, line + action)])
EPS = [
 ('05-tina', 'tina', 'the dinner party inside the wall', [
  ('tina', 'Tina stands at the head of a lavish candle-lit dinner table carved from timber inside a house wall cavity, tiny wine glasses, a sawdust feast, '
           'little termite guests, raising her glass to camera', 'to the right',
   'Tina raises her glass and says: "Welcome to my dinner party, darlings! Everything is locally sourced... from the skirting board." She looks off to the right and smirks: "Carol, babe, you look parched."'),
  ('carol', 'Carol is mounted high on a bedroom wall at night, water dripping from her vents, glaring down at a small hole in the skirting board below '
            'where warm candlelight glows out', 'down to the left',
   'Carol, dripping, snaps: "Parched? Tina, I am DRIPPING, because someone chewed through my wall!" She leans in: "We hear you crunching at 3am, babe. All of us."'),
  ('tina', 'Tina at the same candle-lit dinner table inside the wall cavity, a hand on her chest, guests behind her', 'to the right',
   'Tina flicks her wrap: "That\'s called fine dining, Carol." Then two heavy thuds come from inside the wall, thud thud. Everyone freezes. Tina whispers: "...That wasn\'t me. Who\'s banging?!"'),
 ]),
 ('06-carol', 'carol', 'the open-plan lounge and kitchen on a 40 degree night', [
  ('carol', 'Carol on the lounge-room wall of an open-plan Sydney home on a sweltering night, crying water from her vents, a desk fan, '
            'a thermometer glowing red, the kitchen visible across the room', 'to the left',
   'Carol sobs dramatically: "Forty degrees, and NOBODY has cleaned my filters since the Olympics!" She sniffs and glares to the left: "Frank, stop staring. It\'s rude."'),
  ('frank', 'Frank standing in the kitchen of the same open-plan home at night, his door slightly open with cold mist, a puddle on the lino in front of him', 'to the right',
   'Frank scoffs: "Staring? Carol, you\'re crying all over my lino!" He adjusts his gold chain: "I\'ve been opened three times today and I don\'t make a scene."'),
  ('carol', 'Carol on the same lounge-room wall, dabbing her vents with a tissue, the lights slightly dimmer', 'to the left',
   'Carol, ice cold: "Because you\'re cold inside, Frank. Everyone knows." The lights dim and a low electric hum rises. Carol looks around: "...Why is Barry buzzing?"'),
 ]),
 ('07-frank', 'frank', 'the kitchen and hallway during a blackout scare', [
  ('frank', 'Frank in a Sydney kitchen at night, the oven glowing on, the lights flickering, looking toward the hallway', 'to the left',
   'Frank, casual: "Carol\'s on, the oven\'s on, the pool pump\'s on..." He squints to the left: "Barry, babe, you\'re sparking. Need a minute?"'),
  ('barry', 'Barry in a dark timber hallway at night, sweating, sparks crackling from his wire hair, lights flickering', 'to the right',
   'Barry, frantic, sparks flying: "A minute? Frank, I\'m fifty-eight!" He points to the right: "I need a licensed sparky, not a FRIDGE in a gold chain!"'),
  ('frank', 'Frank in the same kitchen, hand on his chest, offended, the lights flickering', 'to the left',
   'Frank, offended: "Rude. I keep the prosecco cold, Barry. What do YOU do?" Then a loud clunk and the whole house goes black, only his fridge light glowing. Long beat. Frank, small: "...Okay. That."'),
 ]),
 ('08-sharon', 'sharon', 'the bedroom ceiling at 3am', [
  ('sharon', 'Sharon on a dark bedroom ceiling at 3am, moonlight through venetian blinds, her red light glowing, a petty glare', 'up and to the right',
   'Sharon lets out a sharp CHIRP and says: "That\'s for forgetting my battery." Another sharp CHIRP: "That\'s for my birthday." She glares up: "Pete, are you even listening?"'),
  ('pete', 'Pete lounging in a dusty roof cavity above a ceiling at night, on pink insulation batts, a tiny lamp, wearing his velvet blazer', 'down',
   'Pete groans and sits up: "Listening? Sharon, you chirp every forty seconds like a jealous ex!" He points down: "Some of us work nights!"'),
  ('sharon', 'Sharon on the same dark bedroom ceiling, sunglasses pushed up, smug', 'up and to the right',
   'Sharon, smug: "Work? Pete, you live in the ROOF. Rent-free." Then a loud scratching runs across the ceiling. Sharon freezes: "...And who is THAT?"'),
 ]),
 ('09-pete', 'pete', 'the party in the roof', [
  ('pete', 'Pete dropping into a glamorous party in a roof space lit with fairy lights, holding a bottle of champagne mid-pop', 'to the right',
   'Pete pops the champagne: "Surprise, darlings! Did someone order a party animal?" He looks right and grins: "Tina, love, you look... nibbled."'),
  ('tina', 'Tina at the same roof-space party under fairy lights, cocktail in hand, outraged', 'to the left',
   'Tina gasps: "Nibbled?! Pete, nobody invited you!" She jabs a finger: "You squeezed through a gap in the eaves wearing a BLAZER."'),
  ('pete', 'Pete at the same fairy-lit roof party, smoothing his velvet blazer', 'to the right',
   'Pete, smooth: "It\'s velvet, Tina. And I\'m protected, darling." Then heavy rain starts hammering the roof and water drips onto the dance floor. Pete looks up: "...Why is it raining INSIDE?"'),
 ]),
 ('10-gloria', 'gloria', 'the storm', [
  ('gloria', 'Gloria on the roofline of a Sydney house in a night thunderstorm, overflowing with water, leaves spilling, lightning behind', 'down',
   'Gloria wails over the rain: "Six YEARS nobody\'s cleaned me, and NOW there\'s a storm, suddenly I\'m the problem?" She glares down: "Sharon, stop chirping!"'),
  ('sharon', 'Sharon on a bedroom ceiling at night, water dripping around her from a brown stain, her sunglasses wet', 'up',
   'Sharon, furious, dripping: "I\'m not chirping, Gloria, I\'m WARNING!" She shakes water off: "You\'re full of leaves and you\'re pouring into the roof!"'),
  ('gloria', 'Gloria on the same roofline in the storm, flicking a wet leaf off her gown', 'down',
   'Gloria, grand: "I\'m not overflowing, Sharon. I\'m EXPRESSING myself." A drip, then gasps from everyone inside. Gloria peers down: "...Wait. Who invited the termites?"'),
 ]),
]


def request(slug, star, place, clips):
    d = f'{O}/hb-{slug}'; j = []
    for i, (who, frame, side, line) in enumerate(clips):
        c = 'abc'[i]
        same = i == 2 or (i == 1 and slug in ('06-carol', '09-pete'))
        refs = [SHEET[who]] + ([f'{d}/frame_a.png'] if same else [])
        j.append(dict(id=f'frame_{c}', type='image', aspect='9:16', refs=refs,
                      prompt=f'Use the attached character sheet for the exact character design ({LOOK[who]}). '
                             + (f'Same set, lighting and camera style as the second attached image. ' if same else '')
                             + f'{frame}. Medium close-up, the character centred in the lower two thirds, looking {side}. {STYLE}'))
    for i, (who, frame, side, line) in enumerate(clips):
        c = 'abc'[i]
        j.append(dict(id=f'clip_{c}', type='video', model='gemini-omni-1.2-flash', resolution='720p', image=f'{d}/frame_{c}.png',
                      prompt=CLIP.format(who=LOOK[who].split(':')[0], voice=VOICE[who], side=side) + line + ' No music.', negative=NEG))
    for c in 'abc':
        j.append(dict(id=f'clip_{c}_words', type='transcribe', media=f'{d}/clip_{c}.mp4'))
    return j


if __name__ == '__main__':
    for slug, star, place, clips in EPS:
        p = os.path.join(H, '..', 'veo', 'requests', f'hb-{slug}.json')
        json.dump({'jobs': request(slug, star, place, clips)}, open(p, 'w'), indent=1, ensure_ascii=False); print(p)
