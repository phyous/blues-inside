#!/usr/bin/env python3
"""'Just the bars' card variations: every note of the five tracks, coloured by where each song is. Writes b-N.html."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'out')
SLUGS = ['elise-goes-south', 'two-am', 'eight-chords', 'rent-party', 'four-notes']
data = []
for slug in SLUGS:
    j = json.load(open(f'{OUT}/{slug}.json'))
    data.append(dict(dur=j['duration'], notes=j['notes'], markers=j['markers']))
JS = r'''
const D=__D__, O=__O__;
const c=document.getElementById('c'),x=c.getContext('2d');x.scale(2,2);
const stopsOf=s=>s.markers.filter(m=>m.label!=='…');
const tintAt=(s,t)=>{let col=null;for(const m of s.markers){if(m.t<=t+0.05&&m.tint)col=m.tint;}return col||s.markers.find(m=>m.tint).tint;};
function hsl(hex){let r=parseInt(hex.slice(1,3),16)/255,g=parseInt(hex.slice(3,5),16)/255,b=parseInt(hex.slice(5,7),16)/255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b);let h=0,s=0,l=(mx+mn)/2;
 if(mx!==mn){const d=mx-mn;s=l>.5?d/(2-mx-mn):d/(mx+mn);h=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;h/=6;}return [h*360,s*100,l*100];}
const ink=hex=>{const [h,s]=hsl(hex);return `hsl(${h.toFixed(0)} ${Math.min(85,s*1.15+10).toFixed(0)}% ${O.inkL||36}%)`;};
// aligned: warp each song so its stops land in shared columns (column widths = average section share)
const segs=D.map(s=>{const st=stopsOf(s).map(m=>m.t);return [0,st[1],st[2],st[3],s.dur];});
const avg=[0,1,2,3,4].map(k=>segs.reduce((a,v)=>a+v[k]/v[4],0)/segs.length);avg[0]=0;avg[4]=1;
const lin=(t,xs,ys)=>{for(let i=1;i<xs.length;i++){if(t<=xs[i]){const u=(t-xs[i-1])/Math.max(1e-6,xs[i]-xs[i-1]);return ys[i-1]+u*(ys[i]-ys[i-1]);}}return ys[ys.length-1];};
const xmapOf=(s,i)=>O.aligned?(t=>lin(t,segs[i],avg)):(O.win?(t=>(t-O.win[0])/(O.win[1]-O.win[0])):(t=>t/s.dur));
x.fillStyle=O.bg;x.fillRect(0,0,1200,630);
const rows=O.only!=null?[O.only]:[0,1,2,3,4];
rows.forEach((i,r)=>{const s=D[i];const top=O.top+r*(O.H+O.gap),H=O.H,X0=O.x0,X1=O.x1,xm=xmapOf(s,i);
 let notes=s.notes;if(O.win)notes=notes.filter(n=>n[0]+n[1]>=O.win[0]&&n[0]<=O.win[1]);
 const ps=notes.map(n=>n[2]);const lo=Math.min(...ps),hi=Math.max(...ps);
 if(O.lane){x.globalAlpha=O.lane;x.fillStyle=O.laneColor||'#fff';x.fillRect(X0,top,X1-X0,H);}
 if(O.seams&&!O.aligned){stopsOf(s).forEach((m,k)=>{if(k===0)return;const sx=X0+xm(m.t)*(X1-X0);if(sx<X0||sx>X1)return;x.globalAlpha=O.seams;x.fillStyle=O.seamColor||'#fff';x.fillRect(Math.round(sx),top-5,1,H+10);});}
 x.globalCompositeOperation=O.comp||'lighter';
 notes.forEach(n=>{const u0=xm(n[0]),u1=xm(n[0]+n[1]);const nx=X0+u0*(X1-X0),w=Math.max(O.minW||1.4,(u1-u0)*(X1-X0)-(O.trim||0));
  const ny=top+H-O.pad-(n[2]-lo)/Math.max(1,hi-lo)*(H-2*O.pad);let col=tintAt(s,n[0]);if(O.cols){const st=stopsOf(s);let k=0;st.forEach((m,j)=>{if(m.t<=n[0]+0.05)k=j;});col=O.cols[k];}else if(O.ink)col=ink(col);
  x.globalAlpha=n[3]===0?O.aRH:n[3]===1?O.aLH:O.aBS;x.shadowColor=col;x.shadowBlur=O.glow;x.fillStyle=col;
  if(O.round){x.beginPath();x.roundRect(nx,ny-O.th/2,w,O.th,O.th/2);x.fill();}else x.fillRect(nx,ny-O.th/2,w,O.th);});
 x.globalCompositeOperation='source-over';x.shadowBlur=0;});
if(O.aligned&&O.seams){[1,2,3].forEach(k=>{const sx=O.x0+avg[k]*(O.x1-O.x0);x.globalAlpha=O.seams;x.fillStyle=O.seamColor||'#fff';x.fillRect(Math.round(sx),O.top-8,1,rows.length*(O.H+O.gap)-O.gap+16);});}
'''
BASE = dict(bg='#0b0a0f', x0=64, x1=1136, top=39, H=96, gap=18, pad=7, th=2.6, glow=7, aRH=.95, aLH=.55, aBS=.5, lane=.05, seams=.22)
A = dict(BASE, aligned=True, lane=0, seams=.25)
V = {
 1: dict(A, cols=['#efe6d2', '#ff9a3c', '#4f9dff', '#efe6d2']),
 2: dict(A, cols=['#f2f2f2', '#ff4fa3', '#33d6e0', '#f2f2f2']),
 3: dict(A, cols=['#8c8a94', '#ffd23f', '#ff5a3c', '#8c8a94'], glow=0, comp='source-over', th=3),
 4: dict(A, bg='#f3f0e8', comp='source-over', glow=0, cols=['#1b1a17', '#e2431e', '#1f4fd8', '#1b1a17'], seamColor='#000', seams=.2, th=3),
 5: dict(A, x0=0, x1=1200, top=0, H=126, gap=0, pad=10, th=3.2, glow=8, seams=0, cols=['#efe6d2', '#ff9a3c', '#4f9dff', '#efe6d2']),
}
for n, o in V.items():
    js = JS.replace('__D__', json.dumps(data, separators=(',', ':'))).replace('__O__', json.dumps(o))
    html = ('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:' + o['bg'] + '}'
            'canvas{position:absolute;left:0;top:0;width:1200px;height:630px}</style></head><body><canvas id="c" width="2400" height="1260"></canvas><script>' + js + '</script></body></html>')
    open(os.path.join(HERE, f'b-{n}.html'), 'w', encoding='utf-8').write(html)
print('wrote b-1..b-%d' % len(V))
