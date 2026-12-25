#!/usr/bin/env python3
"""Two-branch decision flow figure (question -> 2 branches -> each 2 outcomes) for kuromatsu articles.
Usage: python3 flow_pil.py spec.json out.png
spec: {"title":..,"q1":..,"branches":[{"label":..,"q":..,"outcomes":[{"label":..,"text":..,"tone":"ok|ng"},..]},..],"note":..,"footer":..}
"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
FD = '/usr/share/fonts/opentype/noto/'
def F(w, s): return ImageFont.truetype(FD + {'black': 'NotoSansCJK-Black.ttc', 'bold': 'NotoSansCJK-Bold.ttc', 'medium': 'NotoSansCJK-Medium.ttc'}[w], int(round(s)), index=0)
MAIN = (0x1F, 0x4D, 0x3A); BG = (0xF7, 0xF5, 0xEF); ACC = (0xB5, 0x65, 0x2B); LINE = (0xD9, 0xD4, 0xC7)
OKBG = (0xE6, 0xEF, 0xE9); NGBG = (0xF6, 0xEA, 0xDF); TXT = (0x33, 0x33, 0x33)
S = 2

def wrap(f, t, maxw):
    import re
    out = []
    for para in t.split('\n'):
        cur = ''
        for tok in re.findall(r'[0-9A-Za-z.,%]+|.', para):
            if f.getlength(cur + tok) > maxw and cur:
                if tok in '、。）」』，．・ー':
                    cur += tok; continue
                out.append(cur); cur = tok
            else:
                cur += tok
        out.append(cur)
    return out

def main(spec_path, out):
    s = json.load(open(spec_path))
    W = 1080; pad = 40; gap = 28
    colw = (W - 2 * pad - gap) / 2
    subw = (colw - 16) / 2
    ft = F('black', 40); fq = F('black', 30); fl = F('bold', 22); fo = F('medium', 21); fol = F('black', 22); fn = F('medium', 19); fbr = F('bold', 19)
    # measure
    q1L = wrap(fq, s['q1'], W - 2 * pad - 60)
    q1h = len(q1L) * 30 * 1.35 + 36
    brs = []
    for b in s['branches']:
        qL = wrap(fq, b['q'], colw - 40)
        qh = len(qL) * 30 * 1.35 + 32
        outs = []
        for o in b['outcomes']:
            lL = wrap(fol, o['label'], subw - 34)
            tL = wrap(fo, o['text'], subw - 34)
            outs.append((o, lL, tL, len(lL) * 22 * 1.4 + 8 + len(tL) * 21 * 1.5 + 28))
        oh = max(x[3] for x in outs)
        brs.append((b, qL, qh, outs, oh))
    qh_max = max(b[2] for b in brs); oh_max = max(b[4] for b in brs)
    noteL = wrap(fn, s.get('note', ''), W - 2 * pad) if s.get('note') else []
    footL = wrap(fq, s['footer'], W - 2 * pad - 40)
    fh = len(footL) * 30 * 1.35 + 32
    y_title = 36; y_q1 = y_title + 40 * 1.3 + 22
    y_lab = y_q1 + q1h + 22; y_bq = y_lab + 22 * 1.4 + 18
    y_ol = y_bq + qh_max + 22; y_o = y_ol + 22 * 1.4 + 14
    y_foot = y_o + oh_max + 46
    H = y_foot + fh + (16 + len(noteL) * 28 if noteL else 0) + 16 + 19 * 1.5 + 24
    H = int(round(H))
    im = Image.new('RGB', (W * S, H * S), BG); dr = ImageDraw.Draw(im)
    def T(x, y, t, f, c, anchor='lm'):
        dr.text((x * S, y * S), t, font=f.font_variant(size=int(f.size * S)), fill=c, anchor=anchor)
    def box(x0, y0, x1, y1, fill, outline, w=3, r=14):
        dr.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=outline, width=w * S)
    def arrow(x, y0, y1, c=MAIN):
        dr.line([x * S, y0 * S, x * S, (y1 - 10) * S], fill=c, width=4 * S)
        dr.polygon([((x - 9) * S, (y1 - 12) * S), ((x + 9) * S, (y1 - 12) * S), (x * S, y1 * S)], fill=c)
    def hline(x0, x1, y, c=MAIN):
        dr.line([x0 * S, y * S, x1 * S, y * S], fill=c, width=4 * S)
    def lines(x, y, L, f, lh, c, anchor='lm'):
        for l in L:
            T(x, y + lh / 2, l, f, c, anchor); y += lh
        return y
    T(pad, y_title + 40 * 1.3 / 2, s['title'], ft, MAIN)
    # q1
    box(pad, y_q1, W - pad, y_q1 + q1h, MAIN, MAIN, r=16)
    lines(W / 2, y_q1 + 18, q1L, fq, 30 * 1.35, (255, 255, 255), 'mm')
    cx = [pad + colw / 2, pad + colw + gap + colw / 2]
    yb = y_q1 + q1h
    mid = yb + 12
    dr.line([(W / 2) * S, yb * S, (W / 2) * S, mid * S], fill=MAIN, width=4 * S)
    hline(cx[0], cx[1], mid)
    for i, (b, qL, qh, outs, oh) in enumerate(brs):
        x0 = pad + i * (colw + gap)
        arrow(cx[i], mid, y_lab)
        T(cx[i], y_lab + 22 * 1.4 / 2, b['label'], fl, ACC, 'mm')
        arrow(cx[i], y_lab + 22 * 1.4 + 2, y_bq)
        box(x0, y_bq, x0 + colw, y_bq + qh_max, (255, 255, 255), MAIN)
        lines(cx[i], y_bq + (qh_max - (len(qL) * 30 * 1.35)) / 2, qL, fq, 30 * 1.35, MAIN, 'mm')
        sx = [x0 + subw / 2, x0 + subw + 16 + subw / 2]
        ys = y_bq + qh_max
        m2 = ys + 10
        dr.line([cx[i] * S, ys * S, cx[i] * S, m2 * S], fill=MAIN, width=4 * S)
        hline(sx[0], sx[1], m2)
        for j, (o, lL, tL, h) in enumerate(outs):
            ox = x0 + j * (subw + 16)
            arrow(sx[j], m2, y_o)
            ok = o.get('tone') == 'ok'
            box(ox, y_o, ox + subw, y_o + oh_max, OKBG if ok else NGBG, MAIN if ok else ACC)
            yy = y_o + 14
            yy = lines(ox + 12, yy, lL, fol, 22 * 1.4, MAIN if ok else ACC)
            yy += 8
            lines(ox + 12, yy, tL, fo, 21 * 1.5, TXT)
    # converge to footer
    yf0 = y_o + oh_max
    allx = [pad + subw / 2, pad + subw + 16 + subw / 2, pad + colw + gap + subw / 2, pad + colw + gap + subw + 16 + subw / 2]
    yc = yf0 + 18
    for x in allx:
        dr.line([x * S, yf0 * S, x * S, yc * S], fill=LINE, width=4 * S)
    dr.line([allx[0] * S, yc * S, allx[-1] * S, yc * S], fill=LINE, width=4 * S)
    arrow(W / 2, yc, y_foot, LINE)
    box(pad, y_foot, W - pad, y_foot + fh, (255, 255, 255), ACC, w=4, r=16)
    lines(W / 2, y_foot + 16, footL, fq, 30 * 1.35, ACC, 'mm')
    y = y_foot + fh
    if noteL:
        y += 16
        for l in noteL:
            T(pad, y + 14, l, fn, (0x66, 0x66, 0x66)); y += 28
    y += 16
    T(W - pad, y + 19 * 1.5 / 2, 'クロマツの不動産売却メモ', fbr, MAIN, 'rm')
    im.save(out); print(out, im.size)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
