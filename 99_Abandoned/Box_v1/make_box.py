"""Generate millimetre DXF/SVG sheets and dimensioned assembly reference; Python 3 + Pillow.
Dimensions target 3 mm stock, kerf left to a physical coupon. Do not change stock by scaling."""
from pathlib import Path
import math, zipfile, io
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
def rect(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def circle(x,y,r):
    return [(x+r*math.cos(i*math.pi/32),y+r*math.sin(i*math.pi/32)) for i in range(64)]
def union(*boxes):
    # Rectilinear outline, no internal seams.
    X=sorted({a for x,y,w,h in boxes for a in (x,x+w)})
    Y=sorted({a for x,y,w,h in boxes for a in (y,y+h)})
    edges=set()
    for a,b in zip(X,X[1:]):
        for c,d in zip(Y,Y[1:]):
            if not any(x< (a+b)/2 <x+w and y< (c+d)/2 <y+h for x,y,w,h in boxes):continue
            v=[(a,c),(b,c),(b,d),(a,d)]
            for p,q in zip(v,v[1:]+v[:1]):
                if (q,p) in edges:edges.remove((q,p))
                else:edges.add((p,q))
    chain=dict(edges)
    assert len(chain)==len(edges)
    pts=[min(chain)]
    while True:
        q=chain.pop(pts[-1])
        if q==pts[0]:break
        pts.append(q)
    assert not chain
    return [p for i,p in enumerate(pts) if not any(pts[i-1][k]==p[k]==pts[(i+1)%len(pts)][k] for k in [0,1])]
def part(out,*holes):return [*holes,out]
def plate(w,h,*holes):return part(rect(0,0,w,h),*holes)
def loops(points):return [(round(x,4),round(y,4)) for x,y in points]
def span(poly):
    x,y=zip(*poly);return min(x),min(y),max(x),max(y)
def inside(p,poly):
    x,y=p
    return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(poly,poly[1:]+poly[:1]))%2
def cross(a,b,c,d):
    def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    x,y,X,Y=span([a,b]);u,v,U,V=span([c,d])
    return not(X<u or U<x or Y<v or V<y) and det(a,b,c)*det(a,b,d)<=0 and det(c,d,a)*det(c,d,b)<=0
def validate(P):
    for i,L in enumerate(P):
        assert len(L)==len(set(L))>=3
        E=list(zip(L,L[1:]+L[:1]))
        for j,(a,b) in enumerate(E):
            for k,(c,d) in enumerate(E[:j]):
                if j-k not in (1,len(E)-1):assert not cross(a,b,c,d)
        for M in P[:i]:
            assert not any(cross(a,b,c,d) for a,b in E for c,d in zip(M,M[1:]+M[:1]))
        if i<len(P)-1:assert all(inside(v,P[-1]) for v in L)

# Y on wall pieces is measured down from their upper edge. In plan Y=0 is the front.
# Use two tie slots above/below on either side, not tiny webs next to the cut.
def cradle(x,y):
    return [rect(x-12.25,y-6.75,24.5,13.5)]+[rect(x+dx,y+dy,4,2.4) for dx in (-17,13) for dy in (-10.5,8.1)]
Xtabs=[(43,27),(210,27)]
Ytabs=[(38,26),(146,26)]
def wall(front):
    out=union((3.2,0,273.6,126),*((0,z,280,h) for z,h in [(0,9.9),(32.1,19.8),(74.1,19.8),(116.1,9.9)]))
    holes=[rect(x-.1,y-.1,w+.2,3.2) for x,w in Xtabs for y in [30,100]]
    if front:
        holes+=cradle(145.5,14)
        holes+=[rect(x,10,3,14) for x in [23,40,238,255]]
        holes+=[circle(85,61,6.3),rect(74,70,22,3)]
    else:holes+=[rect(128,8,24,12),rect(127,108,26,12),rect(18,52,16,10)]
    return part(out,*holes)
def side():
    out=union((3,0,204,126),*((0,z,210,22) for z in [10,52,94]))
    return part(out,*[rect(x-.1,y-.1,w+.2,3.2) for x,w in Ytabs for y in [30,100]])
def deck(top):
    out=union((3.2,3.2,273.6,203.6),*((x,0,w,210) for x,w in Xtabs),*((0,y,280,w) for y,w in Ytabs))
    if not top:return part(out,rect(118,89,44,44))
    # lid is a separate part nested within the upper frame. Leave a 3 mm waste strip.
    return part(out,rect(11,26,258,170),rect(90,10,3,10),rect(108,10,3,10))
lid=plate(252,164,circle(126,82,5.5),rect(108,74,3,16),rect(141,74,3,16),
          rect(109,9,12,3),rect(131,9,12,3))
# Top lid and base. A tongue overhangs the front edge of the box.
outer=part(union((0,18,280,210),(151,0,30,18)),rect(63,28,12,3),rect(81,28,12,3),
           rect(235,27,3,12),rect(252,27,3,12))
base=plate(280,210,rect(111,105,3,12),rect(166,105,3,12))
light=plate(50,36,circle(25,18,2.7))
def arm():
    return part(union((0,0,10,32),(0,0,26,7)),circle(5,27,1.6),
                rect(2,13,6,2.2),rect(2,19,6,2.2))
def check_turn():
    # Front elevation in millimetres. Check the swept shaft and hook at 0.5 degree steps.
    for dx in (-1,0,1):
        for dz in (-1,0,1):
            for i in range(181):
                a=math.radians(i/2)
                c,s=math.cos(a),math.sin(a)
                for x0,x1,z0,z1 in [(-5,5,-5,27),(5,21,20,27)]:
                    pts=[(140+dx+x*c-z*s,-14+dz+x*s+z*c)
                         for x in (x0,x1) for z in (z0,z1)]
                    assert max(x for x,z in pts)<151 or min(z for x,z in pts)>3
                    if i==180:assert max(x for x,z in pts)<151
            assert 140+dx+21-151>=9
def foot():return plate(8,36)
def test():
    return plate(82,42,*cradle(21,18),*[rect(x,10,t,19) for x,t in [(45,2.9),(54,3.0),(63,3.1),(72,3.2)]])
sheets={
 '00_test':(135,58,[('T',7,7,test()),('K',95,7,plate(18,42))]),
 '01_NOVA35_MDF3':(900,600,[('A',20,17,outer),('B',310,17,base),('E',600,17,deck(False)),
    ('F',20,255,deck(True)),('G',34,284,lid),
    ('C',310,237,wall(True)),('D',600,237,wall(False)),
    ('H',310,374,side()),('I',530,374,side()),
    ('J',20,480,plate(270,14)),('J',20,505,plate(270,14)),
    ('L',310,515,plate(148,14)),('L',470,515,plate(148,14)),
    ('M',754,380,light),('N',816,380,arm()),('P',853,380,plate(16,29)),
    ('Q',754,430,plate(60,32,circle(30,16,4.0),rect(12,8,3,16),rect(45,8,3,16))),
    *[('S',823+14*i,430,foot()) for i in range(4)]])}
# G fits inside F, with 3 mm clearance on all four sides.
def export(name,data):
    W,H,pieces=data
    polys=[];idx={}; seen=set()
    for label,x,y,curves in pieces:
        rings=[loops([(x+a,y+b) for a,b in c]) for c in curves]
        validate(rings)
        idx[label]=rings
        if label=='G':
            assert all(inside(p,idx['F'][0]) for p in rings[-1])
        for r in rings:
            assert all(4<=a<=W-4 and 4<=b<=H-4 for a,b in r)
            for a,b in zip(r,r[1:]+r[:1]):
                edge=tuple(sorted((a,b)));assert edge not in seen;seen.add(edge)
            for other in polys:
                assert not any(cross(a,b,c,d) for a,b in zip(r,r[1:]+r[:1]) for c,d in zip(other,other[1:]+other[:1]))
            polys.append(r)
    polys.sort(key=lambda r:(span(r)[2]-span(r)[0])*(span(r)[3]-span(r)[1]))
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
         '<g fill="none" stroke="#ff0000" stroke-width="0.01">']
    dxf=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1015','9','$INSUNITS','70','4','0','ENDSEC',
         '0','SECTION','2','ENTITIES']
    for i,r in enumerate(polys):
        svg.append('<path d="M'+' L'.join(f'{a:g},{b:g}' for a,b in r)+' Z"/>')
        dxf+=['0','LWPOLYLINE','5',f'{256+i:X}','100','AcDbEntity','8','0','62','1','100','AcDbPolyline','90',str(len(r)),'70','1']
        for a,b in r:dxf+=['10',f'{a:.4f}','20',f'{H-b:.4f}']
    print(name,len(pieces),len(polys))
    return '\n'.join(svg+['</g></svg>']),'\n'.join(dxf+['0','ENDSEC','0','EOF',''])

def draw():
    # Assembly key only. It is never included as a cutting layer.
    img=Image.new('RGB',(2100,2400),'#F5F4EF')
    d=ImageDraw.Draw(img)
    def font(n,b=False):
        for f in (('arialbd.ttf' if b else 'arial.ttf'),('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')):
            try:return ImageFont.truetype(f,n)
            except OSError:pass
        return ImageFont.load_default()
    ink='#162F40';teal='#006A64';orange='#AA4727'
    def txt(x,y,s,n=30,c=ink,b=False,anchor='lt'):
        d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
    txt(80,58,'01    /    REMOTE RECEIPT      +      MODEL WORKSHOP',31,teal,True)
    txt(75,120,'Doorbell  /  two-lid parcel box',68,ink,True)
    txt(80,215,'280 x 210 mm body   /   3 mm MDF   /   1:1 vectors inside ZIP   /   Reference only',34)
    d.line((80,282,2020,282),fill=ink,width=3)
    # Orthographic exploded view. Positive y points to the rear of the physical box.
    def pr(x,y,z):return (114+2.5*x+1.35*y,1370+0.52*x-0.95*y-2.42*z)
    def panel(r,z,fill):
        for f,off in [('#9B7142',-3),(fill,0)]:
            d.polygon([pr(x,y,z+off) for x,y in r],fill=f,outline=ink,width=3)
    def id3(x,y,z,l):
        a,b=pr(x,y,z);d.ellipse((a-22,b-22,a+22,b+22),fill=ink)
        txt(a,b,l,27,'white',True,'mm')
    def block(r,f):d.polygon([pr(*v) for v in r],fill=f,outline=ink,width=3)
    panel(rect(0,0,280,210),0,'#F6DCA8')
    id3(43,39,0,'B')
    panel(rect(115,93,50,36),7,'#ACDAD5');id3(140,111,8,'M')
    block([(0,210,45),(280,210,45),(280,210,171),(0,210,171)],'#DFB476')
    block([(0,0,45),(0,210,45),(0,210,171),(0,0,171)],'#DCA665')
    block([(280,0,45),(280,210,45),(280,210,171),(280,0,171)],'#CCA16E')
    panel(rect(3,3,274,204),71,'#F6DCA8')
    panel(rect(108,79,64,64),74,'#99DAD4')
    id3(140,111,76,'W');id3(70,110,71,'E')
    block([(0,0,45),(280,0,45),(280,0,171),(0,0,171)],'#E4BA81')
    block([(133,0,150),(158,0,150),(158,0,164),(133,0,164)],teal)
    a,b=pr(140,0,157)
    d.line((a,b,a,b-56,a+50,b-46),fill=orange,width=13)
    id3(50,0,112,'C');id3(280,104,119,'I');id3(0,108,143,'H');id3(138,210,141,'D')
    for r in (rect(3,3,274,23),rect(3,196,274,11),rect(3,26,8,170),rect(269,26,8,170)):
        panel(r,213,'#D2A46B')
    id3(78,14,213,'F')
    panel(rect(14,29,252,164),303,'#345566')
    id3(55,68,303,'G')
    a,b=pr(140,111,303);d.ellipse((a-14,b-14,a+14,b+14),fill='#BDECE5',outline='white',width=3)
    panel([(x,y-18) for x,y in outer[-1]],392,'#F1CF94')
    id3(49,68,392,'A')
    txt(1200,350,'ASSEMBLY KEY',30,teal,True)
    entries=[('A','Outer lid','Hinge at rear. Tongue faces front.'),
    ('G','Black inner lid','Sensor centred over the light path.'),
    ('F','Upper frame','J + L strips support G from below.'),
    ('C D','Front and rear','C has the servo opening. D routes wires.'),
    ('H I','Side walls','The two panels are interchangeable.'),
    ('E W','Parcel floor','Fit the clear window under the opening.'),
    ('B M','Base and LED','Align LED with W and the hole in G.')]
    for i,(k,t,s) in enumerate(entries):
        y=430+i*134;txt(1200,y,k,34,orange,True);txt(1300,y,t,34,ink,True)
        txt(1200,y+54,s,28)
    txt(1200,1335,'N     LOCKED                 RELEASED',26,teal,True)
    for ox,locked in [(1260,True),(1640,False)]:
        oy=1494
        d.rectangle((ox+44,oy-68,ox+164,oy-56),fill='#E4BA81',outline=ink,width=2)
        d.polygon([(ox+4*(x-5 if locked else y-27),oy+4*(y-27 if locked else 5-x))
                  for x,y in arm()[-1]],fill=orange)
        d.ellipse((ox-7,oy-7,ox+7,oy+7),fill='white',outline=ink,width=2)
    d.line((80,1550,2020,1550),fill=ink,width=3)
    X=80;Y=1584;sc=1.285
    d.rectangle((X,Y,X+900*sc,Y+600*sc),fill='white',outline=ink,width=2)
    for lab,x,y,rings in sheets['01_NOVA35_MDF3'][2]:
        for j,r in enumerate(reversed(rings)):
            d.polygon([(X+(x+a)*sc,Y+(y+b)*sc) for a,b in r],
               fill=('white' if j else ('#ACDAD5' if lab in 'GE' else '#F6DCA8')),outline=ink,width=2)
        u,v,w,h=span(rings[-1])
        cx=x+w*.5;cy=y+h*.5
        if lab=='F':cy=y+14
        if lab in 'GEMQ':cx=x+w*.25
        if lab=='S':continue
        if lab=='N':cx=x+4;cy=y+4
        txt(X+cx*sc,Y+cy*sc,lab,14 if min(w,h)<40 or lab=='F' else 32,ink,True,'mm')
    txt(1290,1610,'NOVA 35    /    ONE SHEET',37,teal,True)
    txt(1290,1680,'900 x 600 mm    /    3 mm MDF',33,ink,True)
    for i,s in enumerate(['T + K   Cut 00_test on scrap first.',
       'B          Scale check: 280 x 210 mm.',
       'G          Keep the centre of F.',
       'N          Hook goes to the right.',
       'P          Outer door flag blank.',
       'Q          Push button backing.',
       'S          Four small feet next to Q.',
       'W         Add clear sheet after cutting.']):
        txt(1290,1770+i*65,s,30,ink)
    txt(1290,2312,'Line work only   /   No engraving',29,orange,True)
    img.save(ROOT/'assembly.png')
if __name__=='__main__':
    check_turn()
    with zipfile.ZipFile(ROOT/'doorbell_cut.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name,data in sheets.items():
            for ext,body in zip(('svg','dxf'),export(name,data)):
                z.writestr(ext+'/'+name+'.'+ext,body)
        draw()
        for f in ('assembly.png','README.md','make_box.py'):
            z.write(ROOT/f,f)
