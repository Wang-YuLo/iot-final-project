"""Fill the group's deck: a map of circles, zoom into each one (Morph).  python build_pptx.py <title deck> <out>"""
import sys,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import maps
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Inches as I,Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import PP_ALIGN as A,MSO_ANCHOR as V
F=Path(__file__).resolve().parent.parent;W,H=13.333,7.5
G,ROAD,RED,INK,SUB,PALE,WH="00693E","2F8A62","C8202F","141414","5A5F5C","F1F4F2","FFFFFF"
MORPH='<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159 p14" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main"><p:transition spd="slow" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="1100"TIME><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"TIME><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
pr=Presentation(sys.argv[1]);S=list(pr.slides);blank=next(l for l in pr.slide_layouts if l.name in("空白","Blank"));only=next(l for l in pr.slide_layouts if l.name in("只有標題","Title Only"))
order=[S[0]]
def font(r,z,c,b=False,f="Noto Sans JP"):
    r.font.size=Pt(z);r.font.bold=b;r.font.color.rgb=C.from_string(c);r.font.name=f;p=r._r.get_or_add_rPr();e=etree.SubElement(p,"{http://schemas.openxmlformats.org/drawingml/2006/main}ea");e.set("typeface",f)
def put(tf,ls,z,c,b,al):
    tf.word_wrap=True;tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    for i,l in enumerate(ls.split("\n")):
        q=tf.paragraphs[0] if i==0 else tf.add_paragraph();q.alignment=al;font(q.add_run(),z,c,b);q.runs[0].text=l
def T(s,x,y,w,h,ls,z=24,c=INK,b=False,al=A.LEFT,an=V.TOP):
    q=s.shapes.add_textbox(I(x),I(y),I(w),I(h));put(q.text_frame,ls,z,c,b,al);q.text_frame.vertical_anchor=an;return q
def shape(s,x,y,w,h,fill,name=None,kind=9):
    q=s.shapes.add_shape(kind,I(x),I(y),I(w),I(h));q.fill.solid();q.fill.fore_color.rgb=C.from_string(fill);q.line.fill.background();q.shadow.inherit=False
    if name:q.name=name
    return q
def pic(s,f,x,y,w=None,h=None,name=None,alt=""):
    q=s.shapes.add_picture(str(F/f),I(x),I(y),I(w) if w else None,I(h) if h else None)
    if name:q.name=name
    q._element.nvPicPr.cNvPr.set("descr",alt);return q
MAPS,TOPIC,PILL=[],{},[]
def finish(s,color,move=False):
    s.background.fill.solid();s.background.fill.fore_color.rgb=C.from_string(color)
    e=s._element;m=e.find("{*}clrMapOvr");move and (m if m is not None else e.cSld).addnext(etree.fromstring(MORPH.replace('TIME','')));order.append(s) if s not in order else None
# ---- camera: the map is one picture; moving, scaling and turning it is the camera
def cam(s,f,cw,name,x=None,y=None,a=0,k=1):
    q=W/cw;ch=cw*9/16;x,y=(cw/2,ch/2) if x is None else (x,y);r=math.radians(-a);dx,dy=(x-cw/2)*q*k,(y-ch/2)*q*k
    cx,cy=W/2-(dx*math.cos(r)-dy*math.sin(r)),H/2-(dx*math.sin(r)+dy*math.cos(r))
    p=pic(s,f,cx-W*k/2,cy-H*k/2,W*k,H*k,name);p.rotation=-a;p._element.getparent().remove(p._element);s.shapes._spTree.insert(2,p._element);return p
def link(s,x,y,w,h,name):
    q=shape(s,x,y,w,h,WH,name,1);c=q._element.spPr.find(".//{*}srgbClr");etree.SubElement(c,"{http://schemas.openxmlformats.org/drawingml/2006/main}alpha").set("val","0");return q
def mapslide():
    s=pr.slides.add_slide(blank);cam(s,"flowchart/地圖_主題.png",3200,"!!map");q=W/3200
    MAPS.append([link(s,(v[0]-230)*q,(v[1]-190)*q,460*q,520*q,"到 "+v[4]) for v in maps.TOPICS]);finish(s,G,True);return s
def pill(s,dark=False,label="回地圖",to=None):
    q=shape(s,11.75,.2,1.3,.46,WH if dark else G,"回到大圖",5);put(q.text_frame,label,15,G if dark else WH,True,A.CENTER);q.text_frame.vertical_anchor=V.MIDDLE;q.text_frame.word_wrap=False;PILL.append((s,q,to))
def into(s,i):
    v=maps.TOPICS[i];q=shape(s,-.05,-.05,W+.1,H+.1,WH,"白底",1);q._element.getparent().remove(q._element);s.shapes._spTree.insert(2,q._element);cam(s,"flowchart/地圖_主題.png",3200,"!!map",*v[:3],k=5);TOPIC[i]=s;pill(s)
def topic(i):
    if i:mapslide()
    s=S[i+1]
    for q in list(s.placeholders):
        if q.placeholder_format.type!=1 and q.placeholder_format.idx!=0:q._element.getparent().remove(q._element)
    q=s.shapes.title;q.left,q.top,q.width,q.height=I(.82),I(.35),I(11.5),I(1.15);into(s,i);finish(s,WH,True);return s
def extra(t):
    s=pr.slides.add_slide(only);s.shapes.title.left,s.shapes.title.top,s.shapes.title.width,s.shapes.title.height=I(.82),I(.35),I(11.5),I(1.15);r=s.shapes.title.text_frame.paragraphs[0].add_run();r.text=t;font(r,44,G,True)
    pill(s);finish(s,WH);return s
mapslide()
s=topic(0)
T(s,.92,1.7,5.4,1.9,"15 天",110,G,True);T(s,.92,3.95,5.3,1.6,"沒人在家簽收，\n掛號最多在郵局等 15 天",28,INK,True);T(s,.92,5.25,5.3,1,"上班的人要自己找時間去領",22,SUB)
T(s,7.1,1.7,5.6,1.9,"代簽",110,RED,True);T(s,7.1,3.95,5.4,1.6,"物流司機沒把貨送到，\n自己偽造收件人的電子簽名",28,INK,True);T(s,7.1,5.25,5.4,1,"2026 年 4 月，檢察官給予緩起訴",22,SUB)
T(s,.92,6.75,11.6,.4,"來源：郵件處理規則第 48、50 條；ETtoday 2026-11-02",14,SUB)
s=topic(1)
for x,w,n,a,z,f,h in ((.92,3.2,1,"住戶用手機簽名","看門口影像，確認後才簽","screens/住戶手機_2_核對與簽名.png",3.75),(4.75,3.9,2,"門口出現 QR Code","只能用一次，180 秒內有效","screens/門口螢幕_3_掃描開箱.png",0),(9.25,3.2,3,"箱子開一次","放好東西，自動上鎖","screens/門口螢幕_5_關外門.png",0)):
    c=shape(s,x,1.65,.62,.62,G);put(c.text_frame,str(n),22,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,x,2.4,3.9,.5,a,26,INK,True);T(s,x,2.92,3.9,.4,z,17,SUB)
    if h:pic(s,f,x,3.5,h=h,alt=a)
    else:pic(s,f,x,3.5,w=4.1 if n==2 else 3.4,alt=a)
s=topic(2);q=pic(s,"slides_zh/06_使用前後.png",1.85,1.45,w=9.6,alt="使用前後比較");q.crop_top=.09;q.height=I(5.4*.91)
q.top=I(1.65)
s=topic(3)
rows=[("","住戶不在家","送貨員怎麼開箱","每一件的本人簽名"),("Ring","可代為應答","沒有開箱","未提到"),("Amazon Key","可以收","一次性車庫存取","未提到"),("群睿 SS2508-BOX","網頁通知","掃 QR Code、輸入密碼","未提到"),("Yale 包裹箱","可以收","一次性密碼","未提到"),("我們","看影像、簽名","簽名產生的 QR Code","有，綁定件號和時間")]
tb=s.shapes.add_table(6,4,I(.92),I(1.65),I(11.5),I(4.7)).table;tb.horz_banding=False
for j,w in enumerate((2.6,2.5,3.5,2.9)):tb.columns[j].width=I(w)
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        c=tb.cell(i,j);c.fill.solid();us=i==5;c.fill.fore_color.rgb=C.from_string(G if us else PALE if i==0 else WH);c.vertical_anchor=V.MIDDLE;p=c.text_frame.paragraphs[0];q=p.add_run();q.text=v;font(q,20,WH if us else G if i==0 or j==0 else INK,us or i==0 or j==0)
T(s,.92,6.65,11.5,.5,"「未提到」指產品公開說明沒寫到。我們沒有實際測試這些產品。",14,SUB)
s=topic(4);q=pic(s,"slides_zh/01_系統架構.png",1.7,1.6,w=9.9,alt="四層系統架構");q.crop_top=.08;q.height=I(9.9*9/16*.92)
for f in("02_箱子的裝置","03_網路與閘道","07_多箱與MQTT","04_開箱前三道檢查","05_一次投遞流程"):
    s=pr.slides.add_slide(blank);pic(s,f"slides_zh/{f}.png",0,0,W,H,alt=f);pill(s);finish(s,WH)
CELL=[(880,495),(2640,495),(2640,1485),(880,1485)]
full=pr.slides.add_slide(blank);cam(full,"flowchart/流程圖.png",3520,"!!flow");finish(full,G,True);ls=[]
for x,y in CELL:
    s=pr.slides.add_slide(blank);cam(s,"flowchart/流程圖.png",3520,"!!flow",x,y,0,3520/(1600*.88));pill(s,True,"看全圖",full);finish(s,G,True);ls.append((x,y,s))
for x,y,s in ls:link(full,(x-880)*W/3520,(y-495)*W/3520,W/2,H/2,"放大").click_action.target_slide=s
pill(full,True)
s=extra("Demo：請大家一起來騙它")
for x,f,a,z,c in((.92,"全班手機_3_假住戶被擋下","假住戶簽名","擋下",RED),(4.0,"全班手機_4_假送貨員被擋下","假送貨員掃 QR Code","擋下",RED),(7.08,"送貨員手機_1_看到浮水印簽名","真的，做法一","看到浮水印簽名",G),(10.16,"送貨員手機_2_只看到驗證結果","真的，做法二","只看到驗證結果",G)):
    T(s,x,1.55,2.95,.4,a,18,INK,True);T(s,x,1.92,2.95,.5,z,22,c,True);pic(s,f"screens/{f}.png",x,2.5,h=4.65,alt=a)
s=topic(5);r=shape(s,1.9,2.55,9.6,.2,"DFE7E2",kind=1)
for i,(a,z,done) in enumerate((("遠端簽收","住戶遠端簽名\n送貨員看到\n浮水印簽名",1),("保護簽名","送貨員只看到\n驗證結果",1),("擋下冒用","假住戶、假送貨員\n都打不開",1),("下一步","暫停時再請住戶同意\n整棟共用收件箱\n貨到付款",0))):
    x=.92+i*2.95;c=shape(s,x+.65,1.95,1.4,1.4,G if done else ROAD);put(c.text_frame,str(i+1) if done else "+",40,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,x,3.65,2.75,.6,a,28,G,True,A.CENTER);T(s,x,4.35,2.75,1.8,z,20,INK,False,A.CENTER);T(s,x,6.1,2.75,.4,"已完成" if done else "還沒做",18,G if done else SUB,True,A.CENTER)
s=topic(6)
for x,a,z in((.92,"住戶","不用趕回家等，\n也不用跑郵局"),(5.0,"送貨員","一次送完，\n不用再跑第二趟"),(9.1,"物流公司","每一件都有\n本人的簽收紀錄")):
    T(s,x,1.9,3.8,1,a,48,G,True);T(s,x,3.0,3.8,1.6,z,28,INK,True)
T(s,.92,5.5,11.5,.9,"簽名不只留下紀錄，也是打開箱子的條件",32,G,True)
s=topic(7)
for x,a,z in((.92,"硬體","Arduino UNO R3\nRaspberry Pi 4\n7 吋觸控螢幕、相機\nSG90 馬達、光感測器\n雷射切割箱"),(5.0,"軟體","C++、Python、JavaScript\nMosquitto（MQTT）\nFlask、SQLite\nCloudflare Tunnel"),(9.1,"AI 工具","Claude Code\nCodex\n用來寫程式、畫圖、\n整理文件")):
    T(s,x,1.75,3.8,.7,a,34,G,True);T(s,x,2.65,3.8,3.6,z,23)
mapslide()
s=extra("參考資料")
T(s,.92,1.6,11.6,5.4,"1. 郵件處理規則第 48、50 條\nhttps://law.moj.gov.tw/LawClass/LawAll.aspx?PCode=K0050021\n2. ETtoday，物流司機偽造收件人電子簽名，2026-11-02\nhttps://www.ettoday.net/news/20261102/3264586.htm\n3. Ring, Alexa+ Greetings\nhttps://ring.com/support/articles/kc57h/alexa-plus-greetings\n4. Amazon, Key In-Garage Delivery\nhttps://www.aboutamazon.com/news/amazon-prime/what-is-amazon-key-in-garage-delivery\n5. 群睿 SS2508-BOX\nhttps://www.gainwise.com.tw/zh-TW/product/SS2508-BOX.html\n6. Yale, Smart Delivery Box FAQ\nhttps://support.shopyalehome.com/en_us/delivery-box-faq-BJ6QfZxHD",17)
for m in MAPS:
    for i,q in enumerate(m):q.click_action.target_slide=TOPIC[i]
for s,q,to in PILL:q.click_action.target_slide=to or order[1]
L=pr.slides._sldIdLst;by={pr.part.related_part(e.rId).slide.slide_id:e for e in list(L)}
for s in order:e=by[s.slide_id];L.remove(e);L.append(e)
pr.save(sys.argv[2])
