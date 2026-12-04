#!/usr/bin/env python3
"""Write the five OG/Twitter card pages (1200x630 CSS px). Cards 1-3 are drawn from the real song data; 4-5 use Codex backgrounds."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'out')
SONGS = [('elise-goes-south', 'Für Elise'), ('two-am', 'Moonlight Sonata'), ('eight-chords', 'Canon in D'), ('rent-party', 'Alla Turca'), ('four-notes', "Beethoven's Fifth")]
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,300..900,0..100,0..1;1,9..144,300..900,0..100,0..1'
         '&family=Bricolage+Grotesque:opsz,wght@12..96,300..800&family=JetBrains+Mono:wght@400;600&display=block">')
def page(body, css=''):
    return ('<!doctype html><html><head><meta charset="utf-8">' + FONTS +
            '<style>html,body{margin:0;width:1200px;height:630px;overflow:hidden}*{box-sizing:border-box}' + css + '</style></head><body>' + body + '</body></html>')
data = []
for slug, name in SONGS:
    j = json.load(open(f'{OUT}/{slug}.json'))
    data.append(dict(name=name, dur=j['duration'], notes=j['notes'], markers=j['markers']))

# ---------- 1. Five x-rays: every note of every track, coloured by where the song is ----------
def card1():
    css = ('body{background:#0b0a0f}'
           '.t{position:absolute;left:64px;top:44px;font-family:Fraunces,Georgia,serif;font-weight:600;font-size:64px;line-height:1;color:#f6ead2;letter-spacing:-.018em;'
           'font-variation-settings:"opsz" 144,"SOFT" 100,"WONK" 1}'
           '.lab{position:absolute;left:64px;width:190px;font-family:"Bricolage Grotesque",Arial,sans-serif;font-size:18px;font-weight:500;color:#cbbfa8;letter-spacing:.01em}'
           'canvas{position:absolute;left:0;top:0;width:1200px;height:630px}')
    js = '''const D=%s;const c=document.getElementById('c'),x=c.getContext('2d');x.scale(2,2);
const X0=268,X1=1140,TOP=170,H=70,GAP=18;let labs='';
D.forEach((s,i)=>{const top=TOP+i*(H+GAP);labs+=`<div class="lab" style="top:${top+H/2-12}px">${s.name}</div>`;
 const ps=s.notes.map(n=>n[2]);const lo=Math.min(...ps),hi=Math.max(...ps);
 const tintAt=t=>{let col=null;for(const m of s.markers){if(m.t<=t+0.05&&m.tint)col=m.tint;}return col||s.markers.find(m=>m.tint).tint;};
 x.globalAlpha=.05;x.fillStyle='#fff';x.fillRect(X0,top,X1-X0,H);
 s.markers.forEach((m,k)=>{if(m.label==='…'||k===0)return;const sx=X0+m.t/s.dur*(X1-X0);x.globalAlpha=.22;x.fillStyle='#fff';x.fillRect(Math.round(sx),top-5,1,H+10);});
 x.globalCompositeOperation='lighter';
 s.notes.forEach(n=>{const nx=X0+n[0]/s.dur*(X1-X0),w=Math.max(1.4,n[1]/s.dur*(X1-X0)),ny=top+H-5-(n[2]-lo)/Math.max(1,hi-lo)*(H-10);const col=tintAt(n[0]);
  x.globalAlpha=n[3]===0?.95:n[3]===1?.55:.5;x.shadowColor=col;x.shadowBlur=7;x.fillStyle=col;x.fillRect(nx,ny-1.2,w,2.4);});
 x.globalCompositeOperation='source-over';x.shadowBlur=0;});
document.getElementById('labs').innerHTML=labs;''' % json.dumps(data, separators=(',', ':'))
    body = '<canvas id="c" width="2400" height="1260"></canvas><div class="t">The Blues Was Already There</div><div id="labs"></div><script>' + js + '</script>'
    return page(body, css)

# ---------- 2. Transit map: every line leaves home and comes back ----------
def card2():
    W0, W1, UP = 330, 1128, 30
    cols = ['#e3262f', '#1f5fd6', '#00a05a', '#f29100', '#8e3bb0']
    paths, dots, labels = [], [], []
    for i, s in enumerate(data):
        y = 206 + i * 86
        stops = [m for m in s['markers'] if m['label'] != '…']
        xs = [W0 + m['t'] / s['dur'] * (W1 - W0) for m in stops]
        a, b2 = max(xs[1], W0 + 90), xs[-1]
        d = f'M{W0},{y} L{a - UP:.1f},{y} L{a:.1f},{y - UP} L{b2:.1f},{y - UP} L{b2 + UP:.1f},{y} L{W1},{y}'
        paths.append(f'<path d="{d}" fill="none" stroke="{cols[i]}" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>')
        pts = [(W0, y), (a, y - UP)] + [(xx, y - UP) for xx in xs[2:-1]] + [(b2 + UP, y), (W1, y)]
        for k, (px, py) in enumerate(pts):
            big = k in (0, len(pts) - 1)
            dots.append(f'<circle cx="{px:.1f}" cy="{py}" r="{11 if big else 9}" fill="#fff" stroke="#151515" stroke-width="{5 if big else 4}"/>')
        labels.append(f'<div class="lab" style="top:{y - 15}px">{s["name"]}</div>')
    css = ('body{background:#f5f4ef}'
           '.t{position:absolute;left:64px;top:52px;font-family:"Bricolage Grotesque",Arial,sans-serif;font-weight:800;font-size:58px;line-height:1;color:#151515;letter-spacing:-.025em}'
           '.lab{position:absolute;left:64px;width:250px;font-family:"Bricolage Grotesque",Arial,sans-serif;font-size:24px;font-weight:700;color:#151515;letter-spacing:-.01em}'
           'svg{position:absolute;left:0;top:0}')
    body = ('<svg width="1200" height="630" viewBox="0 0 1200 630">' + ''.join(paths) + ''.join(dots) + '</svg>'
            '<div class="t">The Blues Was Already There</div>' + ''.join(labels))
    return page(body, css)

# ---------- 3. Cobalt poster ----------
def card3():
    motif = [76, 75, 76, 75, 76, 71, 74, 72, 69]          # E D# E D# E B D C A: the first bar of Für Elise
    bars = ''.join(f'<rect x="{i * 58}" y="{(77 - p) * 13}" width="{46 if i < 8 else 104}" height="13" rx="6.5" fill="#fff1d6" opacity="{0.55 + 0.05 * i:.2f}"/>' for i, p in enumerate(motif))
    css = ('body{background:#1638f0}'
           '.a{position:absolute;left:62px;top:92px;font-family:Fraunces,Georgia,serif;font-style:italic;font-weight:600;font-size:176px;line-height:.88;color:#fff1d6;letter-spacing:-.03em;'
           'font-variation-settings:"opsz" 144,"SOFT" 100,"WONK" 1}'
           '.b{position:absolute;left:66px;top:282px;font-family:Fraunces,Georgia,serif;font-weight:500;font-size:104px;line-height:1;color:#fff1d6;letter-spacing:-.025em;'
           'font-variation-settings:"opsz" 144,"SOFT" 60}'
           'svg{position:absolute;right:70px;bottom:64px}')
    body = f'<div class="a">The Blues</div><div class="b">was already there.</div><svg width="570" height="118" viewBox="0 0 570 118">{bars}</svg>'
    return page(body, css)

# ---------- 4. X-ray piano (Codex) ----------
def card4(img):
    css = (f'body{{background:#000 url("{img}") center/cover no-repeat}}'
           '.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.82) 0%,rgba(0,0,0,.55) 38%,rgba(0,0,0,0) 62%)}'
           '.t{position:absolute;left:64px;top:50%;transform:translateY(-50%);font-family:Fraunces,Georgia,serif;font-style:italic;font-weight:600;font-size:88px;line-height:.98;color:#f3f8ff;'
           'letter-spacing:-.025em;font-variation-settings:"opsz" 144,"SOFT" 100,"WONK" 1;text-shadow:0 2px 30px rgba(0,0,0,.6);width:560px}')
    return page('<div class="shade"></div><div class="t">You can x-ray a melody.</div>', css)

# ---------- 5. Beethoven at the club (Codex) ----------
def card5(img):
    css = (f'body{{background:#000 url("{img}") center/cover no-repeat}}'
           '.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,4,8,.85) 0%,rgba(6,4,8,.55) 40%,rgba(6,4,8,0) 66%)}'
           '.t{position:absolute;left:64px;bottom:64px;font-family:Fraunces,Georgia,serif;font-weight:600;font-size:80px;line-height:.95;color:#fff1d6;letter-spacing:-.025em;'
           'font-variation-settings:"opsz" 144,"SOFT" 100,"WONK" 1;text-shadow:0 2px 24px rgba(0,0,0,.55);width:600px}')
    return page('<div class="shade"></div><div class="t">The Blues Was Already There</div>', css)

if __name__ == '__main__':
    which = sys.argv[1:] or ['1', '2', '3']
    for k in which:
        if k == '1': html = card1()
        elif k == '2': html = card2()
        elif k == '3': html = card3()
        elif k.startswith('4:'): html = card4(k[2:]); k = '4'
        elif k.startswith('5:'): html = card5(k[2:]); k = '5'
        open(os.path.join(HERE, f'card{k}.html'), 'w', encoding='utf-8').write(html); print('wrote', f'card{k}.html')
