"""3 mm MDF + clear PMMA. Run alongside make_box.py with Python 3 and Pillow."""
from pathlib import Path
from collections import Counter
import io, zipfile, math
from PIL import Image, ImageDraw, ImageFont
import make_box as b

ROOT = Path(__file__).resolve().parent
# Coordinates are in mm. The optical centre is specified from the left/front.
OPT = (140, 111)
mask = b.plate(266,196,b.rect(111,82,44,44))
clear_floor = [b.deck(False)[-1]]
def clockwise(part):
    return [[(210-y,x) for x,y in ring] for ring in part]

original = b.sheets['01_NOVA35_MDF3'][2]
wood = [(k,x,y,p) for k,x,y,p in original if k not in ('E','H','I')]
wood += [('R',600,17,mask),('V',310,374,b.plate(210,126)),('V',530,374,b.plate(210,126))]
clear = [('E',10,10,clockwise(clear_floor)),('H',230,10,b.side()),('I',230,146,b.side())]
# Order: test both materials before releasing either production drawing.
jobs = {
    '00a_TEST_MDF3': b.sheets['00_test'],
    '00b_TEST_CLEAR_PMMA3': b.sheets['00_test'],
    '01_BLACK_MDF3': (900,600,wood),
    '02_CLEAR_PMMA3': (450,300,clear),
}
def verify():
    b.check_turn()
    assert Counter(k for k,*_ in wood)==Counter('ABCDFGJJLLMNPQSSSSRVV')
    assert {k for k,*_ in clear}==set('EHI')
    assert len(clear_floor)==1 and b.span(clear_floor[0])==(0,0,280,210)
    assert b.span(clear[0][3][0])==(0,0,210,280)
    assert b.loops([(y,210-x) for x,y in clear[0][3][0]])==b.loops(clear_floor[0])
    assert (7+111+22,7+82+22)==OPT==(14+126,29+82)==(115+25,93+18)
    # Face strips on H and I are clear of the deck slots and end joints.
    for x in (18,192):
        for y in (17,109):
            assert 3<x-6<x+6<207 and 0<y-6<y+6<126
            for x0,w in b.Ytabs:
                assert x+6<x0-.1 or x-6>x0+w+.1
    # Check slot widths, mating tabs, and the relative offsets of E and F.
    for p,tabs in [(b.wall(True),b.Xtabs),(b.wall(False),b.Xtabs),(b.side(),b.Ytabs)]:
        for x,w in tabs:
            for y in (30,100):
                assert b.rect(x-.1,y-.1,w+.2,3.2) in p
    for p in (clear_floor[-1], b.deck(True)[-1]):
        for x,w in b.Xtabs:
            assert all((u,v) in p for u in (x,x+w) for v in (0,210))
        for y,w in b.Ytabs:
            assert all((u,v) in p for u in (0,280) for v in (y,y+w))
    for W,H,parts in jobs.values():
        for i,(k,x,y,p) in enumerate(parts):
            a,c,u,v=b.span(p[-1])
            for key,X,Y,P in parts[:i]:
                if (key,k)==('F','G'):
                    assert b.span(P[0])==(11,26,269,196)
                    assert (x-X,y-Y,u,v)==(14,29,252,164)
                    continue
                A,C,U,V=b.span(P[-1])
                assert max(X+A-x-u,x+a-X-U,Y+C-y-v,y+c-Y-V)>=5
    # Confirm actual nesting, not just rectangular extents, in b.export().

def guide():
    im=Image.new('RGB',(2100,2660),'#F3F5F4')
    d=ImageDraw.Draw(im)
    ink='#102C39'; gray='#446071'; cyan='#A1E7EB'; blue='#006779'
    woodc='#405460'; orange='#B34A1E'; gold='#FFD5A4'; white='#FFFFFF'
    def text(x,y,s,n=34,c=ink,bold=False,anchor='lt'):
        f=ImageFont.truetype('msjhbd.ttc' if bold else 'msjh.ttc',n)
        d.text((x,y),s,fill=c,font=f,anchor=anchor)
    def box(r,fill,line=None,w=2): d.rectangle(r,fill=fill,outline=line,width=w)
    def arrow(x,y,X,Y,color=orange):
        d.line((x,y,X,Y),fill=color,width=6)
        a=math.atan2(Y-y,X-x)
        d.polygon([(X,Y)]+[(X-22*math.cos(a+t),Y-22*math.sin(a+t)) for t in (-.53,.53)],fill=color)
    def tag(x,y,s,c=ink):
        d.ellipse((x-27,y-27,x+27,y+27),fill=c,outline=white,width=2)
        text(x,y,s,30,white,True,'mm')
    box((0,0,2100,252),ink)
    text(76,46,'DOORBELL    /    HYBRID      03 MM                                     ASSEMBLY     ·     01   /   01',32,cyan,True)
    text(70,112,'智慧收件箱    混合材質組裝圖',71,white,True)
    text(1460,139,'280 × 210 × 132 mm',44,white,True)
    text(75,310,'01    分材質點件',49,ink,True)
    text(650,326,'深灰為密迪板，淺藍為透明壓克力，橘色為可拆遮光件。',34,gray)
    def layout(x,y,sc,job):
        W,H,parts=jobs[job]
        box((x,y,x+W*sc,y+H*sc),white,'#B4C5C9',3)
        for k,X,Y,rings in parts:
            tint=cyan if k in 'EHI' else (gold if k in 'RV' else woodc)
            for i,ring in enumerate(reversed(rings)):
                d.polygon([(x+(X+a)*sc,y+(Y+b)*sc) for a,b in ring],
                          fill=white if i else tint,outline=ink,width=2)
            _,_,w,h=b.span(rings[-1])
            a,t=w/2,h/2
            if k in 'EGRCMQB':a=w*.24
            if k=='F':a,t=54,14
            if k=='S':continue
            if k=='N':a,t=5,5
            size=16 if k in 'JLNPQMF' else 40
            text(x+(X+a)*sc,y+(Y+t)*sc,k,size,white if tint==woodc else ink,True,'mm')
    text(78,418,'01   黑色密迪板    900 × 600    /    21 件',35,ink,True)
    text(1340,418,'02   透明 PMMA    450 × 300    /    3 件',33,blue,True)
    layout(78,484,1.33,'01_BLACK_MDF3')
    layout(1340,484,1.5,'02_CLEAR_PMMA3')
    text(1340,978,'E 在圖上順時針轉了 90°',36,blue,True)
    text(1340,1042,'取件後逆時針轉回，長邊左右向。',32)
    text(1340,1104,'E 整片透明，中央不開孔。',32)
    text(1340,1166,'H、I 可互換，圖上緣朝上。',32)
    text(1340,1228,'V 兩片裝在 H、I 外面。',32)
    text(78,1316,'保留 F 裡的 G 與 Q 旁四條 S。R 中間的方塊為餘料。',33,gray)
    d.line((78,1392,2015,1392),ink,3)
    text(78,1446,'02    光路與側罩',49,ink,True)
    text(78,1532,'側剖面    /    左為前方，右為後方',34,gray,True)
    # Side section at X=140, with H and V removed. Centre Y=111.
    x=110; bottom=2362; scale=5
    def section(y,z,w,h,c):
        box((x+y*scale,bottom-(z+h)*scale,x+(y+w)*scale,bottom-z*scale),c,ink,2)
    section(0,0,210,3,woodc)
    for y in (0,207):section(y,3,3,126,woodc)
    section(0,129,210,3,woodc)
    section(3,26,204,3,cyan)
    section(7,23,82,3,gold);section(133,23,70,3,gold)
    section(3,96,23,3,woodc);section(196,96,11,3,woodc)
    section(29,96,76.5,3,woodc);section(116.5,96,76.5,3,woodc)
    section(20,93,14,3,woodc);section(188,93,14,3,woodc)
    section(101,99,20,5,blue);section(93,9,36,3,woodc)
    section(108.5,12,5,6,orange)
    q=x+111*scale
    arrow(q,bottom-18*scale,q,bottom-98*scale)
    for l,X,Y in [('A',234,1666),('C',110,2020),('D',1160,2020),('B',245,2395),
                  ('E',310,2180),('R',408,2282),('M',790,2315),('G',381,1830),('F',170,1830)]:
        tag(X,Y,l,blue if l=='E' else orange if l=='R' else ink)
    text(745,1790,'感光面朝下',32,blue,True)
    text(723,2010,'空箱光路',34,orange,True)
    text(723,2066,'中心距前緣 111',30,gray)
    text(1300,1532,'側面    /    V 的四個固定點',34,gray,True)
    box((1300,1630,2014,2058),cyan,blue,3)
    for X in (18,192):
        for Y in (17,109):
            a=1300+X*3.4;t=1630+Y*3.4
            box((a-20,t-20,a+20,t+20),gold,orange,3)
    for ring in b.side()[:-1]:
        d.polygon([(1300+3.4*a,1630+3.4*t) for a,t in ring],fill=white,outline=blue,width=2)
    text(1657,1844,'H 或 I    210 × 126',37,blue,True,'mm')
    text(1300,2113,'以側板左上角為原點，單位 mm。',32)
    text(1300,2174,'橘點中心    X = 18、192',32)
    text(1300,2235,'                     Y = 17、109',32)
    text(1300,2296,'貼 12 × 12 薄型魔鬼氈，對齊 V。',32)
    text(1300,2357,'R 貼在 E 下，每邊內縮 7。',32,orange,True)
    box((0,2494,2100,2660),ink)
    text(76,2554,'僅供組裝對照    /    請用 ZIP 內的 SVG 或 DXF，先切兩種材料的 00 試片。',38,white,True)
    return im

if __name__=='__main__':
    verify()
    data=io.BytesIO()
    guide().save(data,'PNG')
    pack=io.BytesIO()
    with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
        for job,design in jobs.items():
            for ext,body in zip(('svg','dxf'),b.export(job,design)):
                z.writestr(ext+'/'+job+'.'+ext,body)
        z.writestr('hybrid.png',data.getvalue())
        z.write(ROOT/'01_混合材質收件箱.md','01_混合材質收件箱.md')
        for f in ('make_box.py','make_hybrid.py'):
            z.write(ROOT/f,f)
    (ROOT/'hybrid.png').write_bytes(data.getvalue())
    (ROOT/'doorbell_hybrid.zip').write_bytes(pack.getvalue())
