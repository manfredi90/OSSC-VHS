#!/usr/bin/env python3
"""VHS firmware, cvbs_decoder over many fields of a tape: colour of the first
picture lines (the colour phase jumps between fields) and position of every
line (sync pulses of another width at the end of the fields, unsteady sync
edges). Compares two versions of the decoder. The band without colour seen on a
Sony SLV-SE810 (3-12 lines in 12-22% of the fields) is reproduced with a weak
burst: +burst=0.6.
    tape.py <decoder A> [<decoder B>] [@case] [+seed=2] [+fields=30]"""
import numpy as np, subprocess, sys, os, math, tempfile, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../cvbs')
import warnings; warnings.simplefilter('ignore')
from cvbs_sim import cfg_for, hc_for, FSC, BARS
def build(rtl):
    n = os.path.join(tempfile.gettempdir(), 'tape_' + os.path.abspath(rtl).replace('/', '_'))
    subprocess.run(['verilator', '--cc', '--exe', '--build', '-O3', '-CFLAGS', '-O3', '-Wno-fatal', '-Wno-lint', '-Wno-style', '-GSIDE_W=2', '--top-module', 'cvbs_decoder',
                    '--Mdir', n, HERE + '/tb_tape.cpp', os.path.abspath(rtl), '-o', 'tb'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return n + '/tb'
D = dict(std='pal', fields=12, seed=1, angle=None, jline=12, pull=0, slide=0, noise=1.5, pnoise=3.0, drop=0.0, narrow=0, nlines=8, lead=0.0, jit=20.0, drift=2000.0, stripe=0, lbias=0, lbl=(0, 0), burst=1.0)
FS = 27e6
def gen(p):
    """samples, and for every line: true start (samples), colour reference phase"""
    pal = p['std'] in ('pal', 'pal60', 'palm', 'paln'); l625 = p['std'] in ('pal', 'paln'); FL = 312 if l625 else 262
    fh = 15625.0 if l625 else 15734.264; T = 1 / fh; fsc = FSC[p['std']]; r = np.random.default_rng(p['seed']); NL = FL * p['fields']
    off = p['drift'] * 1e-9 * np.sin(2 * np.pi * np.arange(NL + 1) / 170) + r.normal(0, p['jit'] * 1e-9, NL + 1)
    st = (np.arange(NL + 1) * T + off + 20e-6)
    ang = np.zeros(p['fields']); cur = 0
    for f in range(1, p['fields']):
        cur += r.uniform(-180, 180) if p['angle'] is None else p['angle']; ang[f] = cur
    n = int((NL + 0.2) * T * FS); G = np.zeros(n); hs = np.ones(n, np.uint8); vs = np.ones(n, np.uint8)
    act0, act1 = (10.5e-6 if pal else 9.4e-6), T - 1.5e-6; bs = 5.6e-6 if pal else 5.3e-6; bc = (10 if pal else 9) / fsc
    sig = 0.075e-6
    from scipy.special import erf
    step = lambda t, a: 0.5 * (1 + erf((t - a) / (sig * 1.414)))
    B = np.array(BARS); Yb = B @ [.299, .587, .114]; Ub = .492 * (B[:, 2] - Yb); Vb = .877 * (B[:, 0] - Yb)
    vbl = 9; first = 22 if l625 else 20
    for ln in range(NL):
        f, l = divmod(ln, FL); a, b = math.ceil(st[ln] * FS), math.ceil(st[ln + 1] * FS); b = min(b, n)
        if a >= n: break
        t = np.arange(a, b) / FS - st[ln]; ta = np.arange(a, b) / FS
        # colour phase of the tape: jump at line jline of the field (pull > 0: pulled in over that many lines)
        if l >= p['jline'] or f == 0: ph = ang[f] if (p['pull'] == 0 or f == 0) else ang[f] + (ang[f-1] - ang[f]) * math.exp(-(l - p['jline']) / p['pull'])
        else: ph = ang[f-1]
        if p['slide'] and f: ph = ang[f-1] + (ang[f] - ang[f-1]) * min(1, max(0, (l - p['jline'] + 1) / p['slide']))
        ph += r.normal(0, p['pnoise']); w = 2 * np.pi * fsc * ta + math.radians(ph); vsw = 1 if (not pal or ln % 2 == 0) else -1
        sw = 4.7e-6
        if p['narrow'] and l >= FL - 2 - p['nlines'] and l < FL - 2: sw -= p['narrow'] * 1e-9
        if l < 3: sw = T - 4.7e-6
        y = -0.3 * (step(t, 0) - step(t, sw)) - 0.3 * step(t, T)
        if l >= vbl:
            g = (step(t, bs) - step(t, bs + bc)) * p['burst']
            if pal: y += g * 0.15 * (-np.sin(w) + vsw * np.cos(w)) / math.sqrt(2)
            else:
                wb = w + (math.pi if p['stripe'] and l >= first and (l - first) % 17 < p['stripe'] else 0); y += -g * 0.14 * np.sin(wb)
        if l >= first and l < FL - 1:
            pos = np.clip((t - act0) / (act1 - act0), 0, .9999); k = (pos * 8).astype(int); e = np.zeros_like(t)
            for i in range(8):
                x0 = act0 + i * (act1 - act0) / 8; e += (Yb[i] - (Yb[i-1] if i else 0)) * step(t, x0)
            e -= Yb[7] * step(t, act1); y += 0.7 * e
            m = (t >= act0) & (t < act1); y[m] += 0.7 * (Ub[k[m]] * np.sin(w[m]) + vsw * Vb[k[m]] * np.cos(w[m]))
        elif 9 <= l < first and p['std'] in ('pal', 'ntsc'):       # copy protection pulses, vertical interval test signals
            for i in range(5): y += (0.5 + 0.5 * math.sin(f)) * 0.7 * (step(t, 14e-6 + i * 9e-6) - step(t, 17e-6 + i * 9e-6))
        if p['drop'] and r.random() < p['drop']:                   # dropout: noise over a part of 1-3 lines (burst included)
            y += r.normal(0, .25, len(t)) * (t > r.uniform(0, 4e-6) + 4.8e-6)
        G[a:b] += y
        # sync slicer: leading edge with noise (and a bias on lines lbl)
        le = st[ln] + r.normal(0, p['lead'] * 1e-9) + (p['lbias'] * 1e-9 if p['lbl'][0] <= l < p['lbl'][1] else 0)
        hs[max(0, math.ceil(le * FS)):math.ceil((st[ln] + 1.2e-6) * FS)] = 0
        if l < 3: vs[a:b] = 0
    x = np.clip(np.round(64 + G * 228.6 + r.normal(0, p['noise'], n)), 0, 255).astype(np.uint8)
    inc = int(round(fsc / FS * 2**32)) & 0xffffffff
    return x, hs | (vs << 1), st, FL, first, NL, inc, pal
def run(p, tbs):
    p = {**D, **p}; x, sy, st, FL, first, NL, inc, pal = gen(p); cfg, _ = cfg_for(p['std'], bstart=165); cfg |= 1 << 6
    hc = hc_for(pal) | (1 << 10) | ((1 << 15) if pal else 0); d = tempfile.mkdtemp(); res = []
    with open(d + '/i', 'wb') as f: np.array([cfg, hc, inc], np.uint32).tofile(f); np.stack([x, sy], 1).tofile(f)
    for tb in tbs:
        subprocess.run([tb, d + '/i', d + '/o'], check=True, cwd=HERE + '/../..'); q = np.fromfile(d + '/o', np.uint8).reshape(-1, 5)
        Y = q[:, 0].astype(np.float32); C = (q[:, 1].astype(np.float32) - 128) + 1j * (q[:, 2].astype(np.float32) - 128); hs = q[:, 3] & 1
        s = np.where((hs[:-1] == 1) & (hs[1:] == 0))[0] + 1
        T = (st[1] - st[0]) if 0 else (1 / 15625.0 if FL == 312 else 1 / 15734.264); act0, act1 = (10.5e-6 if pal else 9.4e-6), T - 1.5e-6
        sat = np.full((NL, 6), np.nan, complex); pos = np.full(NL, np.nan)
        for o in range(1, min(len(s) - 1, NL)):
            ln = o - 1; l = ln % FL                 # output line o shows input line o - 1
            if l < first or l >= FL - 1: continue
            for k in range(1, 7):
                c = act0 + (k + .5) * (act1 - act0) / 8; a = s[o] + int((c - 1.3e-6) * FS); sat[ln, k-1] = C[a:a+70].mean()
            e = []
            for i in (3, 5, 7):
                c = s[o] + int((act0 + i * (act1 - act0) / 8) * FS); g = np.convolve(Y[c-30:c+30], np.ones(6) / 6, 'valid'); lo, hi = g[:6].mean(), g[-6:].mean(); m = (lo + hi) / 2
                z = np.where((g[:-1] - m) * (g[1:] - m) <= 0)[0]; z = z[(z > 10) & (z < 45)]
                if len(z): j = z[0]; e.append(j + (m - g[j]) / (g[j+1] - g[j] + 1e-9))
            if len(e) == 3: pos[ln] = np.mean(e)
        F = np.arange(NL) // FL; Lk = np.arange(NL) % FL; use = F >= 1
        ref = np.nanmean(sat[use & (Lk > 120) & (Lk < 250)], 0); rel = np.nanmean(sat / ref, 1)
        top = rel[use & (Lk >= first + 1)].reshape(p['fields'] - 1, -1)[:, :40]; mid = rel[use & (Lk > 120) & (Lk < 250)]
        P = pos[use & (Lk >= first + 1) & (Lk < FL - 1)].reshape(p['fields'] - 1, -1) / 2; med = np.nanmedian(P)
        bottom = np.nanmean(P[:, -(p['nlines'] + 1):-1]) - med; body = P[:, 30:-(p['nlines'] + 3)]
        res.append(dict(grey=float((np.abs(top) < .4).sum(1).mean()), wrong=float((np.abs(top - 1) > .3).sum(1).mean()), worst=int((np.abs(top - 1) > .3).sum(1).max()), topnoise=float(np.nanstd(np.abs(top[:, :12]))),
             midwrong=float((np.abs(mid - 1) > .3).mean() * 100), bottom=float(bottom), jitter=float(np.nanstd(body)), big=float((np.abs(body - med) > .75).mean() * 100), topj=float(np.nanstd(P[:, :25]))))
        os.remove(d + '/o')
    subprocess.run(['rm', '-r', d]); return res
CASES = [
 ('steady phase', dict(angle=0)), ('random jump, line 12', dict(jline=12)), ('180 degree jump, line 12', dict(angle=180)), ('random jump, line 17', dict(jline=17)), ('random jump, line 20', dict(jline=20)),
 ('random jump, line 0', dict(jline=0)), ('phase pulled in over 6 lines', dict(jline=9, pull=6)), ('phase pulled in over 15 lines', dict(jline=9, pull=15)), ('jump, noisy chroma (12 deg)', dict(pnoise=12, noise=3)), ('steady, noisy chroma (12 deg)', dict(angle=0, pnoise=12, noise=3)),
 ('jump, dropouts 5% of the lines', dict(drop=.05, noise=2.5, pnoise=6)), ('steady, dropouts 5%', dict(angle=0, drop=.05, noise=2.5, pnoise=6)), ('steady, dropouts 20%', dict(angle=0, drop=.2, noise=3, pnoise=8)), ('jump, weak burst', dict(burst=.4, pnoise=8, noise=3)),
 ('slide 180 degrees over 6 lines', dict(angle=180, slide=6, jline=16, burst=.6)), ('slide 150 degrees over 8 lines', dict(angle=150, slide=8, jline=20, burst=.6)),
 ('NTSC: random jump', dict(std='ntsc', jline=10)), ('NTSC: steady phase', dict(std='ntsc', angle=0)), ('NTSC: colorstripe 4 lines', dict(std='ntsc', angle=0, stripe=4)), ('NTSC: colorstripe 2 lines, jump', dict(std='ntsc', jline=8, stripe=2)), ('PAL-60, jump', dict(std='pal60', jline=10)),
 ('sync 100 ns shorter, last 8', dict(angle=0, narrow=100)), ('sync 180 ns shorter', dict(angle=0, narrow=180)), ('sync 250 ns shorter', dict(angle=0, narrow=250)), ('NTSC: sync 180 ns shorter', dict(std='ntsc', angle=0, narrow=180)),
 ('unsteady sync edge 30 ns', dict(angle=0, lead=30)), ('unsteady sync edge 60 ns', dict(angle=0, lead=60)), ('unsteady sync edge 120 ns', dict(angle=0, lead=120)), ('unsteady 60 ns + sync 180 ns shorter', dict(angle=0, lead=60, narrow=180)),
 ('late edge 50 ns, first 40 lines', dict(angle=0, lbias=50, lbl=(20, 60))), ('late edge 100 ns, first 40 lines', dict(angle=0, lbias=100, lbl=(20, 60))), ('late edge 100 ns, last 10', dict(angle=0, lbias=100, lbl=(300, 311))), ('sync 180 ns shorter, dropouts 10%', dict(angle=0, narrow=180, drop=.1, noise=3)),
 ('damaged tape: all together', dict(lead=60, drop=.1, pnoise=12, noise=4, jit=60, drift=4000, narrow=180))]
if __name__ == '__main__':
    tbs = [build(x) for x in sys.argv[1:] if x[0] not in '@+']; EX = {x[1:].split('=')[0]: float(x.split('=')[1]) if '.' in x else int(x.split('=')[1]) for x in sys.argv[1:] if x[0] == '+'}; pat = [x[1:] for x in sys.argv[1:] if x.startswith('@')]
    print('for each version: top lines without colour / with a wrong colour (worst field) / % of mid field lines | last lines: shift (px) | jitter (px), lines out of place, jitter of the top')
    cs = [c for c in CASES if not pat or any(q in c[0] for q in pat)]
    with cf.ThreadPoolExecutor(2) as ex:
        for c, rs in zip(cs, ex.map(lambda c: run({**c[1], **EX}, tbs), cs)):
            print('%-40s' % c[0], '  ||  '.join('%4.1f /%5.1f (%2d) /%4.1f%% | %+.2f | %.3f %4.1f%% %.3f' % (r['grey'], r['wrong'], r['worst'], r['midwrong'], r['bottom'], r['jitter'], r['big'], r['topj']) for r in rs), flush=True)
