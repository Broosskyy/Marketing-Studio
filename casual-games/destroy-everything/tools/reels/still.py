import sys
from kit import *
import edits
name, frames, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
r = getattr(edits, name)(); print(r.name, r.n, f"{r.n/30:.1f}s", "beat", r.beat, [c["a"] for c in r.cuts])
st = r.picture(only=frames); k = len(st); w = 1640 // max(k,4)
o = Image.new("RGB", (w * k, int(w * 16 / 9)))
for i, (n, f) in enumerate(sorted(st.items())): o.paste(Image.fromarray(f[..., ::-1]).resize((w - 6, int((w - 6) * 16 / 9)), Image.LANCZOS), (i * w, 0))
o.save(out)
