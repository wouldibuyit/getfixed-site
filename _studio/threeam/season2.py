"""3am Sound season 2 (eps 5-10): horror hook -> reality-TV diva twist -> confessional -> real fix -> 'Follow for ep N+1'.
python3 season2.py  writes ../veo/requests/3am-sound-05.json .. 3am-sound-10.json (frames, clips, transcripts)."""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
OUT = '_studio/veo/out'
HORROR = ('Horror-trailer mood like a modern A24 film: deep shadows, film grain, anamorphic lens, shallow depth of field, '
          'eerie stillness. No people, no creatures, no text, no logos, no readable numbers.')
TOON = ('Pixar-quality 3D animated film still, glossy, cinematic soft light, shallow depth of field. Funny reality-TV drama mood. '
        'Original character designs, not based on any real person or existing character. No text, no logos.')
VOICE = 'lip-synced, in a dramatic Australian reality-TV accent'
NEG = 'text, subtitles, captions, logos, watermark, music, real people'

CAST = {
 'tina': 'Termite Tina, an original cartoon termite: pale cream body, big expressive eyes with long lashes, two long antennae, '
         'oversized gold hoop earrings, a sparkly sequinned mini-dress and a dramatic RED feathered wrap',
 'carol': 'Aircon Carol, an original cartoon wall-mounted split-system air conditioner with a face on its front panel: glossy white body, '
          'huge false eyelashes, glossy pink lips, a pearl necklace draped over the top, little cartoon arms',
 'frank': 'Frank the Fridge, an original cartoon retro mint-green fridge with a face on the door: chrome handle moustache, thick gold chain, '
          'cocky grin, little cartoon arms',
 'sharon': 'Smokey Sharon, an original cartoon round white ceiling smoke alarm with a face: oversized white sunglasses pushed up, '
           'a tiny blinking red light like a beauty spot, perfectly drawn brows, a petty side-eye',
 'pete': 'Possum Pete, an original cartoon brushtail possum: grey fur, bushy black tail, big shiny eyes, a burgundy velvet blazer, '
         'a cheeky grin',
 'gloria': 'Gutter Gloria, an original cartoon metal roof gutter with a face: wearing a gown made of wet brown leaves and twigs, '
           'a tiara of gum leaves, mascara streaks, overflowing with water',
}

EPS = {
 5: dict(tc='3:07 AM · BONDI', hook='Clicking<br>in the wall?', cast=['tina'],
   a='A dark hallway wall inside an old Bondi weatherboard house at 3am: painted timber skirting board and a hairline crack in the plaster, '
     'a shaft of cold blue moonlight across the wall, a small pile of fine sawdust on the floor below the skirting.',
   a_clip='Photoreal horror film, static camera on the dark wall. Silence, then fast dry clicking and tapping from inside the wall, '
          'tik-tik-tik-tik, stopping and starting, getting louder, a little sawdust trickles from the skirting. No music, no dialogue.',
   b='Inside the hollowed-out timber of a house wall, a lavish candle-lit dinner party on a long table carved from wood with tiny '
     'wine glasses and a sawdust feast. At the head of the table {tina} stands mid-gasp with one hand on her chest while small cartoon '
     'worker termites lean in to gossip.',
   b_clip='3D animated reality-TV dinner party. A worker termite guest leans in and whispers {v}: "Tina... is that the skirting board?" '
          'Tina gasps, clutches her chest and snaps {v}: "It is AGED timber, darling!" The guests gasp. Wine glasses clink, candles flicker, no music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {tina} sits on a tiny velvet armchair inside a wooden tunnel '
     'decorated like a glamorous lounge, a little vase of flowers and a soft lamp behind her, looking straight into the camera with one '
     'eyebrow raised and a smug smile, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Tina looks straight into the camera and says {v}: "That clicking? That\'s us banging our heads '
          'on the walls." She sips from a tiny glass and adds: "It\'s not a party, babe. It\'s an alarm." Static camera, slow push-in, no music.',
   fix='Don’t spray them.<br>Get a licensed<br><span class="y">termite inspection.</span>',
   cap='Clicking in the wall at 3am? 🫣 Meet Termite Tina. Her soldiers bang their heads on the tunnel walls as an alarm (yes, really).\n\n'
       'The real fix: don\'t spray them. Get a licensed termite inspection.\n\nWho\'s heard this at their place? 👇 Follow so you don\'t miss episode 6\n\n'
       '#Bondi #EasternSuburbs #Sydney #termites #SydneyHomes #3amSound'),
 6: dict(tc='2:31 AM · COOGEE', hook='Why is the<br>wall crying?', cast=['carol'],
   a='A dark Coogee bedroom on a hot summer night: a wall-mounted split-system air conditioner high on the wall, a slow trail of water '
     'running down the painted wall below it into a puddle on the timber floor, sheer curtains, cold blue moonlight.',
   a_clip='Photoreal horror film, very slow push-in on the air conditioner. A low rattle from the unit, then drip... drip... drip, '
          'loud in the silence, water running down the wall. The rattle stops. One heavy drip. No music, no dialogue.',
   b='A glamorous lounge set at night during a heatwave: {carol} on the wall having a full diva meltdown, water streaming from her vents like '
     'tears with mascara-style streaks, while a tiny cartoon desk fan friend fans her and a cartoon thermometer reads very hot.',
   b_clip='3D animated reality-TV meltdown. Carol sobs, water pouring from her vents like tears, and wails {v}: "Forty degrees, and NOBODY '
          'cleaned my filters?!" She flings a tiny towel. The desk fan gasps. No music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {carol} mounted on a jewel-toned teal wall with soft beauty lighting, '
     'dabbing her vents with a tiny tissue, composed again, looking straight at the camera, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Carol dabs her vent with a tissue, looks straight at the camera and says {v}: "I am NOT crying. '
          'My drain line is blocked." Beat. "There\'s a difference." Static camera, slow push-in, no music.',
   fix='Dripping inside?<br>Blocked drain or<br>dirty filters. <span class="y">Clean them<br>monthly.</span>',
   cap='Why is the wall crying at 2:31am? 😭 Meet Aircon Carol.\n\nThe real fix: water dripping from your split system is usually a blocked '
       'drain line or dirty filters. Clean the filters monthly in summer, and get an aircon tech to clear the drain.\n\n'
       'Who\'s got a Carol? 👇 Follow so you don\'t miss episode 7\n\n#Coogee #EasternSuburbs #Sydney #aircon #SydneyHomes #3amSound'),
 7: dict(tc='1:58 AM · RANDWICK', hook='What’s buzzing<br>in the cupboard?', cast=['frank', 'carol'],
   a='A dark Randwick hallway at night: a small cupboard door slightly open on an old electrical switchboard, a faint glow inside, '
     'the hallway light above flickering, cold blue moonlight.',
   a_clip='Photoreal horror film, static camera on the switchboard cupboard. A low electric buzz rises, the hallway light flickers, '
          'a tiny crackle and spark of light inside the cupboard. The buzz gets louder. No music, no dialogue.',
   b='A dramatic reality-TV dinner table fight in a glossy kitchen at night: {frank} on one side and {carol} on the other, both shouting '
     'across a table set with cocktails, tiny electric sparks crackling between them in the air, a cartoon switchboard in the background glowing.',
   b_clip='3D animated reality-TV table fight. Frank slams the table and yells {v}: "I keep the prosecco COLD, Carol!" Carol shrieks back {v}: '
          '"And I keep everyone ALIVE!" Sparks crackle between them and the lights flicker. No music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {frank} in a moody jewel-toned purple set with soft beauty lighting, '
     'adjusting his gold chain, looking straight at the camera with wide nervous eyes, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Frank adjusts his gold chain, looks into the camera and says {v}: "Then the switchboard started '
          'buzzing." He swallows nervously. "Never a good sign, babe." The lights flicker behind him. Static camera, no music.',
   fix='Buzzing switchboard?<br>Call a <span class="y">licensed<br>electrician</span> now.',
   cap='What\'s buzzing in the cupboard at 1:58am? ⚡ Frank the Fridge vs Aircon Carol.\n\nThe real fix: a buzzing or crackling switchboard '
       'isn\'t normal. Call a licensed electrician straight away.\n\nTeam Frank or Team Carol? 👇 Follow so you don\'t miss episode 8\n\n'
       '#Randwick #EasternSuburbs #Sydney #electrician #SydneyHomes #3amSound'),
 8: dict(tc='3:33 AM · BRONTE', hook='Chirp...<br>every 40 seconds?', cast=['sharon'],
   a='A dark Bronte bedroom ceiling at night seen from the bed: a round white smoke alarm on the ceiling with a tiny red light, '
     'cold blue moonlight through venetian blinds making stripes across the ceiling.',
   a_clip='Photoreal horror film, static camera on the smoke alarm. Silence. One sharp high CHIRP and the red light blinks. Long silence. '
          'Another CHIRP. The sheets rustle as someone groans off screen. No music, no dialogue.',
   b='A bedroom at night: {sharon} on the ceiling glaring down at a lump under the doona, with a petty little smirk, her red light '
     'glowing, a cartoon sleep mask lying on the pillow.',
   b_clip='3D animated reality-TV drama. Sharon chirps loudly, then leans down from the ceiling and says {v}: "Ten years I\'ve watched over you." '
          'She chirps again. "And you forgot my battery? Again?" The doona groans. No music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {sharon} on a ceiling-style set with a jewel-toned magenta backdrop, '
     'soft beauty lighting, sunglasses pushed up, a glass of something sparkling, looking straight at the camera, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Sharon lowers her sunglasses, looks into the camera and says {v}: "Every chirp is personal." '
          'She chirps. "Change my battery... or replace me. I\'m ten, darling." Static camera, slow push-in, no music.',
   fix='Chirp = low battery.<br>Replace smoke alarms<br><span class="y">every 10 years.</span>',
   cap='That chirp at 3:33am? 😤 Meet Smokey Sharon. She holds grudges.\n\nThe real fix: a chirp means a low battery. Fire and Rescue NSW '
       'says to replace the whole smoke alarm every 10 years.\n\nHow old is yours? 👇 Follow so you don\'t miss episode 9\n\n'
       '#Bronte #EasternSuburbs #Sydney #smokealarm #SydneyHomes #3amSound'),
 9: dict(tc='2:14 AM · CLOVELLY', hook='Who’s stomping<br>on the ceiling?', cast=['pete', 'tina', 'carol'],
   a='A dark Clovelly living room at night seen from the couch, looking up at a white plaster ceiling with a small water-stain-free '
     'access hatch, a still ceiling fan, cold blue moonlight.',
   a_clip='Photoreal horror film, very slow push-in on the ceiling. Heavy thumps run across the ceiling from one side to the other, '
          'then scratching, then a loud hiss and a thud. Dust falls from the hatch. No music, no dialogue.',
   b='A glamorous party in a roof space lit with fairy lights: {tina} and {carol} holding cocktails turn in shock as {pete} drops in '
     'through a gap in the roof holding a bottle of champagne, mid-pop.',
   b_clip='3D animated reality-TV party. Pete drops in through the roof gap and pops a champagne bottle. Tina gasps {v}: "Who invited HIM?!" '
          'Pete grins {v}: "Nobody, love. I found the gap." Carol drips in shock. No music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {pete} lounging in a tiny velvet armchair in a jewel-toned emerald set, '
     'soft beauty lighting, champagne flute in hand, looking straight at the camera with a cheeky grin, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Pete swirls his champagne, looks into the camera and says {v}: "I\'m protected, darling." '
          'He winks. "You can\'t just kick me out." Static camera, slow push-in, no music.',
   fix='Possums are protected.<br>Fit a <span class="y">one-way flap</span>,<br>then seal the gap.',
   cap='Who\'s stomping on the ceiling at 2:14am? 🐾 Possum Pete crashed the party.\n\nThe real fix: possums are protected in NSW, so you '
       'can\'t trap or move them without a licence. Once he\'s out, a one-way flap and sealing the gap keeps him out.\n\n'
       'Who\'s got a Pete? 👇 Follow so you don\'t miss episode 10\n\n#Clovelly #EasternSuburbs #Sydney #possum #SydneyHomes #3amSound'),
 10: dict(tc='4:02 AM · MAROUBRA', hook='Drip... drip...<br>drip...', cast=['gloria', 'tina', 'carol', 'frank', 'sharon', 'pete'],
   a='A dark Maroubra hallway during a summer thunderstorm: water dripping from a brown stain in the white ceiling into a metal bucket '
     'on the timber floor, rain on the window, a flash of lightning.',
   a_clip='Photoreal horror film, static camera on the bucket. Thunder rumbles, rain hammers the roof, then drip... plink... drip... plink '
          'into the bucket, faster and faster. Lightning flashes. No music, no dialogue.',
   b='A glossy reality-TV reunion stage: plush couches in a semicircle with {tina}, {carol}, {frank}, {sharon} and {pete} all in their best '
     'outfits, big flower arrangements, and water dripping from the ceiling onto the coffee table in the middle.',
   b_clip='3D animated reality-TV reunion. A drip lands on the coffee table. Everyone freezes. Tina shrieks {v}: "Who is LEAKING?!" '
          'All the cast slowly look up at the ceiling together. Thunder. No music.',
   c='A reality-TV talking-head confessional framed in vertical 9:16: {gloria} in a jewel-toned navy set with soft beauty lighting, dripping, '
     'a tear rolling down, looking straight at the camera, centred in the lower two thirds.',
   c_clip='3D animated reality-TV confessional. Gloria sniffs, water spilling over her edge, looks into the camera and says {v}: '
          '"Nobody has cleaned me since 2019." She flicks a wet leaf away. "So yes. I overflowed." Static camera, slow push-in, no music.',
   fix='Clear your gutters<br>before storms, or water<br>backs up <span class="y">into the roof.</span>',
   cap='Drip... drip... at 4:02am ⛈️ The reunion. And Gutter Gloria finally spills.\n\nThe real fix: NSW SES says to clear gutters, downpipes '
       'and drains regularly. Blocked gutters overflow under the eaves into your roof.\n\nWho should come back next season? 👇 '
       'Follow so you don\'t miss season 2\n\n#Maroubra #EasternSuburbs #Sydney #stormseason #SydneyHomes #3amSound'),
}


def cast_text(ep):
    return {k: CAST[k] for k in CAST}


def jobs(n):
    e = EPS[n]; d = f'{OUT}/3am-sound-{n:02d}'; fmt = dict(CAST, v=VOICE)
    j = []
    # character sheets for anyone appearing for the first time, shared across episodes by path
    for k in e['cast']:
        first = min(m for m, x in EPS.items() if k in x['cast'])
        if first == n:
            j.append(dict(id=f'sheet_{k}', type='image', aspect='9:16', prompt=
                f'Character design sheet for a 3D animated comedy series: {CAST[k]}. Full body, front three-quarter view, standing in a glamorous '
                f'pose on a clean pale background. {TOON}'))
    refs = []
    for k in e['cast']:
        first = min(m for m, x in EPS.items() if k in x['cast'])
        refs.append(f'{OUT}/3am-sound-{first:02d}/sheet_{k}.png')
    if n != 5:
        j.append(dict(id=f'ep{n}_frame_a', type='image', aspect='9:16', prompt=f'Cinematic film still, vertical 9:16. {e["a"]} {HORROR}'))
    j.append(dict(id=f'ep{n}_frame_b2', type='image', aspect='9:16', refs=refs,
                  prompt=f'Vertical 9:16. Use the attached character sheets for exact character designs. {e["b"].format(**fmt)} {TOON}'))
    j.append(dict(id=f'ep{n}_frame_c2', type='image', aspect='9:16', refs=refs[:1] if n != 7 else [refs[0]],
                  prompt=f'Vertical 9:16. Use the attached character sheet for the exact character design. {e["c"].format(**fmt)} {TOON}'))
    j.append(dict(id=f'ep{n}_clip_a', type='video', image=f'{d}/ep{n}_frame_a.png', resolution='720p', model='gemini-omni-1.2-flash',
                  prompt=e['a_clip'], negative=NEG + ', people, ghost, monster, face'))
    j.append(dict(id=f'ep{n}_clip_b', type='video', image=f'{d}/ep{n}_frame_b2.png', resolution='720p', model='gemini-omni-1.2-flash',
                  prompt=e['b_clip'].format(**fmt), negative=NEG))
    j.append(dict(id=f'ep{n}_clip_c', type='video', image=f'{d}/ep{n}_frame_c2.png', resolution='720p', model='gemini-omni-1.2-flash',
                  prompt=e['c_clip'].format(**fmt), negative=NEG))
    for c in 'bc':
        j.append(dict(id=f'ep{n}_clip_{c}_words', type='transcribe', media=f'{d}/ep{n}_clip_{c}.mp4'))
    return j


if __name__ == '__main__':
    R = os.path.join(H, '..', 'veo', 'requests')
    for n in EPS:
        p = os.path.join(R, f'3am-sound-{n:02d}.json')
        old = json.load(open(p))['jobs'] if os.path.exists(p) else []
        new = jobs(n); ids = {x['id'] for x in new}
        keep = [x for x in old if x['id'] not in ids]  # ep5 keeps its approved frame a
        json.dump({'jobs': keep + new}, open(p, 'w'), indent=1, ensure_ascii=False)
        print(p, len(keep + new))
