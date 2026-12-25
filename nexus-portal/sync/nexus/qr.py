"""QR code for the terminal, own small generator: bytes, error level M, versions 1 to 10."""

# version: (error words per block, [(blocks, data words)])
BLOCKS = {1: (10, [(1, 16)]), 2: (16, [(1, 28)]), 3: (26, [(1, 44)]), 4: (18, [(2, 32)]), 5: (24, [(2, 43)]), 6: (16, [(4, 27)]), 7: (18, [(4, 31)]), 8: (22, [(2, 38), (2, 39)]), 9: (22, [(3, 36), (2, 37)]), 10: (26, [(4, 43), (1, 44)])}
ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50]}

EXP, LOG = [0]*512, [0]*256
_x = 1
for _i in range(255):
    EXP[_i], LOG[_x] = _x, _i
    _x = _x << 1 ^ (0x11d if _x & 128 else 0)
for _i in range(255, 512):
    EXP[_i] = EXP[_i-255]


def correction(data, n):
    gen = [1]
    for i in range(n):
        new = gen+[0]
        for j, g in enumerate(gen):
            if g:
                new[j+1] ^= EXP[LOG[g]+i]
        gen = new
    rest = list(data)+[0]*n
    for i in range(len(data)):
        f = rest[i]
        if f:
            for j in range(1, n+1):
                if gen[j]:
                    rest[i+j] ^= EXP[LOG[gen[j]]+LOG[f]]
    return rest[-n:]


def words(text):
    raw = text.encode('utf-8')
    for version, (ec, groups) in BLOCKS.items():
        room = sum(n*d for n, d in groups)
        count = 8 if version < 10 else 16
        if 4+count+8*len(raw) <= room*8:
            break
    else:
        raise ValueError('Text zu lang für einen QR-Code')
    bits = '0100'+format(len(raw), f'0{count}b')+''.join(format(b, '08b') for b in raw)
    bits += '0'*min(4, room*8-len(bits))
    bits += '0'*(-len(bits) % 8)
    data = [int(bits[i:i+8], 2) for i in range(0, len(bits), 8)]
    data += [0xec if i % 2 == 0 else 0x11 for i in range(room-len(data))]
    blocks, at = [], 0
    for n, d in groups:
        for _ in range(n):
            blocks.append(data[at:at+d])
            at += d
    ecs = [correction(b, ec) for b in blocks]
    out = [b[i] for i in range(max(map(len, blocks))) for b in blocks if i < len(b)]
    return version, out+[e[i] for i in range(ec) for e in ecs]


MASKS = [lambda y, x: (y+x) % 2 == 0, lambda y, x: y % 2 == 0, lambda y, x: x % 3 == 0, lambda y, x: (y+x) % 3 == 0, lambda y, x: (y//2+x//3) % 2 == 0,
         lambda y, x: y*x % 2+y*x % 3 == 0, lambda y, x: (y*x % 2+y*x % 3) % 2 == 0, lambda y, x: ((y+x) % 2+y*x % 3) % 2 == 0]


def penalty(m):
    n, score = len(m), 0
    lines = [list(r) for r in m]+[[m[y][x] for y in range(n)] for x in range(n)]
    for line in lines:
        run = 1
        for i in range(1, n+1):
            if i < n and line[i] == line[i-1]:
                run += 1
            else:
                score += run-2 if run >= 5 else 0
                run = 1
        s = ''.join('1' if v else '0' for v in line)
        score += 40*sum(s.startswith(p, i) for i in range(n-10) for p in ('10111010000', '00001011101'))
    score += 3*sum(m[y][x] == m[y+1][x] == m[y][x+1] == m[y+1][x+1] for y in range(n-1) for x in range(n-1))
    dark = sum(map(sum, m))*100/(n*n)
    return score+10*int(abs(dark-50)//5)


def code(text):
    """Square of True (dark) and False."""
    version, data = words(text)
    n = 17+4*version
    m, fixed = [[False]*n for _ in range(n)], [[False]*n for _ in range(n)]

    def put(y, x, v):
        m[y][x], fixed[y][x] = bool(v), True
    for cy, cx in ((3, 3), (3, n-4), (n-4, 3)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if 0 <= cy+dy < n and 0 <= cx+dx < n:
                    put(cy+dy, cx+dx, max(abs(dy), abs(dx)) not in (2, 4))
    for cy in ALIGN[version]:
        for cx in ALIGN[version]:
            if not fixed[cy][cx]:
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        put(cy+dy, cx+dx, max(abs(dy), abs(dx)) != 1)
    for i in range(8, n-8):
        if not fixed[6][i]:
            put(6, i, i % 2 == 0)
        if not fixed[i][6]:
            put(i, 6, i % 2 == 0)
    for i in range(9):
        for y, x in ((8, i), (i, 8)):
            if not fixed[y][x]:
                put(y, x, False)
    for i in range(8):
        put(8, n-1-i, False)
        put(n-1-i, 8, False)
    put(n-8, 8, True)
    if version >= 7:
        rest = version
        for _ in range(12):
            rest = rest << 1 ^ (0x1f25 if rest >> 11 else 0)
        info = version << 12 | rest
        for i in range(18):
            put(i//3, n-11+i % 3, info >> i & 1)
            put(n-11+i % 3, i//3, info >> i & 1)
    bits = [w >> (7-i) & 1 for w in data for i in range(8)]
    at, up, x = 0, True, n-1
    while x > 0:
        x -= x == 6
        for y in (range(n-1, -1, -1) if up else range(n)):
            for c in (x, x-1):
                if not fixed[y][c]:
                    m[y][c] = bool(bits[at]) if at < len(bits) else False
                    at += 1
        up, x = not up, x-2
    best = None
    for k, mask in enumerate(MASKS):
        t = [[v if fixed[y][x] else v != mask(y, x) for x, v in enumerate(row)] for y, row in enumerate(m)]
        rest = k                                        # level M has the bits 00
        for _ in range(10):
            rest = rest << 1 ^ (0x537 if rest >> 9 else 0)
        f = (k << 10 | rest) ^ 0x5412
        bit = lambda i: bool(f >> i & 1)
        for i in range(6):
            t[i][8] = bit(i)
        t[7][8], t[8][8], t[8][7] = bit(6), bit(7), bit(8)
        for i in range(9, 15):
            t[8][14-i] = bit(i)
        for i in range(8):
            t[8][n-1-i] = bit(i)
        for i in range(8, 15):
            t[n-15+i][8] = bit(i)
        t[n-8][8] = True
        p = penalty(t)
        if best is None or p < best[0]:
            best = p, t
    return best[1]


def show(text):
    """The code as lines of half blocks, light on dark ground, with the quiet rim that cameras need."""
    q = code(text)
    n = len(q)+8
    full = [[False]*n for _ in range(4)]+[[False]*4+r+[False]*4 for r in q]+[[False]*n for _ in range(4)]
    full += [[False]*n] if len(full) % 2 else []
    pic = {(False, False): '█', (False, True): '▀', (True, False): '▄', (True, True): ' '}
    return '\n'.join(''.join(pic[(a, b)] for a, b in zip(full[y], full[y+1])) for y in range(0, len(full), 2))
