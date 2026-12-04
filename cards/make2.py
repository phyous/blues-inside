#!/usr/bin/env python3
"""Serious card set: figure, spectrogram, sleeve, product shot, score. Writes sN.html (1200x630 CSS px)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Serif:ital,wght@0,400;0,500;1,400'
         '&family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=block">')
def page(body, css=''):
    return ('<!doctype html><html><head><meta charset="utf-8">' + FONTS +
            '<style>html,body{margin:0;width:1200px;height:630px;overflow:hidden}*{box-sizing:border-box}' + css + '</style></head><body>' + body + '</body></html>')

# ---------- figure: the same eight bars, three times ----------
def figure():
    import score as S
    fig = json.load(open(os.path.join(HERE, 'figure.json')))
    top = [n for n in S.top_line(S.load('fur_Elise_WoO59.mid')) if n[0] < 12.5]
    rows = []
    for key, scale in (('vienna', 1.0), ('havana', 4 / 3), ('nola', 4 / 3)):
        w = fig[key]
        mel = {(round(b * scale, 2), p) for b, d, p, v, h in top}
        notes = [[b, d, p, 1 if (round(b, 2), p) in mel or (round(b + 0.01, 2), p) in mel or (round(b - 0.01, 2), p) in mel else 0] for b, d, p, h in w['notes']]
        rows.append(dict(notes=notes, perc=[b for b, n in w['perc']], span=w['span']))
    css = ('body{background:#fbfaf7}'
           '.lab{position:absolute;left:64px;width:150px;font:400 14px/1.2 "IBM Plex Mono",monospace;color:#6d6a63;letter-spacing:.02em}'
           '.cap{position:absolute;left:64px;bottom:40px;font:400 italic 19px/1.3 "IBM Plex Serif",Georgia,serif;color:#2b2925}'
           '.cap b{font-style:normal;font-weight:500}canvas{position:absolute;left:0;top:0;width:1200px;height:630px}')
    js = '''const R=%s;const c=document.getElementById('c'),x=c.getContext('2d');x.scale(2,2);
const X0=232,X1=1136,TOP=56,H=136,GAP=26,LO=33,HI=91;let labs='';const names=['as written','same notes','same notes'];
R.forEach((r,i)=>{const top=TOP+i*(H+GAP);labs+=`<div class="lab" style="top:${top+H/2-9}px">${names[i]}</div>`;
 x.fillStyle='#e9e6df';x.fillRect(X0,top+H+6,X1-X0,1);
 const span=r.span;const X=b=>X0+(b/span)*(X1-X0);const Y=p=>top+H-((p-LO)/(HI-LO))*H;
 r.perc.forEach(b=>{if(b<0||b>span)return;x.fillStyle='#b9b4aa';x.fillRect(X(b),top+H+2,1.3,8);});
 r.notes.filter(n=>!n[3]).forEach(n=>{if(n[0]<-0.01||n[0]>span)return;x.fillStyle='#c9c4ba';x.fillRect(X(n[0]),Y(n[2])-1.75,Math.max(2.5,(n[1]/span)*(X1-X0)-1.5),3.5);});
 r.notes.filter(n=>n[3]).forEach(n=>{if(n[0]<-0.01||n[0]>span)return;x.fillStyle='#16140f';x.fillRect(X(n[0]),Y(n[2])-3,Math.max(4,(n[1]/span)*(X1-X0)-2),6);});});
document.getElementById('labs').innerHTML=labs;''' % json.dumps(rows, separators=(',', ':'))
    body = ('<canvas id="c" width="2400" height="1260"></canvas><div id="labs"></div>'
            '<div class="cap"><b>Für Elise</b>, the first eight bars, three times. The melody, in black, never changes.</div><script>' + js + '</script>')
    return page(body, css)

# ---------- spectrogram across the first change ----------
def spectrogram():
    sp = json.load(open(os.path.join(HERE, 'spectro.json')))
    L, T, W, H = 64, 64, 1072, 470
    ticks = ''.join(f'<div class="tk" style="top:{T + v * H - 8:.0f}px">{ {"100": "100 Hz", "1000": "1 kHz", "5000": "5 kHz"}[k] }</div>' for k, v in sp['ticks'].items())
    sx = L + sp['seam_x'] * W
    def mmss(s): return f'{int(s // 60)}:{int(s % 60):02d}'
    css = ('body{background:#0d0d0e}'
           f'.im{{position:absolute;left:{L}px;top:{T}px;width:{W}px;height:{H}px;background:url(spectro.png) center/100% 100% no-repeat}}'
           f'.seam{{position:absolute;left:{sx:.0f}px;top:{T - 14}px;width:1.5px;height:{H + 14}px;background:#f2efe8}}'
           f'.st{{position:absolute;left:{sx + 8:.0f}px;top:{T - 22}px;font:500 13px "IBM Plex Mono",monospace;color:#f2efe8}}'
           '.tk{position:absolute;right:1146px;font:400 11px "IBM Plex Mono",monospace;color:#77746e;white-space:nowrap;text-align:right;width:80px}'
           f'.ax{{position:absolute;top:{T + H + 12}px;font:400 12px "IBM Plex Mono",monospace;color:#77746e}}'
           '.cap{position:absolute;left:64px;bottom:40px;font:400 italic 19px "IBM Plex Serif",Georgia,serif;color:#d9d5cc}.cap b{font-style:normal;font-weight:500;color:#f2efe8}')
    body = (f'<div class="im"></div><div class="seam"></div><div class="st">{mmss(sp["seam"])}</div>{ticks}'
            f'<div class="ax" style="left:{L}px">{mmss(sp["t0"])}</div><div class="ax" style="left:{L + W - 32}px">{mmss(sp["t1"])}</div>'
            '<div class="cap"><b>Für Elise</b>, at the moment it leaves home.</div>')
    return page(body, css)

# ---------- sleeve: the tracklist ----------
def sleeve():
    rows = [('Für Elise', 'Beethoven, 1810', 'elise-goes-south'), ('Moonlight Sonata', 'Beethoven, 1801', 'two-am'), ('Canon in D', 'Pachelbel, c. 1680', 'eight-chords'),
            ('Rondo alla Turca', 'Mozart, 1783', 'rent-party'), ('Symphony No. 5', 'Beethoven, 1808', 'four-notes')]
    def dur(slug):
        s = json.load(open(os.path.join(ROOT, 'out', f'{slug}.json')))['duration']; return f'{int(s // 60)}:{int(round(s % 60)):02d}'
    items = ''.join(f'<div class="r"><span class="n">{i + 1}</span><span class="t">{t}</span><span class="c">{c}</span><span class="d">{dur(sl)}</span></div>' for i, (t, c, sl) in enumerate(rows))
    css = ('body{background:#f1efea}'
           '.h{position:absolute;left:96px;top:78px;font:500 14px "IBM Plex Mono",monospace;letter-spacing:.24em;text-transform:uppercase;color:#1b1a17}'
           '.list{position:absolute;left:96px;right:96px;top:170px}'
           '.r{display:grid;grid-template-columns:48px 1fr 300px 70px;align-items:baseline;border-top:1px solid #d6d2c8;padding:15px 0 13px}'
           '.r:last-child{border-bottom:1px solid #d6d2c8}'
           '.n{font:400 14px "IBM Plex Mono",monospace;color:#8b877d}.t{font:400 36px/1 "EB Garamond",Georgia,serif;color:#1b1a17;letter-spacing:-.005em}'
           '.c{font:400 italic 19px "EB Garamond",Georgia,serif;color:#6d6a63}.d{font:400 14px "IBM Plex Mono",monospace;color:#8b877d;text-align:right}')
    body = f'<div class="h">The Blues Was Already There</div><div class="list">{items}</div>'
    return page(body, css)

# ---------- score (LilyPond) ----------
def score_card():
    css = ('body{background:#fbfaf7}.sc{position:absolute;left:64px;top:128px;width:1072px;height:auto}'
           '.cap{position:absolute;left:64px;bottom:40px;font:400 italic 19px "IBM Plex Serif",Georgia,serif;color:#2b2925}.cap b{font-style:normal;font-weight:500}')
    return page('<img class="sc" src="score-crop.png"><div class="cap"><b>Für Elise</b>, as written, then the same right hand over a different left.</div>', css)

if __name__ == '__main__':
    for k in sys.argv[1:]:
        html = {'figure': figure, 'spectro': spectrogram, 'sleeve': sleeve, 'score': score_card}[k]()
        open(os.path.join(HERE, f's-{k}.html'), 'w', encoding='utf-8').write(html); print('wrote', f's-{k}.html')
