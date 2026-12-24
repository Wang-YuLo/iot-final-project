"""One large flowchart with every branch, four 16:9 areas so that a slide can zoom into each.  python draw.py"""
from pathlib import Path
from html import escape
G,PALE,TINT,INK,SUB,RED="#00693e","#f1f4f2","#dfe7e2","#141414","#5a5f5c","#c8202f"
OUT=Path(__file__).resolve().parent;b=[];ox=oy=0
def text(x,y,t,size,fill=INK,w=700,a="middle"):b.append(f'<text x="{x+ox}" y="{y+oy}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{escape(t)}</text>')
def lines(x,y,ls,fill,sizes):
    gap=[s*1.32 for s in sizes];top=y-sum(gap)/2
    for t,s,g,i in zip(ls,sizes,gap,range(9)):
        top+=g;text(x,top-s*.3,t,s,fill,700 if i==0 or s>=34 else 400)
def box(x,y,ls,w=270,h=150,kind="step"):
    f,l,c={"step":(G,G,"#fff"),"bad":("#fff",RED,RED),"fix":("#fff",G,G)}[kind]
    b.append(f'<rect x="{x-w/2+ox}" y="{y-h/2+oy}" width="{w}" height="{h}" fill="{f}" stroke="{l}" stroke-width="4"/>')
    n=len(ls);lines(x,y,ls,INK if kind!="step" else c,[36]+[28]*(n-1))
    if kind!="step":b[-n]=b[-n].replace(INK,c)
def ask(x,y,ls,w=300,h=230):
    b.append(f'<path d="M{x-w/2+ox} {y+oy}L{x+ox} {y-h/2+oy}L{x+w/2+ox} {y+oy}L{x+ox} {y+h/2+oy}Z" fill="#fff" stroke="{G}" stroke-width="5"/>')
    lines(x,y,ls,INK,[34]*len(ls))
def go(pts,label="",lx=0,ly=0,bad=False,main=True):
    c=RED if bad else G;d="M"+"L".join(f"{x+ox} {y+oy}" for x,y in pts)
    b.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{7 if main and not bad else 4}" marker-end="url(#{"r" if bad else "g" if main else "s"})"/>')
    if label:text(lx,ly,label,30,c)
def area(x,y,n,title,fill):
    global ox,oy
    ox,oy=x,y;b.append(f'<rect x="{x}" y="{y}" width="1600" height="900" fill="{fill}"/>');text(60,100,f"{n}  {title}",60,G,900,"start")
M=330;E=665
area(0,0,1,"選件與按鈴","#fff");area(1600,0,2,"簽名與掃描",PALE);area(1600,900,3,"放入物品","#fff");area(0,900,4,"上鎖與取件",PALE)

ox,oy=0,0
box(175,M,("送貨員選件",),250);ask(480,M,("派給他","的嗎？"));box(790,M,("門口按鈴","住戶手機通知"),240)
box(1085,M,("住戶核對","件號、寄件人","門口即時影像"),250,170);ask(1395,M,("要收嗎？",),280)
go([(300,M),(326,M)]);go([(630,M),(666,M)],"是",648,M-24);go([(910,M),(956,M)]);go([(1210,M),(1251,M)])
box(480,E,("不能投遞","沒有派件紀錄","或地址不符"),270,170,"bad");go([(480,447),(480,576)],"否",512,520,True)
box(935,E,("逾時失效","180 秒內","沒完成簽名和掃描"),300,170,"bad");go([(790,407),(790,500),(935,500),(935,576)],"太久沒動作",1030,540,True)
box(1395,E,("住戶拒收","送貨員帶回郵件"),290,150,"bad");go([(1395,447),(1395,586)],"否",1427,520,True)
go([(935,752),(935,810),(175,810),(175,409)],"重新選件",560,797,main=False)

ox,oy=1600,0
box(190,M,("住戶簽名","手機金鑰一起簽"),270);ask(505,M,("是住戶","的金鑰嗎？"),310);box(825,M,("門口顯示","QR Code","只能用一次"),240,180)
box(1105,M,("送貨員掃描",),240);ask(1410,M,("人對、碼","沒用過？"),310)
go([(325,M),(346,M)]);go([(660,M),(701,M)],"是",681,M-24);go([(945,M),(981,M)]);go([(1225,M),(1251,M)])
go([(-65,M),(51,M)],"要收",-5,M-24)
box(505,E,("擋下","金鑰不是住戶手機的","箱子不動"),320,170,"bad");go([(505,447),(505,576)],"否",537,520,True)
box(1105,E,("擋下","這件不是派給他，","或碼已經用過","箱子不動"),300,200,"bad");go([(1330,388),(1330,E),(1259,E)],"否",1300,530,True)
go([(345,E),(190,E),(190,409)],"真的住戶再簽",190,E+42,main=False)

# flow continues downwards, then to the left
go([(1410,447),(1410,1149)],"是",1448,840)
ox,oy=1600,900
box(1410,M,("開鎖","先確認箱內是空的"),290);box(1035,M,("放入物品","開外門、開內蓋","放好後關內蓋"),290,180);ask(660,M,("光線被","擋住了嗎？"),320);box(270,M,("確認有東西","請關外門"),270)
go([(1265,M),(1188,M)]);go([(890,M),(828,M)]);go([(500,M),(413,M)],"是",458,M-24)
box(1410,E,("不開鎖","箱內已經有東西","或蓋子沒關好","流程暫停，亮紅燈"),290,200,"bad");go([(1410,407),(1410,561)],"不是",1455,510,True)
box(660,E,("沒有偵測到物品","蜂鳴器響","螢幕請你重新放入"),340,170,"bad");go([(660,447),(660,576)],"否",692,520,True)
go([(832,E),(1035,E),(1035,424)],"重新放一次",955,E+42,main=False)
box(215,E,("沒放就關外門","不會上鎖"),290,150,"bad");go([(488,E),(364,E)],"",0,0,True)

go([(133,M),(-51,M)])
ox,oy=0,900
box(1415,M,("關上外門",),250);ask(1080,M,("蓋子都","關好了？"),300);box(755,M,("自動上鎖",),230);box(455,M,("投遞完成","亮綠燈","住戶收到郵戳"),260,170);box(150,M,("住戶取件","用鑰匙打開"),230)
go([(1290,M),(1234,M)]);go([(930,M),(874,M)],"是",902,M-24);go([(640,M),(589,M)]);go([(325,M),(269,M)])
box(1130,E,("流程暫停","亮紅燈、蜂鳴器響","手機顯示要檢查箱子"),360,170,"bad");go([(1080,447),(1080,576)],"否",1112,520,True)
go([(1670,E),(1314,E)],"超過 90 秒也會",1440,E-24,True)
box(735,E,("用鑰匙重設","打開檢查、清空"),270,150,"fix");go([(950,E),(874,E)],main=False)
box(330,E,("自動上鎖，回到待機","兩個蓋子關好","而且箱內是空的"),380,170,"fix");go([(600,E),(524,E)],main=False);go([(150,407),(150,500),(330,500),(330,576)],main=False)

def mark(i,c,n):return f'<marker id="{i}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="{n}" markerHeight="{n}" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3200 1800" width="3200" height="1800" font-family="\'Noto Sans JP\',\'Noto Sans TC\',sans-serif"><defs>{mark("g",G,3.4)}{mark("s",G,5)}{mark("r",RED,5)}</defs>'+"".join(b)+"</svg>")
if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    (OUT/"流程圖.svg").write_text(svg,encoding="utf-8",newline="\n")
    with sync_playwright() as p:
        e=p.chromium.launch(channel="msedge");g=e.new_page(viewport=dict(width=3200,height=1800),device_scale_factor=2);g.set_content(f'<body style="margin:0">{svg}');g.screenshot(path=str(OUT/"流程圖.png"));e.close()
