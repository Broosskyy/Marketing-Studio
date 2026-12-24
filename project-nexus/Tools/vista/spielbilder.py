"""Crops real screenshots of the game for the storyboards. The full pictures come from a test run (Unity/Shots, not in git)."""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); OUT = os.path.dirname(os.path.dirname(HERE))+'/Docs/OverhaulV2/einstiege/'; _r = os.path.dirname(os.path.dirname(HERE)); SHOTS = (_r.split('/wt/')[0]+'/project-nexus' if '/wt/' in _r else _r)+'/Unity/Shots/'
CROPS = dict(e1_1_kueche=('districts/12_room_home_inside.png', (385, 90, 1665, 810)), e1_5_anzug=('opening/05_transform.png', (320, 60, 1600, 780)), e1_6_mawgrid=('opening/12_boss_intro.png', (200, 0, 1764, 880)))
os.makedirs(OUT, exist_ok=True)
for n, (f, c) in CROPS.items(): Image.open(SHOTS+f).convert('RGB').crop(c).resize((1280, 720), Image.LANCZOS).save(OUT+n+'.jpg', quality=88, subsampling=0); print(n, os.path.getsize(OUT+n+'.jpg')//1024, 'KB from', f)
