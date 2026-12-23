#!/usr/bin/env python3
"""Browserless render of kuromatsu eyecatch / summary figure (mirrors tools/eyecatch.html and figures/summary.css)."""
import sys, json
from PIL import Image, ImageDraw, ImageFont
FD='/usr/share/fonts/opentype/noto/'
def F(w,s): return ImageFont.truetype(FD+{'black':'NotoSansCJK-Black.ttc','bold':'NotoSansCJK-Bold.ttc','medium':'NotoSansCJK-Medium.ttc'}[w], int(round(s)), index=0)
MAIN=(0x1F,0x4D,0x3A); BG=(0xF7,0xF5,0xEF); ACC=(0xB5,0x65,0x2B); LINE=(0xD9,0xD4,0xC7)
def bez(p0,p1,p2,p3,n=40):
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in [i/n for i in range(n+1)]]
def needles(dr,ox,oy,k,color,width):
    for c in [((35,50),(34,42),(31,33),(26,24)),((35,50),(36,42),(39,33),(44,24))]:
        pts=[(ox+x*k,oy+y*k) for x,y in bez(*c)]
        dr.line(pts,fill=color,width=max(1,int(round(width*k))),joint='curve')
        for p in (pts[0],pts[-1]):
            r=width*k/2; dr.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=color)
def textw(f,t,ls=0): return f.getlength(t)+ls*len(t)
def eyecatch(title,kicker,out,S=2):
    W,H=1280*S,720*S
    im=Image.new('RGB',(W,H),BG); dr=ImageDraw.Draw(im)
    for x0 in (0,1000*S):
        dr.rectangle([x0,0,x0+280*S-1,H],fill=MAIN)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for x0 in (0,1000*S):
        for tx in range(x0,x0+280*S,70*S):
            for ty in range(0,H,70*S):
                needles(od,tx,ty,S,(255,255,255,41),2.4)
    # clip pattern to side panels
    mask=Image.new('L',(W,H),0); md=ImageDraw.Draw(mask)
    for x0 in (0,1000*S): md.rectangle([x0,0,x0+280*S-1,H],fill=255)
    im.paste(ov,(0,0),Image.composite(ov,Image.new('RGBA',(W,H)),mask).split()[3])
    dr=ImageDraw.Draw(im); cx=640*S
    # kicker
    y=70*S
    if kicker:
        fk=F('black',46*S); ls=46*S*0.06
        w=textw(fk,kicker,ls); x=cx-w/2+ls/2
        lh=46*S*1.45
        for ch in kicker:
            dr.text((x,y+lh/2),ch,font=fk,fill=ACC,anchor='lm'); x+=fk.getlength(ch)+ls
        uy=y+lh+14*S; dr.rectangle([cx-w/2,uy,cx+w/2,uy+5*S-1],fill=ACC)
        top=uy+5*S
    else: top=y
    # mark
    fm=F('bold',28*S); mark='クロマツの不動産売却メモ'
    mw=36*S+10*S+fm.getlength(mark); my=720*S-60*S-36*S/2-2*S
    mx=cx-mw/2
    k=36*S/48
    for c in [((24,42),(22,30),(17,18),(11,7)),((24,42),(26,30),(31,18),(37,7))]:
        pts=[(mx+a*k,my-18*S+b*k) for a,b in bez(*c)]
        dr.line(pts,fill=MAIN,width=int(4*k),joint='curve')
        for p in (pts[0],pts[-1]): r=2*k; dr.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=MAIN)
    dr.rounded_rectangle([mx+20*k,my-18*S+38*k,mx+28*k,my-18*S+45*k],radius=2*k,fill=MAIN)
    dr.text((mx+46*S,my),mark,font=fm,fill=MAIN,anchor='lm')
    bottom=my-18*S
    # title fit
    lines=title.split('\\n') if '\\n' in title else title.split('\n')
    fs=130
    while True:
        ft=F('black',fs*S); w=max(ft.getlength(l) for l in lines); h=fs*S*1.2*len(lines)
        if (w<=620*S and h<=370*S) or fs<80: break
        fs-=2
    midc=(top+bottom)/2; y0=midc-h/2
    for i,l in enumerate(lines):
        dr.text((cx,y0+fs*S*1.2*(i+0.5)),l,font=ft,fill=MAIN,anchor='mm')
    im.resize((1280,720),Image.LANCZOS).save(out); print(out,'title fs',fs)
def wrap(f,t,maxw):
    out=[];cur=''
    for ch in t:
        if f.getlength(cur+ch)>maxw and cur: out.append(cur);cur=ch
        else: cur+=ch
    return out+[cur]
def summary(spec,outdir,suf='',S=2):
    for slug,s in json.load(open(spec)).items():
        W=720; pad=36; inner=W-2*pad; textmax=inner-6-44-56-20
        f2=F('black',42); fl=F('medium',26); fb=F('black',44); fn=F('black',30); ff=F('medium',20); fbr=F('bold',20)
        items=[]
        for it in s['items']:
            L=wrap(fl,it['lead'],textmax); B=wrap(fb,it['big'],textmax)
            h=len(L)*26*1.45+4+len(B)*44*1.2
            items.append((it,L,B,max(56,h)+36+6))
        notes=wrap(ff,s.get('note',''),inner) if s.get('note') else []
        title=s.get('title','この記事の要点')
        H=40+42*1.3+24+sum(i[3] for i in items)+14*(len(items)-1)+(22+len(notes)*30 if notes else 0)+6+20*1.5+30
        H=int(round(H))
        im=Image.new('RGB',(W*S,H*S),BG); dr=ImageDraw.Draw(im)
        def T(x,y,t,f,c,anchor='lm'): dr.text((x*S,y*S),t,font=f.font_variant(size=int(f.size*S)),fill=c,anchor=anchor)
        y=40; T(pad,y+42*1.3/2,title,f2,MAIN); y+=42*1.3+24
        for k,(it,L,B,h) in enumerate(items):
            hl=it.get('hl'); bc=ACC if hl else LINE; col=ACC if hl else MAIN
            dr.rounded_rectangle([pad*S,y*S,(pad+inner)*S,(y+h)*S],radius=14*S,fill=(255,255,255),outline=bc,width=3*S)
            cy=y+h/2; nx=pad+3+22
            dr.ellipse([nx*S,(cy-28)*S,(nx+56)*S,(cy+28)*S],fill=col)
            T(nx+28,cy,str(k+1),fn,(255,255,255),'mm')
            th=len(L)*26*1.45+4+len(B)*44*1.2; ty=cy-th/2; tx=nx+56+20
            for l in L: T(tx,ty+26*1.45/2,l,fl,(0x33,0x33,0x33)); ty+=26*1.45
            ty+=4
            for l in B: T(tx,ty+44*1.2/2,l,fb,col); ty+=44*1.2
            y+=h+14
        y-=14
        if notes:
            y+=22
            for l in notes: T(pad,y+15,l,ff,(0x66,0x66,0x66)); y+=30
        y+=6; T(pad+inner,y+15,'クロマツの不動産売却メモ',fbr,MAIN,'rm')
        p=f'{outdir}/{slug}-summary{suf}.png'; im.save(p); print(p,im.size,[ (len(i[1]),len(i[2])) for i in items])
if __name__=='__main__':
    if sys.argv[1]=='eyecatch': eyecatch(sys.argv[2],sys.argv[3],sys.argv[4])
    else: summary(sys.argv[2],sys.argv[3])
