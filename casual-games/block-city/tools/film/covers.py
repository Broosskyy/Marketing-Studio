"""Cover pictures (1080x1920) from the recordings. Everything stays inside the middle square: the profile grid crops."""
from kit import *
def still(name, at):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(at), "-i", str(raw(name, "mp4")), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE).stdout
    f = cv2.LUT(np.frombuffer(p, np.uint8).reshape(H, W, 3).copy(), GRADE)
    yy = np.arange(H, dtype=np.float32)[:, None, None]; return (f * (1 - .5 * np.clip(1 - np.abs(yy - 580) / 330, 0, 1))).astype(np.uint8)
def cover(n, clip, at, one, two, fill=GOLD, sizes=(150, 200)):
    f = still(clip, at)
    put(f, word(one, sizes[0], WHITE, -4), W / 2, 500); put(f, word(two, sizes[1], fill, -4), W / 2, 670)
    put(f, word("BLOCK CITY", 92, WHITE, 0), W / 2, 1425)
    cv2.imwrite(str(OUT / f"{n}_{L('titelbild', 'cover')}.png"), f); return f
if __name__ == "__main__":
    all_five = [cover(1, "tower", 1.35, L("SIEHST DU", "SEE THIS"), L("DAS HAUS?", "HOUSE?"), RED),
        cover(2, "beam", 2.75, L("EINER GEGEN", "ONE ON"), L("EINEN", "ONE")), cover(3, "street", 1.0, L("DER", "THE"), "TRAILER"),
        cover(4, "hud", 1.6, L("5 GEGEN 5", "5 VS 5"), "GAMEPLAY", BLUE), cover(5, "looks", 2.1, L("WELCHE FARBE", "WHICH COLOUR"), L("BIST DU?", "ARE YOU?"))]
    cv2.imwrite(str(R / f"covers_{LANG}.jpg"), cv2.resize(np.concatenate(all_five, 1), (1800, 640), interpolation=cv2.INTER_AREA))
