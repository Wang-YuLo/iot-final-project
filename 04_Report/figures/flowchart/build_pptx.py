"""Same picture on every slide, moved and scaled; the Morph transition turns that into a zoom.  python build_pptx.py"""
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Inches
D=Path(__file__).resolve().parent;W,H=13.333,7.5
MORPH='''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'''
VIEWS=[("完整流程圖",1,0,0),("1 選件與按鈴",2,0,0),("2 簽名與掃描",2,1,0),("3 放入物品",2,1,1),("4 上鎖與取件",2,0,1),("完整流程圖",1,0,0)]
pr=Presentation();pr.slide_width,pr.slide_height=Inches(W),Inches(H)
for name,k,cx,cy in VIEWS:
    s=pr.slides.add_slide(pr.slide_layouts[6])
    q=s.shapes.add_picture(str(D/"流程圖.png"),Inches(-cx*W),Inches(-cy*H),Inches(k*W),Inches(k*H))
    q.name="!!flow";q._element.nvPicPr.cNvPr.set("descr",name)
    s._element.cSld.addnext(etree.fromstring(MORPH)) if s._element.find('{*}clrMapOvr') is None else s._element.find('{*}clrMapOvr').addnext(etree.fromstring(MORPH))
pr.save(D.parents[1]/"05_流程圖簡報.pptx")
