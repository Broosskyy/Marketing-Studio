"""Sounds of Harrenmark: the bell and its music, computed from nothing. make.py <Resources/Audio> [name...]
The music is one tune of 32 bars in D dorian, 96 beats a minute: the base (lute, drone, small drum) and the top (flute, second lute, tambourine) have the same length and lie on each other."""
import sys, os, json, subprocess, tempfile, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(112)

def save(path, x, peak=.86, bitrate='160k'):
    x = np.atleast_2d(x); x = x if x.shape[0] == 2 else np.vstack([x[0], x[0]])
    x = x/np.abs(x).max()*peak; t = tempfile.mktemp('.wav')
    with wave.open(t, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', t, '-c:a', 'libvorbis', '-b:a', bitrate, path], check=True); os.remove(t)

def bell(f=220., seconds=7.):
    """Partials of a church bell: hum, prime, minor third, fifth, octave and what is above. The low ones live longest, pairs beat against each other."""
    n = int(SR*seconds); t = np.arange(n)/SR; x = np.zeros((2, n))
    for r, a, d in [(.5, .55, 5.2), (1, .62, 3.6), (1.19, .58, 2.9), (1.5, .26, 2.0), (2, .8, 2.1), (2.52, .30, 1.2), (2.67, .26, 1.0), (3.01, .34, .9), (4.02, .24, .55), (5.4, .16, .34), (6.8, .10, .22), (8.3, .07, .14)]:
        for c in range(2):
            for k in (-1, 1): x[c] += a*.5*np.exp(-t/d*1.15)*np.sin(2*np.pi*f*r*(1+k*.0007*(1+.4*c))*t+rng.uniform(0, 6.28))
    hit = rng.normal(size=n)*np.exp(-t/.012); k = np.exp(-np.arange(60)/9.); x += np.convolve(hit, k/k.sum())[:n]*.9
    return room(x*np.minimum(1, t/.0015)*np.minimum(1, (seconds-t)/.6), 1.6, .22)

def room(x, seconds=1.1, wet=.2):
    n = int(SR*seconds); t = np.arange(n)/SR; out = x.copy(); m = x.shape[1]
    for c in range(2):
        h = rng.normal(size=n)*np.exp(-t*6.9/seconds); h = np.convolve(h, np.ones(9)/9, 'same'); h[:int(.011*SR)] = 0; h /= np.sqrt((h**2).sum())
        s = 1 << int(np.ceil(np.log2(m+n))); w = np.fft.irfft(np.fft.rfft(x[c], s)*np.fft.rfft(h, s), s); out[c] += wet*w[:m]; tail = w[m:m+n]; out[c, :min(n, m)] += wet*tail[:min(n, m)]*LOOP
    return out
LOOP = 0  # 1 while music is made: the echo of the end lies under the beginning, so the loop has no seam

def pluck(f, seconds, bright=.5, body=1.):
    n = int(SR*seconds); p = SR/f; N = int(p); frac = p-N; buf = rng.uniform(-1, 1, N+1); buf = buf-buf.mean()
    for _ in range(int(3-2*bright)): buf = .5*(buf+np.roll(buf, 1))
    # String filter, whole periods at a time.
    out = np.empty(n+N+2); out[:N+1] = buf; g = .9965 if f < 200 else .994 if f < 400 else .990; i = N+1
    while i < n:
        j = min(i+N-1, n); a = out[i-N-1:j-N-1] if i-N-1 >= 0 else np.zeros(j-i); b = out[i-N:j-N]; m = min(len(a), len(b)); out[i:i+m] = g*((.5-frac*.5+.25)*b[:m]+(.25+frac*.5)*a[:m]); i += m
    x = out[:n]; t = np.arange(n)/SR; return x*np.minimum(1, t/.002)*np.minimum(1, (seconds-t)/.05)*body

def flute(f, seconds):
    n = int(SR*seconds); t = np.arange(n)/SR; vib = 1+.004*np.sin(2*np.pi*5.1*t)*np.clip(t*3-.6, 0, 1); ph = 2*np.pi*np.cumsum(f*vib)/SR
    air = rng.normal(size=n); air = np.convolve(air, np.ones(6)/6, 'same')*.07; e = np.minimum(1, t/.05)*np.minimum(1, (seconds-t)/.07); e = np.clip(e, 0, 1)
    return (np.sin(ph)+.32*np.sin(2*ph)+.10*np.sin(3*ph)+air)*e*(.86+.14*np.sin(2*np.pi*4.7*t))

def drum(f=82, seconds=.4):
    t = np.arange(int(SR*seconds))/SR; return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*30))/30))*np.exp(-t*11)+rng.normal(size=len(t))*np.exp(-t*90)*.18
def shake(seconds=.12):
    t = np.arange(int(SR*seconds))/SR; x = rng.normal(size=len(t)); x = np.diff(x, prepend=0); return (x+sum(np.sin(2*np.pi*q*t) for q in (6200, 7900, 9400))*.5)*np.exp(-t*42)

HZ = lambda m: 440*2**((m-69)/12)
def music():
    global LOOP
    beat = 60/96; bars = 32; n = int(SR*beat*4*bars); base = np.zeros((2, n)); top = np.zeros((2, n))
    def put(buf, x, at, vol, pan=0.):
        i = int(at*beat*SR) % n; idx = (i+np.arange(len(x))) % n; l, r = np.cos((pan+1)*np.pi/4), np.sin((pan+1)*np.pi/4); buf[0][idx] += x*vol*l; buf[1][idx] += x*vol*r
    D, C, G, A, F, E = [50, 57, 62, 65], [48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 53, 57, 60], [40, 52, 55, 59]
    A1 = [D, D, C, D, F, C, A, D]; B1 = [F, C, G, D, F, G, A, A]; chords = A1+A1+B1+A1
    # melody in eighths: (degree midi, length in eighths); 0 is a rest
    a = [[(74, 3), (76, 1), (77, 2), (74, 2)], [(69, 4), (72, 2), (74, 2)], [(76, 3), (74, 1), (72, 2), (67, 2)], [(69, 6), (0, 2)], [(77, 3), (76, 1), (74, 2), (72, 2)], [(76, 2), (72, 2), (67, 2), (72, 2)], [(74, 2), (72, 1), (71, 1), (69, 2), (72, 2)], [(74, 6), (0, 2)]]
    b = [[(81, 4), (79, 2), (77, 2)], [(79, 3), (77, 1), (76, 2), (72, 2)], [(74, 2), (76, 2), (79, 2), (83, 2)], [(81, 6), (0, 2)], [(77, 2), (79, 2), (81, 2), (84, 2)], [(83, 3), (81, 1), (79, 2), (74, 2)], [(76, 4), (74, 2), (72, 2)], [(69, 6), (0, 2)]]
    tune = a+a+b+a; pattern = [0, 2, 3, 1, 2, 3, 2, 1]
    for k in range(bars):
        c = chords[k]
        for i, p in enumerate(pattern): put(base, pluck(HZ(c[p]), 1.9, .45), k*4+i*.5+rng.uniform(-.012, .014), (.62 if i == 0 else .40)+rng.uniform(-.05, .05), -.25+.12*p)
        put(base, pluck(HZ(c[0]-12), 2.6, .2), k*4, .50, 0)
        put(base, drum(), k*4, .30, .1); put(base, drum(104, .25), k*4+2.5, .16, .1); put(base, drum(96, .3), k*4+3, .20, .1)
        at = k*4
        for m, l in tune[k]:
            if m:
                put(top, flute(HZ(m), l*.5*beat*.97), at+.01, .30, .22)
                if 8 <= k < 16 or k >= 24: put(top, pluck(HZ(m-12), 1.2, .8), at, .34, -.45)
            at += l*.5
        for i in range(8): put(top, shake(), k*4+i*.5, .10 if i%2 else .05, .5)
    # hurdy-gurdy: open fifth that breathes, seamless because every partial is a whole number of turns
    t = np.arange(n)/SR; T = n/SR; dr = np.zeros(n)
    for m, v in ((50, 1), (57, .7), (38, .5)):
        for h in range(1, 10): f = round(HZ(m)*h*T)/T; dr += v/h**1.25*np.sin(2*np.pi*f*t+rng.uniform(0, 6.28))*(1+.25*np.sin(2*np.pi*round(.7*h**.5*T)/T*t))
    dr *= .040*(1+.22*np.cos(2*np.pi*(8/T)*t)); base += dr
    LOOP = 1; r = room(base, 1.5, .22), room(top, 1.9, .34); LOOP = 0
    return r

out = sys.argv[1]; want = sys.argv[2:]; new = []
def do(name, x, peak, gain, loop, kind, bitrate='160k'):
    save(os.path.join(out, name+'.ogg'), x, peak, bitrate); new.append(dict(name=name, loop=loop, gain=gain, kind=kind))
if not want or 'hm_bell' in want: do('hm_bell', bell(), .9, .8, False, 'sfx', '112k')
if not want or 'harren' in want:
    b, t = music(); do('harren_base', b, .60, .7, True, 'music'); do('harren_top', t, .46, .7, True, 'music')
p = os.path.join(out, 'audio.json'); s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; have = {c['name'] for c in json.loads(s)['clips']}
for c in new:
    if c['name'] not in have: s = s.rstrip(); assert s.endswith(']}'); s = s[:-2].rstrip()+','+nl+'  '+json.dumps(c)+nl+']}'+nl
open(p, 'w', encoding='utf-8', newline='').write(s)
