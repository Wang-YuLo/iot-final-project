"""Turn the handbook into a PDF:  python build_pdf.py   (needs markdown, playwright and Edge)"""
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
NAME="硬體與系統手冊"
CSS="""@page{size:A4;margin:14mm 13mm}body{font:11pt/1.55 "Microsoft JhengHei",sans-serif;color:#1e293b}
h1{font-size:21pt;color:#064e3b;border-bottom:3px solid #0b9444;padding-bottom:4px}h2{font-size:14.5pt;color:#064e3b;margin:20px 0 6px}
h1,h2{break-after:avoid}hr{border:0;break-after:page}img{display:block;max-width:100%;max-height:225mm;margin:auto;border:1px solid #d3ddd9}p:has(img){break-inside:avoid;break-before:avoid;margin:6px 0}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:10pt}th{background:#064e3b;color:#fff;text-align:left}td,th{border:1px solid #d3ddd9;padding:5px 8px}tr{break-inside:avoid}
code{font:9.5pt Consolas,monospace;background:#e7f4ed;padding:1px 4px;border-radius:3px}pre{background:#0f172a;border-radius:6px;padding:9px 12px;break-inside:avoid;white-space:pre-wrap;overflow-wrap:anywhere}pre code{background:none;color:#f1f5f9;font-size:8pt}"""
body=markdown.markdown((HERE/(NAME+".md")).read_text(encoding="utf-8"),extensions=["tables","fenced_code","sane_lists"])
page=HERE/"_page.html"
page.write_text(f'<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><style>{CSS}</style>{body}</html>',encoding="utf-8")
try:
    with sync_playwright() as p:
        b=p.chromium.launch(channel="msedge");g=b.new_page();g.goto(page.as_uri(),wait_until="load");g.pdf(path=str(HERE/(NAME+".pdf")),prefer_css_page_size=True,print_background=True);b.close()
finally:page.unlink()
