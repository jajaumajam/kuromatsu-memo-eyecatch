#!/usr/bin/env python3
"""Render 'この記事の要点' figures. Usage: summary.py spec.json outdir [suffix]
spec: {"slug": {"title":"この記事の要点","items":[{"lead":"..","big":"..","hl":false}],"note":"..."}}
items: 2-5, as many as the article's content needs (no fixed count). One hl at most.
Output: <slug>-summary<suffix>.png (change suffix when replacing an uploaded image)."""
import json,sys,subprocess,os,html
spec=json.load(open(sys.argv[1])); out=sys.argv[2]; suf=sys.argv[3] if len(sys.argv)>3 else ""
here=os.path.dirname(os.path.abspath(__file__))
css=open(os.path.join(here,'summary.css')).read()
for slug,s in spec.items():
    assert 2<=len(s['items'])<=5, slug
    items=''.join(f'<div class="it{" hl" if i.get("hl") else ""}"><div class="n">{k+1}</div><div><span>{i["lead"]}</span><div class="big">{i["big"]}</div></div></div>' for k,i in enumerate(s['items']))
    note=f'<div class="foot">{s["note"]}</div>' if s.get('note') else ''
    doc=f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=block" rel="stylesheet"><style>{css}</style></head><body><div class="fig" id="fig"><h2>{s.get("title","この記事の要点")}</h2><div class="list">{items}</div>{note}<div class="brand">クロマツの不動産売却メモ</div></div></body></html>'
    p=f'/tmp/sum-{slug}.html'; open(p,'w').write(doc)
    subprocess.run(['node',os.path.join(here,'shot1.js'),p,os.path.join(out,f'{slug}-summary{suf}.png')],check=True)
