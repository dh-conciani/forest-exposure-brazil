import json
b=json.load(open('/tmp/ga5/biomes.json')); H=b['H']
s=open('/tmp/ga5/ga_v33.html').read()
for a,b_ in [('map_edge.png','st0.png'),('map_patch.png','st1.png'),('map_isol.png','st2.png'),('map_fire.png','st3.png')]: s=s.replace(a,b_)
# --- shrink top section
s=s.replace('.box{top:84px;height:148px;','.box{top:76px;height:112px;')
s=s.replace('.cell{top:88px;width:190px;','.cell{top:79px;width:190px;')
s=s.replace('.cell img{height:94px;','.cell img{height:66px;')
s=s.replace('.cell .n{font-size:14.5px;font-weight:700;margin-top:7px}','.cell .n{font-size:13.5px;font-weight:700;margin-top:4px}')
s=s.replace('<div class="abs sec" style="top:56px">','<div class="abs sec" style="top:51px">')
s=s.replace('<div class="abs sec" style="top:251px">','<div class="abs sec" style="top:198px">')
# --- remove old highlights + band
i=s.index('<svg class="abs" style="left:0;top:0"'); j=s.index('</body>')
MAPH=252; sc=MAPH/H; MW=1000*sc; tx=414; ty=144
A={'Amazon':(250,250),'Pantanal':(385,520),'Pampa':(440,800),'Caatinga':(790,300),'Cerrado':(590,480),'Atlantic Forest':(720,540)}
P={k:(tx+sc*x,ty+sc*y) for k,(x,y) in A.items()}
E,PA,IS,FI,FR='var(--edge)','var(--patch)','var(--isol)','var(--fire)','var(--hd)'
CW=226; CWL=200; LX=tx-24-CWL; RX=tx+MW+24
SCL={'Edge':100,'Small patches':25,'Isolation':15,'Fire':40}
def bar(lab,c,lo,hi,ghost=None):
    W=70;k=W/SCL[lab]
    single=(lo==0)
    lt='' if single else f'<rect x="0" y="1.5" width="{hi*k:.1f}" height="7" fill="{c}" fill-opacity="0.28"/>'
    sv=hi if single else lo
    return (f'<svg width="{W}" height="10" style="flex-shrink:0;margin:0 5px;overflow:visible"><rect x="0" y="1.5" width="{W}" height="7" fill="#efefef"/>{lt}'
            f'<rect x="0" y="1.5" width="{max(sv*k,1.2):.1f}" height="7" fill="{c}"/></svg>')
def R(c,lab,lo,hi,txt,ghost=None): return ('BAR',c,lab,bar(lab,c,lo,hi,ghost),txt)
cards=[
 ('Amazon','largest burned area','L',36,[('EV',FI,'','21 Mha burned at least once'),('CMP','63% of all burned forest in Brazil')]),
 ('Pantanal','highest share burned','L',150,[('EV',FI,'','34% burned at least once'),('CMP','Brazil: 8%')]),
 ('Pampa','highly exposed to edges','L',258,[('EV',E,'','23–92% <span style="font-size:11px;font-weight:400">of forest in edge area, 2024</span>'),('RANGE',[('Pampa',22.8,92.1,'#962b30'),('Brazil',5.2,31.7,'#8a8a8a')],'',('≤30 m','≤1 km'))]),
 ('Caatinga','edge area rising','R',36,[('EV',E,'','+2 to +13 pp <span style="font-size:11px;font-weight:400">in edge area since 1986</span>'),('RANGE',[('2024',5.0,57.3,'#962b30'),('1986',3.2,44.3,'#c99a9c')],'',('≤30 m','≤1 km'))]),
 ('Cerrado','rapidly fragmenting','R',158,[('EV','#2e6b4f','','+273k <span style="font-size:11px;font-weight:400">fragments since 1986 (+64%)</span>'),('CMP','mean forest per fragment halved (116 → 55 ha)')]),
 ('Atlantic Forest','most fragmented','R',256,[('MRANGE',[('Edge',28.5,94.0,'#962b30','28–94%',5.2,31.7,'≤30 m','≤1 km'),('Small patches',4.8,21.5,'#2a2a2a','5–21%',0.7,3.4,'≤5 ha','≤100 ha'),('Isolation',5.8,14.6,'#5a2ca0','6–15%',0.6,2.1,'≥10 km','≥0.5 km')]),('CMP','2024 · highest of all biomes on all three')]),
]
HC={'Amazon':('#9f4a2b','#f6e1d6'),'Pantanal':('#9f4a2b','#f6e1d6'),'Pampa':('#962b30','#f3dcdd'),'Caatinga':('#962b30','#f3dcdd'),'Cerrado':('#2a2a2a','#e6e6e6'),'Atlantic Forest':('#2c5a70','#dde9ef')}
h='';lines=''
for name,sub,side,top,rows in cards:
    x=(LX-44 if name=='Pantanal' else LX) if side=='L' else (RX+30 if name=='Cerrado' else RX)
    al='right' if side=='L' else 'left'
    rr=''
    for r in rows:
        if r[0]=='EV':
            _,c,lab,big=r
            rr+=(f'<div class="el" style="color:{c}">{lab}</div>' if lab else '')+f'<div class="eb" style="color:{c}">{big}</div>'
        elif r[0]=='EV3':
            _,c,lab,big=r
            rr+=f'<div class="e3"><span class="el" style="color:{c}">{lab}</span> <span class="eb" style="color:{c}">{big}</span></div>'
        elif r[0]=='MRANGE':
            W=200; X0=64; L=100; g=''
            px=lambda v: X0+L*v/100
            for k,(lab,lo,hi,c,txt,blo,bhi,tl,th) in enumerate(r[1]):
                y=14+k*20
                g+=(f'<text x="{px(lo)+1:.1f}" y="{y-8}" text-anchor="end" font-size="7" fill="{c}">{tl}</text>'
                    f'<text x="{px(hi)-1:.1f}" y="{y-8}" text-anchor="start" font-size="7" fill="{c}">{th}</text>')
                g+=(f'<text x="{X0-5}" y="{y+3}" text-anchor="end" font-size="8.5" font-weight="700" fill="{c}">{lab}</text>'
                    f'<line x1="{X0}" x2="{X0+L}" y1="{y}" y2="{y}" stroke="#e6e6e6" stroke-width="1"/>'
                    f'<line x1="{px(lo):.1f}" x2="{px(hi):.1f}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="1.6"/><line x1="{px(lo):.1f}" x2="{px(lo):.1f}" y1="{y-4.5}" y2="{y+4.5}" stroke="{c}" stroke-width="1.8"/><line x1="{px(hi):.1f}" x2="{px(hi):.1f}" y1="{y-4.5}" y2="{y+4.5}" stroke="{c}" stroke-width="1.8"/>'
                    f'<text x="{X0+L+7}" y="{y+4}" font-size="10.5" font-weight="700" fill="{c}">{txt}</text>')
            ya=14+len(r[1])*20-12
            g+=f'<line x1="{X0}" x2="{X0+L}" y1="{ya}" y2="{ya}" stroke="#999" stroke-width="0.6"/>'
            g+=''.join(f'<line x1="{px(t):.1f}" x2="{px(t):.1f}" y1="{ya}" y2="{ya+2.5}" stroke="#999" stroke-width="0.6"/><text x="{px(t):.1f}" y="{ya+10}" text-anchor="middle" font-size="7.5" fill="#777">{t}{"%" if t==100 else ""}</text>' for t in (0,50,100))
            rr+=f'<svg width="{W}" height="{ya+13}" style="display:block;overflow:visible;margin-top:3px">{g}</svg>'
        elif r[0]=='SHIFT':
            _,a0,b0,a1,b1,c,cl=r
            W=180; X0=4; L=W-X0-30; y=12; g=''
            px=lambda v: X0+L*v/100
            g+=f'<line x1="{X0}" x2="{X0+L}" y1="{y}" y2="{y}" stroke="#eee" stroke-width="9"/>'
            g+=f'<line x1="{px(a0):.1f}" x2="{px(b0):.1f}" y1="{y}" y2="{y}" stroke="{cl}" stroke-width="9"/>'
            g+=f'<line x1="{px(a1):.1f}" x2="{px(b1):.1f}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="3.5"/>'
            g+=f'<path d="M{px(b0):.1f},{y-6} L{px(b1)-2:.1f},{y-6}" stroke="{c}" stroke-width="0.9" marker-end="url(#ah)"/><text x="{(px(b0)+px(b1))/2:.1f}" y="{y-11}" text-anchor="middle" font-size="7.5" fill="{c}" font-weight="700">+13 pp</text>'
            g+=f'<defs><marker id="ah" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5z" fill="{c}"/></marker></defs>'
            ya=y+7
            g+=f'<line x1="{X0}" x2="{X0+L}" y1="{ya}" y2="{ya}" stroke="#999" stroke-width="0.6"/>'
            g+=''.join(f'<line x1="{px(t):.1f}" x2="{px(t):.1f}" y1="{ya}" y2="{ya+2.5}" stroke="#999" stroke-width="0.6"/><text x="{px(t):.1f}" y="{ya+10}" text-anchor="middle" font-size="7.5" fill="#777">{t}{"%" if t==100 else ""}</text>' for t in (0,50,100))
            g+=(f'<rect x="{X0+L+8}" y="{y-8}" width="10" height="6" fill="{cl}"/><text x="{X0+L+21}" y="{y-3}" font-size="7.5" fill="#777">1986</text>'
                f'<rect x="{X0+L+8}" y="{y+2}" width="10" height="3" fill="{c}"/><text x="{X0+L+21}" y="{y+6}" font-size="7.5" fill="#777">2024</text>')
            rr+=f'<svg width="{W+20}" height="{ya+13}" style="display:block;overflow:visible;margin-top:2px">{g}</svg>'
        elif r[0]=='RANGE':
            W=150; X0=38; L=W-X0-6; g=''
            TOP=9 if len(r)>3 else 0
            for k,(lab,lo,hi,c) in enumerate(r[1]):
                y=5+TOP+k*11
                if k==0 and TOP:
                    for v,t_,anc in ((lo,r[3][0],'middle'),(hi,r[3][1],'middle')):
                        g+=f'<text x="{X0+L*v/100:.1f}" y="{y-8}" text-anchor="{anc}" font-size="7.2" fill="{c}">{t_}</text>'
                g+=(f'<text x="{X0-5}" y="{y+3}" text-anchor="end" font-size="8.5" fill="{c}" font-weight="700">{lab}</text>'
                    f'<line x1="{X0}" x2="{X0+L}" y1="{y}" y2="{y}" stroke="#e6e6e6" stroke-width="1"/>'
                    f'<line x1="{X0+L*lo/100:.1f}" x2="{X0+L*hi/100:.1f}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="1.6"/>'
                    f'<line x1="{X0+L*lo/100:.1f}" x2="{X0+L*lo/100:.1f}" y1="{y-4.5}" y2="{y+4.5}" stroke="{c}" stroke-width="1.8"/><line x1="{X0+L*hi/100:.1f}" x2="{X0+L*hi/100:.1f}" y1="{y-4.5}" y2="{y+4.5}" stroke="{c}" stroke-width="1.8"/>')
            ya=5+TOP+len(r[1])*11-3
            g+=''.join(f'<line x1="{X0+L*t/100:.1f}" x2="{X0+L*t/100:.1f}" y1="{ya}" y2="{ya+2.5}" stroke="#999" stroke-width="0.6"/><text x="{X0+L*t/100:.1f}" y="{ya+10}" text-anchor="middle" font-size="7.5" fill="#777">{t}{"%" if t==100 else ""}</text>' for t in (0,50,100))
            g+=f'<line x1="{X0}" x2="{X0+L}" y1="{ya}" y2="{ya}" stroke="#999" stroke-width="0.6"/>'
            g+=f'<text x="{X0-5}" y="{ya+10}" text-anchor="end" font-size="7.5" fill="#777">{r[2]}</text>'
            mar='margin-left:auto' if side=='L' else ''
            rr+=f'<svg width="{W}" height="{ya+13}" style="display:block;overflow:visible;margin-top:3px;{mar}">{g}</svg>'
        else:
            rr+=f'<div class="ec">{r[1]}</div>'

    h+=f'<div class="abs card" style="left:{x:.1f}px;top:{top}px;width:{CWL if side=="L" else CW}px;text-align:{al};transform:scale(1.1);transform-origin:{"right" if side=="L" else "left"} top"><div class="cn">{name}</div><div style="display:inline-block;font-size:11px;font-weight:700;color:#1e1e1e;background:#e9e9e9;border-radius:3px;padding:1px 7px;line-height:15px;margin:2px 0 3px">{sub}</div>{rr}</div>\n'
    ax,ay=P[name]; ex=x+CWL+3 if side=='L' else x-3; ey=top+12
    mid=f'{ex+(7 if side=="L" else -7):.1f},{ey}'
    lines+=f'<polyline points="{ex:.1f},{ey} {mid} {ax:.1f},{ay:.1f}" fill="none" stroke="#333" stroke-width="0.8"/><circle cx="{ax:.1f}" cy="{ay:.1f}" r="2.4" fill="#111" stroke="#fff" stroke-width="0.8"/>'
base=''.join(f'<path d="{d}" fill="#f2f1ed"/>' for d in b['paths'].values())
outl=''.join(f'<path d="{d}" fill="none" stroke="#4a4a4a" stroke-width="1.3" stroke-opacity="0.85"/>' for d in b['paths'].values())
svg=(f'<svg class="abs" style="left:0;top:0" width="820" height="546" viewBox="0 0 820 546"><g transform="translate({tx:.2f},{ty}) scale({sc:.5f})">{base}'
     f'<image href="forestbase.png" x="0" y="0" width="1000" height="{H:.1f}" preserveAspectRatio="none"/><image href="fraggrid2.png" x="0" y="0" width="1000" height="{H:.1f}" preserveAspectRatio="none"/>{outl}</g>{lines}</svg>')
cap=''
# Brazil / fragmentation card with legend
LC=['#3b6ea8','#9cbad8','#b9d0a8','#fde0a2','#f6a04d','#d7301f','#7f0000']
TK=['−20','−5','+5','+20','+50','+100']
sw='<div style="display:flex;justify-content:flex-end"><div style="position:relative;width:210px;height:22px">'
sw+=''.join(f'<div style="position:absolute;left:{i*30}px;top:0;width:30px;height:8px;background:{c};outline:0.4px solid #bbb"></div>' for i,c in enumerate(LC))
sw+=''.join(f'<div style="position:absolute;left:{(i+1)*30-15}px;width:30px;top:10px;text-align:center;font-size:8px;color:#555">{t}</div>' for i,t in enumerate(TK))
sw+='</div></div>'
sw2=''.join(f'<div style="width:28px;height:9px;background:{c};outline:0.4px solid #bbb"></div>' for c in LC)
tk2=''.join(f'<div style="position:absolute;left:{(i+1)*28-14}px;width:28px;text-align:center">{t}</div>' for i,t in enumerate(TK))
sw3=''.join(f'<div style="width:16px;height:7px;background:{c};outline:0.3px solid #bbb"></div>' for c in LC)
tk3=''.join(f'<div style="position:absolute;left:{(i+1)*16-10}px;width:20px;text-align:center">{t}</div>' for i,t in enumerate(TK))
LAB=['< −20','−20 to −5','−5 to +5','+5 to +20','+20 to +50','+50 to +100','> +100']
rows=''.join(f'<div style="display:flex;align-items:center;gap:4px;height:8px"><div style="width:12px;height:7px;background:{c};outline:0.3px solid #bbb"></div><span>{l}</span></div>' for c,l in reversed(list(zip(LC,LAB))))
brazil=(f'<div class="abs" style="left:{tx+5:.0f}px;top:{ty+0.64*MAPH:.0f}px;font-size:7.4px;color:#444;line-height:8px">'
        f'<div style="margin-bottom:3px;font-weight:700">Change in native<br>fragments with forest,<br>1986–2024<br><span style="font-weight:400">per ~10 km cell</span></div>{rows}'
        f'</div>')
bc='<div class="abs" style="left:0;top:170px;width:820px;display:flex;justify-content:center"><div style="display:flex;flex-direction:column;align-items:center;gap:1px;white-space:nowrap"><div style="display:flex;align-items:baseline;gap:7px"><span style="font-size:20px;font-weight:700;line-height:22px;text-align:right;color:#2e6b4f">+41%</span><span style="font-size:12.5px;color:#333">native fragments with forest in <b>Brazil</b> <span style="font-size:10px;color:#666;font-style:italic">(1.6 → 2.3 million, 1986 → 2024)</span></span></div><div style="display:flex;align-items:baseline;gap:7px"><span style="font-size:20px;font-weight:700;line-height:22px;text-align:right;color:#2e6b4f">−39%</span><span style="font-size:12.5px;color:#333">mean forest area per fragment <span style="font-size:10px;color:#666;font-style:italic">(288 → 175 ha, 1986 → 2024)</span></span></div></div></div>'
s=s[:i]+svg+cap+brazil+h+bc+s[j:]
s=s.replace('.cn span{','.cn span{display:inline;')
open('/tmp/ga5/ga_p19.html','w').write(s)
t=open('/tmp/ga5/ga_p19.html').read()
t=t.replace(".cn{font-size:13px;font-weight:700;line-height:17px}",".cn{font-size:17px;font-weight:700;line-height:20px}.pill{display:inline-block;font-size:10px;font-weight:700;letter-spacing:0.3px;padding:1px 6px;border-radius:3px;margin:1px 0 3px}")
t=t.replace('<div class="cn">Brazil <span>fragmentation</span></div>','<div class="cn">Brazil</div><div class="pill" style="color:#2c5a70;background:#dde9ef">fragmentation increased</div>')
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
assert '<div>Highlights</div>' in t
t=t.replace('<div>Highlights</div>','<div>Key results by biome</div>')
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
t=t.replace(".cn{font-size:17px;font-weight:700;line-height:20px}.pill{display:inline-block;font-size:10px;font-weight:700;letter-spacing:0.3px;padding:1px 6px;border-radius:3px;margin:1px 0 3px}",
            ".cn{font-size:15.5px;font-weight:700;line-height:18px}.pill{display:inline-block;font-size:9.5px;font-weight:700;letter-spacing:0.3px;padding:0 5px;line-height:14px;border-radius:3px;margin:1px 0 2px}")
t=t.replace(".card{font-size:10.5px;line-height:14px}",".card{font-size:10.5px;line-height:13.5px}")
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
t=t.replace('.cr b{font-weight:700}','.cr b{font-weight:700}.cr .ar{color:#888;margin:0 2px}.cr b b{color:#111}')
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
t=t.replace('</style>','.el{font-size:9px;font-weight:700;letter-spacing:0.2px;line-height:11px;margin-top:2px}.eb{font-size:13.5px;font-weight:700;line-height:16px}.e3{line-height:14.5px}.e3 .eb{font-size:12px}.e3 .el{font-size:9.5px}.ec{font-size:9.5px;color:#555;line-height:12px;margin-top:1px;font-style:italic}</style>',1)
open('/tmp/ga5/ga_p19.html','w').write(t)

t=open('/tmp/ga5/ga_p19.html').read()
import re
t=re.sub(r'<div class="abs header">.*?</div>','',t,count=1,flags=re.S)
t=t.replace('.box{top:76px','.box{top:36px').replace('.cell{top:79px','.cell{top:39px')
t=t.replace('class="abs sec" style="top:51px"','class="abs sec" style="top:9px"').replace('class="abs sec" style="top:198px"','class="abs sec" style="top:160px"')
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
assert 'Degradation drivers exposure<span>' in t
t=t.replace('Degradation drivers exposure<span>(1986–2024)</span>','Degradation drivers')
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
assert '<div>Key results by biome</div>' in t
t=t.replace('<div>Key results by biome</div>','<div>Key results</div>')
open('/tmp/ga5/ga_p19.html','w').write(t)
# v101: uniform spacing (8px heading->content), tighter drivers row, Brazil block clear of heading
t=open('/tmp/ga5/ga_p19.html').read()
R=[('.box{top:36px;height:112px','.box{top:35px;height:104px'),
   ('.cell{top:39px','.cell{top:38px'),
   ('.cell img{height:66px','.cell img{height:60px'),
   ('class="abs sec" style="top:160px"','class="abs sec" style="top:150px"'),
   ('left:0;top:170px;width:820px','left:0;top:176px;width:820px'),
   ('font-size:20px;font-weight:700;line-height:22px','font-size:18px;font-weight:700;line-height:20px'),
   ('font-size:12.5px;color:#333','font-size:12px;color:#333')]
for a,b in R:
    n=t.count(a); assert n>0,a; t=t.replace(a,b)
open('/tmp/ga5/ga_p19.html','w').write(t)
# v102: "Brazil" title (biome-card style) above the national lines, centered
t=open('/tmp/ga5/ga_p19.html').read()
a='left:0;top:176px;width:820px;display:flex;justify-content:center"><div style="display:flex;flex-direction:column;align-items:center;gap:1px;white-space:nowrap">'
assert a in t
t=t.replace(a,'left:0;top:173px;width:820px;display:flex;justify-content:center"><div style="display:flex;flex-direction:column;align-items:center;gap:0;white-space:nowrap"><div class="cn" style="margin-bottom:1px">Brazil</div>')
for x,y in [('native fragments with forest in <b>Brazil</b>','native fragments with forest'),
            ('font-size:18px;font-weight:700;line-height:20px','font-size:17px;font-weight:700;line-height:18px')]:
    assert x in t,x; t=t.replace(x,y)
open('/tmp/ga5/ga_p19.html','w').write(t)
# v107: canvas 820x566 (+20 px), lower block shifted +16 px for more air below Brazil lines
t=open('/tmp/ga5/ga_p19.html').read()
for a,b in [('width="820" height="546" viewBox="0 0 820 546"','width="820" height="600" viewBox="0 0 820 600"'),
            ('width:820px;height:546px','width:820px;height:600px'),('@page{size:820px 546px','@page{size:820px 600px')]:
    assert a in t,a; t=t.replace(a,b)
open('/tmp/ga5/ga_p19.html','w').write(t)
# v110: Brazil highlight label (same style as biome labels)
t=open('/tmp/ga5/ga_p19.html').read()
a='<div class="cn" style="margin-bottom:1px">Brazil</div>'
assert a in t
t=t.replace(a,'<div class="cn">Brazil</div><div style="display:inline-block;font-size:11px;font-weight:700;color:#1e1e1e;background:#e9e9e9;border-radius:3px;padding:1px 7px;line-height:15px;margin:2px 0 4px">more and smaller forest fragments</div>')
open('/tmp/ga5/ga_p19.html','w').write(t)

# ===== PECON 5:2 layout (1000x400 CSS) =====
import re
t=open('/tmp/ga5/ga_p19.html').read()
for a,b in [('width="820" height="600" viewBox="0 0 820 600"','width="1000" height="400" viewBox="0 0 1000 400"'),
            ('width:820px;height:600px','width:1000px;height:400px'),('@page{size:820px 600px','@page{size:1000px 400px')]:
    assert a in t,a; t=t.replace(a,b)
t=re.sub(r'<div class="abs box".*?</div></div>\n','',t)
t=re.sub(r'<div class="abs cell".*?</div></div>\n','',t)
assert 'abs cell' not in t and 'abs box' not in t
t=t.replace('<div class="abs sec" style="top:9px">','<div class="abs sec" style="top:9px;left:8px;width:142px;font-size:13px;gap:0;justify-content:center" data-nolines="1">')
t=t.replace('<div class="abs sec" style="top:150px">','<div class="abs sec" style="top:8px;left:162px;width:828px">')
def row(img,name,col,th,top):
    return (f'<div class="abs" style="left:8px;top:{top}px;width:142px;text-align:center">'
            f'<img src="{img}" style="height:44px;display:block;margin:0 auto">'
            f'<div><div style="font-size:11.5px;font-weight:700;color:{col};line-height:13px;margin-top:1px">{name}</div>'
            f'<div style="font-size:9px;color:#777;line-height:11px">{th}</div></div></div>\n')
D=(f'<div class="abs" style="left:8px;top:32px;width:142px;height:246px;border:1.2px dashed #c9c9c9;border-radius:8px"><div class="badge"><b>FRAGMENTATION</b></div></div>\n'
   f'<div class="abs" style="left:8px;top:296px;width:142px;height:88px;border:1.2px dashed #c9c9c9;border-radius:8px"><div class="badge" style="background:#fbe3bf;border-color:#f0b860"><b>FIRE</b></div></div>\n'
   +row('st0.png','Edge area','var(--edge)','≤30 to ≤1,000 m',40)
   +row('st1.png','Small-sized patches','#2a2a2a','≤5 to ≤100 ha',119)
   +row('st2.png','Habitat isolation','var(--isol)','≥0.5 to ≥10 km',198)
   +row('st3.png','Fire frequency','var(--fire)','≥1 to ≥10 fires',304))
assert '<div class="abs sec" style="top:8px;left:162px' in t
t=t.replace('<div class="abs sec" style="top:8px;left:162px',D+'<div class="abs sec" style="top:8px;left:162px',1)
BIG='font-size:19px;font-weight:700;color:#2e6b4f;text-align:right;line-height:20px'
def it(n,a,b): return (f'<div style="{BIG}">{n}</div><div><div style="font-size:11.5px;color:#333;line-height:13px">{a}</div>'
                       f'<div style="font-size:9px;color:#666;font-style:italic;line-height:11px">{b}</div></div>')
BC=(f'<div class="abs" style="left:{tx+MW/2-180:.0f}px;top:32px;width:360px;display:flex;flex-direction:column;align-items:center;white-space:nowrap">'
    '<div class="cn">Brazil</div><div style="display:inline-block;font-size:11px;font-weight:700;color:#1e1e1e;background:#e9e9e9;border-radius:3px;padding:1px 7px;line-height:15px;margin:4px 0 10px">more and smaller forest fragments</div>'
    '<div style="display:grid;grid-template-columns:auto auto;column-gap:9px;row-gap:9px;align-items:center">'
    +it('+41%','native fragments with forest','1.6 → 2.3 million, 1986 → 2024')+it('−39%','mean forest area per fragment','288 → 175 ha, 1986 → 2024')+'</div></div>\n')
t=re.sub(r'<div class="abs" style="left:0;top:173px.*?(?=</body>)',lambda m:BC,t,flags=re.S)
assert 'top:173px' not in t
open('/tmp/ga5/ga_p19.html','w').write(t)

t=open('/tmp/ga5/ga_p19.html').read()
import re
m=re.search(r'<div class="abs" style="left:(\d+)px;top:(\d+)px;font-size:7.4px.*?</span></div>(?:<div style="display:flex;align-items:center;gap:4px;height:8px">.*?</div>)+</div>',t,flags=re.S)
assert m
L,T=int(m.group(1)),int(m.group(2))
LC=['#3b6ea8','#9cbad8','#b9d0a8','#fde0a2','#f6a04d','#d7301f','#7f0000'][::-1]
bh=8
ramp=''.join(f'<div style="width:7px;height:{bh}px;background:{c}"></div>' for c in LC)
TK=['+100','+50','+20','+5','−5','−20']
L2=tx+MW-66; T2=ty+0.665*MAPH
leg=(f'<div class="abs" style="left:{L2:.0f}px;top:{T2:.0f}px;width:92px;text-align:center;font-size:7.4px;color:#555;line-height:9px">'
     f'<div style="font-weight:700;color:#333">Change in forest</div><div style="font-weight:700;color:#333">fragments, 1986–2024</div>'
     f'<div style="display:flex;justify-content:center;gap:3px;margin-top:4px;text-align:left;padding-left:14px"><div>{ramp}</div>'
     f'<div style="position:relative;height:{7*bh}px;width:30px">'
     +''.join(f'<div style="position:absolute;top:{(i+1)*bh-4.5}px">{v}</div>' for i,v in enumerate(TK))
     +'</div></div></div>')
t=t[:m.start()]+leg+t[m.end():]
open('/tmp/ga5/ga_p19.html','w').write(t)
t=open('/tmp/ga5/ga_p19.html').read()
t=t.replace('</style>','.sec[data-nolines]:before,.sec[data-nolines]:after{display:none}</style>',1)
open('/tmp/ga5/ga_p19.html','w').write(t)
