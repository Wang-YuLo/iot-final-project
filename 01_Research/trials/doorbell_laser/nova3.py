"""3 mm MDF. Run with Python 3, Shapely 2 and Pillow. Dimensions in mm."""
from pathlib import Path
from math import sin, cos, radians
from zipfile import ZipFile, ZIP_DEFLATED
from shapely.geometry import box, Point, Polygon
from shapely.affinity import translate
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
out = root / "nova3"
out.mkdir(exist_ok=True)
def rect(x,y,w,h):
    return box(x,y,x+w,y+h)
def dot(x,y,d):
    return Point(x,y).buffer(d/2,quad_segs=32)
def plate(w,h,*holes):
    return [rect(0,0,w,h),*holes]
def slots(x,y,dist):
    return [rect(x+i-1.25,y-4,2.5,8) for i in (-dist/2,dist/2)]
# Height from top edge. Mating tabs run out through both side plates.
levels=[36,110,275]
def side():
    return plate(190,282,dot(112,16,3.4),*[rect(x-.25,y-.1,30.5,3.2) for y in levels for x in (22,138)],
                 *[rect(x,239,5,23) for x in range(48,170,14)],
                 *[rect(x,y,3,12) for x in (8,179) for y in (13,45,193,253)])
def deck(*holes):
    body=unary_union([rect(3,0,278,190)]+[rect(x,y,4,30) for x in (0,280) for y in (22,138)])
    return [body,*holes]
def wallholes():
    return [rect(x,y,3,12) for x in (6,275) for y in (13,45,193,253)]
# Viewed from the front. Mirror the back-view boss coordinates on the drawing.
boss=[120+192.96/2-11.89-20-i for i in (126.2,0)]
rows=[200+110.76/2-3.53-20-i for i in (65.65,0)]
def motor(x,y):
    return [rect(x-12,y-6.5,24,13),dot(x-14,y,2.25),dot(x+14,y,2.25)]
front=plate(284,282,*wallholes(),*motor(141,14),
    rect(39,153,162,94),*[dot(x,y,2.4) for x in boss for y in (132,267)],
    *[rect(x,256,9.4,3.2) for x in (15,36,199,220)],
    *[dot(x,265,3) for x in (30,214)],dot(249,144,16),*slots(249,144,21),
    dot(241,181,5.2),dot(258,181,5.2),dot(252,245,12.4),
    *[dot(x,212,2.6) for x in range(239,260,5)],
    *[rect(x,6,2.6,16) for x in (233,250)])
rear=plate(284,282,*wallholes(),rect(227,228,34,22),*[rect(x,6,18,3) for x in (32,234)],
           *[rect(x,161,5,42) for x in range(55,219,14)])
feed=rect(251,174,20,10)
base=deck(*[rect(x,y,3,18) for x in (28,107,152,253) for y in (44,145)])
floor=deck(feed,dot(142,95,8),*slots(142,95,26))
rim=deck(unary_union([rect(19,42,246,130),rect(210,22,9,21)]),*[rect(x,182,18,3) for x in (36,198)],rect(238,180,29,7),*[rect(x,17,2.6,13) for x in (205,222)])
# Inner flap rests ON the rim, with room for a flex loop behind it.
flap=plate(260,143,*[rect(x,133,18,3) for x in (24,186)],*[rect(x,52,3,16) for x in (111,149)],
           rect(120,130,20,8),rect(116,5,28,5))
lid=[unary_union([rect(0,0,284,196),rect(147,195,32,19),rect(-9,72,302,16)]),
     *[dot(x,80,3.4) for x in (-4.5,288.5)],*[rect(x,6,18,3) for x in (32,234)]]
arm=[unary_union([rect(0,0,10,32),rect(0,0,26,8.5)]),
     dot(5,27,3.6),rect(2,13,6,2.3),rect(2,19,6,2.3)]
def rail():
    return plate(16,148,dot(8,8,2.4),dot(8,143,2.4),
                 *[rect(6.2,y-124-4,3.6,8) for y in rows])
# Spacer stack for M2 clamp bars and replaceable sensor carriers.
spacer=plate(15,15,dot(7.5,7.5,2.4))
strap=plate(38,23,*slots(19,11.5,17))
shelf=[unary_union([rect(0,3,36,16),rect(3,0,9,4),rect(24,0,9,4)]),dot(18,13,3)]
test=plate(172,95,rect(29,4,112,87),*[dot(22+i,14+j,3.5) for i in (0,126.2) for j in (0,65.65)])
gauge=plate(172,40,*motor(24,18),dot(60,18,12.4),dot(84,18,5.2),
           *[rect(118,y,30.5,h) for y,h in [(6,2.9),(16,3.05),(26,3.2)]])
from shapely.affinity import rotate
def turned(part):
    return [translate(rotate(poly,90,origin=(0,0)),282,0) for poly in part]
jobs={'00_fit':(600,400,[('T',6,297,test),('tab',186,297,plate(30,42)),('U',226,297,gauge)])}
jobs['01_walls']=(600,400,[('A',6,7,front),('B',300,7,rear)])
jobs['02_sides']=(600,400,[('C',6,6,turned(side())),('D',300,6,turned(side())),('E',6,204,floor),('H',300,204,base)])
jobs['03_decks']=(600,400,[('F',6,7,rim),('G',6,208,flap),('J',300,7,lid),
 ('R1',300,232,rail()),('R2',322,232,rail()),('L1',346,232,shelf),('L2',390,232,shelf),
 ('K1',438,232,arm),('K2',474,232,arm)]+[('P',346+20*(i%8),277+20*(i//8),spacer) for i in range(16)]+
 [('S',346+45*(i%5),323+30*(i//5),strap) for i in range(6)])
def export(name,job):
    w,h,pieces=job
    canvas=rect(0,0,w,h)
    outer=[]
    paths=[]
    preview=Image.new('RGB',(w*2,h*2),'#faf7ef')
    draw=ImageDraw.Draw(preview)
    for label,x,y,part in pieces:
        shape,*holes=[translate(i,x,y) for i in part]
        assert canvas.contains(shape) and shape.is_valid
        assert all(shape.distance(other)>=3 for other in outer),label
        outer.append(shape)
        for i,hole in enumerate(holes):
            assert shape.contains(hole) and shape.boundary.distance(hole)>.7,label
            assert all(hole.distance(other)>.7 for other in holes[:i]),label
        paths.extend(holes+[shape])
        for p in part:
            pts=[((a+x)*2,(b+y)*2) for a,b in p.exterior.coords]
            draw.polygon(pts,fill='#e2edec' if p==part[0] else 'white',outline='#11566a')
        draw.text((x*2+5,y*2+3),label,fill='#9b371b',font=ImageFont.truetype('arial.ttf',17))
    preview.save(out/(name+'_MAP.png'))
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><g fill="none" stroke="#ff0000" stroke-width="0.01">']
    dxf=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1015','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
    for p in paths:
        pts=list(p.exterior.coords)[:-1]
        svg.append('<polygon points="'+' '.join(f'{a:.4f},{b:.4f}' for a,b in pts)+'"/>')
        dxf.extend(['0','LWPOLYLINE','100','AcDbEntity','8','0','62','1','100','AcDbPolyline','90',str(len(pts)),'70','1'])
        for a,b in pts:dxf.extend(['10',f'{a:.4f}','20',f'{h-b:.4f}'])
    (out/(name+'.svg')).write_text('\n'.join(svg+['</g></svg>']))
    (out/(name+'.dxf')).write_text('\n'.join(dxf+['0','ENDSEC','0','EOF'])+'\n')
    print(name,len(pieces),len(paths))
for _,x,y,p in jobs['01_walls'][2]:
    for _,u,v,q in jobs['00_fit'][2]:assert translate(p[0],x,y).distance(translate(q[0],u,v))>=3
for job,data in jobs.items():export(job,data)
# Verify nominal latch sweep. Lid tab x=147..179, thickness 3, shaft at 136.
for i in range(181):
    a=radians(i/2)
    for l,r,b,t in [(-5,5,-5,27),(5,21,18.5,27)]:
        corners=[(136+x*cos(a)-z*sin(a),-14+x*sin(a)+z*cos(a)) for x in (l,r) for z in (b,t)]
        assert not Polygon(corners).convex_hull.intersects(box(147,0,179,3))
        if i>=150:assert max(x for x,z in corners)<147
# Rigid envelopes. y increases toward the rear, z up, top of wall z=0.
# Axis at rear lower corner. Check projected shapes only where x ranges overlap.
def lift(profile,deg,pivot):
    return rotate(profile,-deg,origin=pivot)
outer=rect(0,0,196,3)
tongue=rect(-18,0,18,3)
inner=rect(38,-36,143,3)
sensor=rect(78,-50,40,14)
servo=rect(-3,-25,33,23) # conservative body incl. strain relief to depth 30
load=rect(44,-110,120,40)
min_gap=[999]*5
for i in range(181):
    angle=i*.5
    j=lift(outer,angle,(196,0))
    t=lift(tongue,angle,(196,0))
    g=lift(inner,angle,(181,-36))
    a=lift(sensor,angle,(181,-36))
    up=lift(outer,90,(196,0))
    checks=[g.distance(servo),g.distance(up),a.distance(load),j.distance(servo),t.distance(servo)]
    min_gap=[min(u,v) for u,v in zip(min_gap,checks)]
    assert all(d>0 for d in checks)
    assert a.distance(rect(0,-39,45,3))>0 and a.distance(rect(175,-39,21,3))>0
    # Released arm is entirely left of the tongue and stands in front of the main lid.
    assert j.bounds[0]>=-1e-6
    if i==1:assert t.intersects(rect(-11,4.5,3,8.5))
print("sweep mm (G/motor, G/J90, sensor/load, J/motor, tab/motor)",min_gap)
# A-front local XY. Rear hardware and tool clearance before installing electronics.
keepouts=[rect(23.52,144.62,192.96,110.76),rect(196,256,36,3),dot(249,212,24),
          rect(275,253,6,12),rect(0,275,284,3),rect(281,0,3,282),dot(214,265,5)]
for dia in (20,32):
    gap=min(dot(252,245,dia).distance(obj) for obj in keepouts)
    print("key",dia,"gap",round(gap,2))
    assert gap>0
# independent layers: LCD/Pi in first 85 mm, controller and breadboard aft.
assert rect(24,3,193,85).distance(rect(12,103,245,70))>=10
for x in boss:
    for left in (12,196):assert rect(x-8,124,16,148).distance(rect(left,256,36,3))>0
for deg in (80,85,90,105):
    moved=lift(outer,deg,(196,0))
    print("J angle",deg,"G clearance",round(min(lift(inner,k/2,(181,-36)).distance(moved) for k in range(181)),2))
# Optional external stay, side pivot at y=115 and 16 below top; J anchor 80 from rear.
from math import hypot
print("105 stay",hypot(81-80*cos(radians(105)),16+80*sin(radians(105))))
for i in range(211):
    j=lift(outer,i/2,(196,0))
    assert j.distance(servo)>0
print('G beyond vertical',[(angle,round(lift(inner,angle,(181,-36)).distance(lift(outer,105,(196,0))),2)) for angle in (92,95,98,100,102,105)])
for i in range(191):
    assert lift(inner,i/2,(181,-36)).distance(lift(outer,105,(196,0)))>5
assert min(boss)>39 and max(boss)<201
assert abs(boss[1]-boss[0]-126.2)<.001
assert abs(rows[1]-rows[0]-65.65)<.001
with ZipFile(root/'nova3.zip','w',ZIP_DEFLATED) as z:
    for job in jobs:
        for ext in ['.svg','.dxf','_MAP.png']:
            path=out/(job+ext)
            z.write(path,('MAP' if ext.endswith('png') else ext[1:].upper())+'/'+path.name)
    guide=(root/'README.md').read_text(encoding='utf-8')
    guide=guide.replace('](nova3/','](MAP/').replace('[整包下載](nova3.zip) · [出圖程式](nova3.py) · [實驗手冊](../../../03_Project/manual/manual2.pdf)。','').replace('[UNO 韌體](../../../03_Project/src/doorbell/doorbell.ino)','UNO 韌體')
    z.writestr('README.md',guide)
