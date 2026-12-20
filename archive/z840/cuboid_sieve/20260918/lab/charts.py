#!/usr/bin/env python3
"""Inline SVG charts for the sieve dashboard. Dark surface only (the dashboard is dark-only by design).

Palette: validated categorical slots 1-3 on surface #1a1a19 (blue / orange / aqua), chrome and ink from the same
reference. Single-series charts use slot 1; a second colour appears only where there is a genuinely second entity.
"""
import html,math

S1='#3987e5'; S2='#d95926'; S3='#199e70'
INK='#ffffff'; INK2='#c3c2b7'; MUTED='#898781'; GRID='#2c2c2a'; AXIS='#383835'; GOOD='#0ca30c'

def _esc(s):return html.escape(str(s))

def _nice_log_ticks(lo,hi):
    out=[];e=math.floor(math.log10(lo))
    while 10**e<=hi*1.05:
        for m in (1,2,5):
            v=m*10**e
            if lo*0.95<=v<=hi*1.05:out.append(v)
        e+=1
    return out or [lo,hi]

def _fmt(v):
    if v>=1e6:return '%.1fM'%(v/1e6)
    if v>=1e3:return '%.0fk'%(v/1e3)
    if v>=1:return '%.0f'%v
    return '%.3g'%v

def _frame(w,h,pad,title,sub=''):
    return (w,h,pad)

def line_scatter(evals,ref,w=880,h=300):
    """Score over time, in the shape the previous campaign's dashboard used: wall-clock x-axis, every individual run
    as a dot, the best-so-far as a step line, the reference as a dashed threshold, with a legend."""
    def ts(u):
        try:
            import calendar,time as _t
            return calendar.timegm(_t.strptime(u[:19],'%Y-%m-%dT%H:%M:%S'))
        except Exception:return 0
    pts=[(ts(e.get('utc','')),e.get('score') or 0) for e in evals if (e.get('score') or 0)>0]
    pts=[(t,s) for t,s in pts if t]
    if len(pts)<2:return '<p class=muted>not enough evaluations yet</p>'
    t0=min(t for t,_ in pts);t1=max(max(t for t,_ in pts),t0+60)
    smax=max(max(s for _,s in pts),ref)*1.12
    L,R,T,B=64,14,12,30;pw=w-L-R;ph=h-T-B
    def X(t):return L+pw*(t-t0)/max(1,t1-t0)
    def Y(s):return T+ph-ph*s/smax
    g=[]
    tick=max(1,int(smax/5/1e6))*1e6 if smax>5e6 else smax/5
    v=0.0
    while v<=smax*1.001:
        y=Y(v)
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>'%(L,y,w-R,y,GRID))
        g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10.5" text-anchor="end">%s</text>'%(L-7,y+3.5,MUTED,_fmt(v)))
        v+=tick
    hrs=(t1-t0)/3600.0
    step=3600 if hrs>8 else 1800 if hrs>3 else 600 if hrs>1 else 300
    import time as _t
    tt=t0-(t0%step)+step
    while tt<=t1:
        g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10.5" text-anchor="middle">%s</text>'%(
            X(tt),h-8,MUTED,_t.strftime('%H:%M',_t.gmtime(tt))))
        tt+=step
    ry=Y(ref)
    g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="5,4" stroke-width="1.5"/>'%(L,ry,w-R,ry,S2))
    dots=''.join('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s" fill-opacity="0.6"><title>%s  %.3e decided/core-s</title></circle>'%(
        X(t),Y(s),MUTED,_t.strftime('%H:%M:%S',_t.gmtime(t)),s) for t,s in pts)
    best=-1;path=''
    for t,s in sorted(pts):
        if s>best:
            best=s
            path=('M%.1f,%.1f'%(X(t),Y(s))) if not path else path+' H%.1f V%.1f'%(X(t),Y(s))
    if path:path+=' H%.1f'%(w-R)
    leg=('<g font-size="11"><circle cx="%.1f" cy="%.1f" r="3.2" fill="%s"/><text x="%.1f" y="%.1f" fill="%s">individual runs</text>'
         '<rect x="%.1f" y="%.1f" width="14" height="2.5" rx="1.2" fill="%s"/><text x="%.1f" y="%.1f" fill="%s">best so far</text>'
         '<rect x="%.1f" y="%.1f" width="14" height="2" fill="%s"/><text x="%.1f" y="%.1f" fill="%s">hand-written sieve</text></g>'
         %(L+6,T+8,MUTED,L+14,T+11.5,INK2, L+112,T+6.5,S3,L+132,T+11.5,INK2, L+248,T+7,S2,L+268,T+11.5,INK2))
    return ('<svg viewBox="0 0 %d %d" width="100%%" height="%d" role="img">'%(w,h,h)+''.join(g)+
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>'%(L,T+ph,w-R,T+ph,AXIS)+dots+
            ('<path d="%s" fill="none" stroke="%s" stroke-width="2.5"/>'%(path,S3) if path else '')+leg+
            '<text x="12" y="%.1f" fill="%s" font-size="10.5" transform="rotate(-90 12 %.1f)" text-anchor="middle">decided per core-second</text>'%(T+ph/2,MUTED,T+ph/2)+
            '</svg>')


def tradeoff(evals,w=430,h=250):
    """the actual trade-off: how much the sieve keeps versus how fast it gets through the space"""
    pts=[(e.get('keep') or 0,e.get('score') or 0) for e in evals if (e.get('score') or 0)>0 and (e.get('keep') or 0)>0]
    if len(pts)<3:return '<p class=muted>not enough evaluations yet</p>'
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    xlo,xhi=min(xs)*0.7,max(xs)*1.4;ylo,yhi=min(ys)*0.8,max(ys)*1.25
    L,R,T,B=58,14,12,34;pw=w-L-R;ph=h-T-B
    def X(v):return L+pw*(math.log10(max(v,xlo))-math.log10(xlo))/(math.log10(xhi)-math.log10(xlo))
    def Y(v):return T+ph-ph*(math.log10(max(v,ylo))-math.log10(ylo))/(math.log10(yhi)-math.log10(ylo))
    g=[]
    for t in _nice_log_ticks(ylo,yhi):
        y=Y(t);g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>'%(L,y,w-R,y,GRID))
        g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10" text-anchor="end">%s</text>'%(L-6,y+3.5,MUTED,_fmt(t)))
    for t in _nice_log_ticks(xlo,xhi):
        x=X(t);g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10" text-anchor="middle">%.3g%%</text>'%(x,h-14,MUTED,100*t))
    bx,by=max(pts,key=lambda p:p[1])
    dots=''.join('<circle cx="%.1f" cy="%.1f" r="3" fill="%s" fill-opacity="0.55"><title>keeps %.3f%% -> %.3e decided/core-s</title></circle>'%(X(a),Y(b),S1,100*a,b) for a,b in pts)
    return ('<svg viewBox="0 0 %d %d" width="100%%" height="%d" role="img">'%(w,h,h)+''.join(g)+dots+
            '<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s" stroke="%s" stroke-width="2"><title>best: keeps %.3f%% -> %.3e</title></circle>'%(X(bx),Y(by),S3,'#1a1a19',100*bx,by)+
            '<text x="%.1f" y="%.1f" fill="%s" font-size="10.5" text-anchor="middle">best</text>'%(X(bx),Y(by)-10,S3)+
            '<text x="%.1f" y="%.1f" fill="%s" font-size="10.5" text-anchor="middle">fraction of the space kept (log)</text>'%(L+pw/2,h-2,MUTED)+
            '</svg>')

def moduli_bars(evals,topn=12,w=430,h=250):
    """which moduli the best programs actually rely on"""
    top=sorted([e for e in evals if (e.get('score') or 0)>0],key=lambda e:-e['score'])[:topn]
    if not top:return '<p class=muted>not enough evaluations yet</p>'
    cnt={}
    for e in top:
        for m in (e.get('moduli') or []):cnt[m]=cnt.get(m,0)+1
    items=sorted(cnt.items(),key=lambda t:(-t[1],t[0]))[:14]
    if not items:return '<p class=muted>no moduli recorded yet</p>'
    L,R,T,B=48,40,8,26;pw=w-L-R;rows=len(items);bh=min(15.0,(h-T-B)/max(rows,1)-4)
    mx=max(v for _,v in items)
    out=[]
    for i,(m,c) in enumerate(items):
        y=T+i*((h-T-B)/rows)
        bw=pw*c/mx
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s"><title>modulus %d used by %d of the top %d</title></rect>'%(L,y,max(bw,2),bh,S1,m,c,len(top)))
        out.append('<text x="%.1f" y="%.1f" fill="%s" font-size="11" text-anchor="end">%d</text>'%(L-6,y+bh-2.5,INK2,m))
        out.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10.5">%d</text>'%(L+bw+6,y+bh-2.5,MUTED,c))
    return ('<svg viewBox="0 0 %d %d" width="100%%" height="%d" role="img">'%(w,h,h)+''.join(out)+
            '</svg><div class=muted>count among the %d best-scoring programs</div>'%len(top))

def count_vs_score(evals,ref,w=430,h=250):
    """is there a sweet spot in how many moduli to use?"""
    pts=[(e.get('n_moduli') or 0,e.get('score') or 0) for e in evals if (e.get('score') or 0)>0]
    if len(pts)<3:return '<p class=muted>not enough evaluations yet</p>'
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    xlo,xhi=min(xs)-0.6,max(xs)+0.6;ylo,yhi=min(ys)*0.8,max(max(ys),ref)*1.2
    L,R,T,B=58,14,12,34;pw=w-L-R;ph=h-T-B
    def X(v):return L+pw*(v-xlo)/max(xhi-xlo,1e-9)
    def Y(v):return T+ph-ph*(math.log10(max(v,ylo))-math.log10(ylo))/(math.log10(yhi)-math.log10(ylo))
    g=[]
    for t in _nice_log_ticks(ylo,yhi):
        y=Y(t);g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>'%(L,y,w-R,y,GRID))
        g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10" text-anchor="end">%s</text>'%(L-6,y+3.5,MUTED,_fmt(t)))
    step=max(1,int((xhi-xlo)/8))
    for t in range(int(math.ceil(xlo)),int(xhi)+1,step):
        g.append('<text x="%.1f" y="%.1f" fill="%s" font-size="10" text-anchor="middle">%d</text>'%(X(t),h-14,MUTED,t))
    ry=Y(ref)
    g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="5,4" stroke-width="1.5"/>'%(L,ry,w-R,ry,S2))
    dots=''.join('<circle cx="%.1f" cy="%.1f" r="3" fill="%s" fill-opacity="0.55"><title>%d moduli -> %.3e decided/core-s</title></circle>'%(X(a),Y(b),S1,int(a),b) for a,b in pts)
    return ('<svg viewBox="0 0 %d %d" width="100%%" height="%d" role="img">'%(w,h,h)+''.join(g)+dots+
            '<text x="%.1f" y="%.1f" fill="%s" font-size="10.5" text-anchor="middle">number of moduli</text>'%(L+pw/2,h-2,MUTED)+
            '</svg>')
