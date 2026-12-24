#!/usr/bin/env python3
"""VHS firmware: exact CEA output timing, input with the VHS model of tb_lb.v
(line jitter, drift, head switch, frame start jitter, speed errors, splices),
525 and 625 lines, Archive (Line1x) and View (Line2x).
    runvhs.py [regexp] [extra plusargs]      (TB=<other tblb> to compare)"""
import sys, os, re, subprocess, bisect, tempfile, concurrent.futures as cf
here = os.path.dirname(os.path.abspath(__file__))
TB = os.environ.get('TB', here + '/obj_dir/tblb')
P576 = "+LINES=625 +VTOT=625 +VACT=288 +VBP=19 +IVBP=19 +IVACT=288 +HSL=126 +HBP=138 +IHSL=126 +IHBP=138"
L2N = "+VTOT=525 +VACT=480 +VSL=6 +VBP=30 +ILACE=0 +YRPT=1 +VSTART=523 +HACT=720 +HSL=62 +HBP=60 +IHSKIP=1 +IHSL=62 +IHBP=57 +IHACT=720"
L2P = "+LINES=625 +VTOT=625 +VACT=576 +VSL=5 +VBP=39 +ILACE=0 +YRPT=1 +VSTART=623 +HACT=720 +HSL=64 +HBP=68 +IHSKIP=1 +IHSL=63 +IHBP=69 +IHACT=720 +IVBP=19 +IVACT=288"
OUT = {'480i': (1716, 0, 1716, ''), '576i': (1728, 0, 1728, P576), '480p': (1716, 1, 858, L2N), '576p': (1728, 1, 864, L2P)}
V = '+VJ=8 +VA=150 +VP=200 +VHS=150 +VHSL=6'
SC = [('steady', '+JIT=0'), ('jitter', '+JIT=50'), ('+100ppm', '+JIT=50 +PPM=100'), ('-100ppm', '+JIT=50 +PPM=-100'),
      ('+300ppm', '+JIT=50 +PPM=300'), ('-300ppm', '+JIT=50 +PPM=-300'), ('wow', '+JIT=30 +WOW=200 +WOWP=30'),
      ('jump+500', '+JIT=30 +SPF=20 +SPC=500'), ('jump-500', '+JIT=30 +SPF=20 +SPC=-500'), ('jump+800', '+JIT=0 +SPF=20 +SPC=800'),
      ('splice', '+JIT=30 +SPF=20 +SPC=-270000')]
def run(o, sc, extra):
    lp, rpt, h, a = OUT[o]
    args = (a + ' ' + V + ' ' + sc[1]).split() + extra
    ppm = [int(x[5:]) for x in args if x.startswith('+PPM=')]; args = [x for x in args if not x.startswith('+PPM=')]
    if not any(x.startswith('+NF=') for x in args): args.append('+NF=45')
    d = tempfile.mkdtemp()
    subprocess.run([TB] + args + ['+LP=%d' % round(lp*256*(1 + (ppm[-1] if ppm else 0)*1e-6)), '+HTOT=%d' % h], cwd=d, stdout=subprocess.DEVNULL, check=True)
    lb = subprocess.run(['python3', here + '/anlb.py', str(rpt)], cwd=d, capture_output=True, text=True).stdout.strip().split('\n')[-1]
    S = {k: [] for k in 'HVDRFE'}
    for l in open(d + '/sc_out.txt'):
        k, t = l.split(); S[k].append(int(t))
    subprocess.run(['rm', '-r', d])
    R = S['R']; t0 = R[0] if R else 0
    H = [x for x in S['H'] if x > t0 + 3*h]; W = [x for x in S['V'] if x > t0 + 3*h]
    ll = [b-a for a, b in zip(H, H[1:])]; fl = sorted(set(b-a for a, b in zip(W, W[1:])))
    bad = int(re.search(r'bad lines (\d+)', lb).group(1))
    e = S['E'][6:]
    return '%-5s %-9s resyncs %d | bad lines %d | lines not %d: %d (%d..%d) | fields %d..%d%s | %s' % (o, sc[0], len(R), bad, h, sum(x != h for x in ll), min(ll), max(ll),
        fl[0], fl[-1], (' | err %d..%d = clock %+.0f..%+.0fppm' % (min(e), max(e), min(e)*.6104, max(e)*.6104)) if e else '', re.sub('.*data', 'data', lb))
if __name__ == '__main__':
    pat = sys.argv[1] if len(sys.argv) > 1 else '.'
    jobs = [(o, s) for s in SC for o in OUT if re.search(pat, o + ' ' + s[0])]
    with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
        for r in ex.map(lambda j: run(j[0], j[1], sys.argv[2:]), jobs): print(r, flush=True)
