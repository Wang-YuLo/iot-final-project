"""Fill the group's deck: a map of circles, zoom into each one (Morph).  python build_pptx.py <title deck> <out>
Order: news, need, class demo, then the map and the other topics."""
import sys,copy
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Inches as I,Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import PP_ALIGN as A,MSO_ANCHOR as V
F=Path(__file__).resolve().parent.parent;W,H=13.333,7.5
G,ROAD,RED,INK,SUB,PALE,WH="00693E","2F8A62","C8202F","141414","5A5F5C","F1F4F2","FFFFFF"
MORPH='<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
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
PILL,CIRC,TOPIC=[],[],{}
def finish(s,color,move=True):
    s.background.fill.solid();s.background.fill.fore_color.rgb=C.from_string(color)
    e=s._element;m=e.find("{*}clrMapOvr");move and (m if m is not None else e.cSld).addnext(etree.fromstring(MORPH));order.append(s) if s not in order else None
# ---- the map: circles on a winding road
TOP=[("Need","沒人在家，簽名被冒用"),("Approach","簽名變成開箱的 QR Code"),("Benefit","不用再跑郵局"),("Competition","和別人差在哪"),("Design","怎麼做的、怎麼跑"),("Plan","做到哪、下一步"),("Valuation","對誰有用"),("Resource","用了什麼")]
def link(s,x,y,w,h):
    q=shape(s,x,y,w,h,WH,"放大",1);c=q._element.spPr.find(".//{*}srgbClr");etree.SubElement(c,"{http://schemas.openxmlformats.org/drawingml/2006/main}alpha").set("val","0");return q
def pill(s,dark=False,label="回地圖",to=None,x=11.75,y=.2):
    q=shape(s,x,y,1.3,.46,WH if dark else G,"回到大圖",5);put(q.text_frame,label,15,G if dark else WH,True,A.CENTER);q.text_frame.vertical_anchor=V.MIDDLE;PILL.append((s,q,to))
D=1.75;POS=[(1.75,1.9),(5.0,1.9),(8.3,1.9),(11.55,1.9),(11.55,5.0),(8.3,5.0),(5.0,5.0),(1.75,5.0)]
def world(s,k=1,cx=W/2,cy=H/2,labels=True):
    road=[];X=lambda x:(x-cx)*k+W/2;Y=lambda y:(y-cy)*k+H/2
    if labels:
        for i,(x,y,w,h) in enumerate(((1.75,1.77,9.8,.26),(11.42,3.82,.26,.5),(1.75,4.87,9.8,.26))):road.append(shape(s,x,y,w,h,ROAD,f"!!road{i}",1))
    for i,((x,y),(n,z)) in enumerate(zip(POS,TOP)):
        q=shape(s,X(x-D/2),Y(y-D/2),D*k,D*k,WH,f"!!c{i}");road.append(q);labels and CIRC.append((i,q))
        if labels:
            put(q.text_frame,n[0],60,G,True,A.CENTER);q.text_frame.vertical_anchor=V.MIDDLE
            T(s,x-1.6,y+.98,3.2,.5,n,24,WH,True,A.CENTER);T(s,x-1.6,y+1.45,3.2,.4,z,16,WH,False,A.CENTER)
    if not labels:
        t=s.shapes._spTree
        for j,q in enumerate(road):t.remove(q._element);t.insert(2+j,q._element)
def mapslide():
    s=pr.slides.add_slide(blank);world(s);finish(s,G);return s
def topic(i):
    s=S[i+1]
    for q in list(s.placeholders):
        if q.placeholder_format.type!=1 and q.placeholder_format.idx!=0:q._element.getparent().remove(q._element)
    q=s.shapes.title;q.left,q.top,q.width,q.height=I(.82),I(.35),I(11.5),I(1.15);world(s,10,*POS[i],labels=False);TOPIC[i]=s;pill(s);finish(s,WH);return s
def extra(t):
    s=pr.slides.add_slide(only);s.shapes.title.left,s.shapes.title.top,s.shapes.title.width,s.shapes.title.height=I(.82),I(.35),I(11.5),I(1.15);r=s.shapes.title.text_frame.paragraphs[0].add_run();r.text=t;font(r,44,G,True)
    finish(s,WH,False);return s
def note(s,x):s.notes_slide.notes_text_frame.text=x
# ---- 0 on screen while setting up: the class joins before the clock starts
s=pr.slides.add_slide(blank);finish(s,WH,False);order.insert(0,order.pop())
q=shape(s,.75,.75,6,6,PALE,"QR 位置",1);put(q.text_frame,"系統啟動後\n把 QR Code 貼在這裡",24,SUB,False,A.CENTER);q.text_frame.vertical_anchor=V.MIDDLE
T(s,7.35,.75,5.5,1.7,"請拿出手機\n先加入",46,G,True)
for i,(a,z) in enumerate((("掃描 QR Code",""),("選住戶或送貨員","送貨員再選一件郵件"),("不要關掉這一頁","等門鈴響"))):
    c=shape(s,7.35,3.0+i*1.3,.7,.7,G);put(c.text_frame,str(i+1),24,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,8.3,3.05+i*1.3,4.8,.6,a,28,INK,True);T(s,8.3,3.6+i*1.3,4.8,.5,z,20,SUB)
note(s,"請大家先加入，30 秒到就往下，不等所有人。貼好 QR Code 後先用自己的手機掃一次。")
# ---- 1 news
s=pr.slides.add_slide(blank);finish(s,WH,False)
c=shape(s,.92,.75,1.5,.6,RED,"新聞",1);put(c.text_frame,"新聞",24,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
T(s,2.65,.83,9,.5,"ETtoday　2026.11.02",22,SUB)
T(s,.92,1.5,11.6,1.1,"「我的包裹咧？」",60,INK,True)
T(s,.92,2.6,11.6,.6,"物流司機送貨「省一步」　買家查簽收紀錄氣炸提告",27,INK,True)
pic(s,"新聞_ETtoday_20261102.jpg",.92,3.35,w=5.9,alt="新聞配圖：包裹沒收到卻顯示本人簽收")
T(s,.92,6.75,5.9,.35,"圖：ETtoday（AI 協作圖／記者黃宥寧製作）",13,SUB)
for i,(a,z,k) in enumerate((("包裹","沒有送到",INK),("簽收紀錄","本人簽收",INK),("簽名","司機自己簽的",RED))):
    T(s,7.3,3.3+i*1.1,5.2,.4,a,18,SUB,True);T(s,7.3,3.62+i*1.1,5.4,.75,z,36,k,True)
T(s,7.3,6.62,5.6,.6,"今年 4 月 10 日，新北汐止\n司機坦承犯行，檢察官給予緩起訴 1 年",14,SUB)
note(s,"今年四月，一位買家一直等不到包裹。去查紀錄，系統寫「本人簽收」。但簽名是司機自己簽的，包裹也不見了。")
# ---- 2 need
s=S[1]
for q in list(s.placeholders):
    if q.placeholder_format.idx!=0:q._element.getparent().remove(q._element)
q=s.shapes.title;q.left,q.top,q.width,q.height=I(.82),I(.35),I(11.5),I(1.15);TOPIC[0]=s;finish(s,WH,False)
for x,a,z,n,k in((.92,"別人不能代簽","簽名要能證明是本人，\n不是誰畫一筆都算數","新聞裡的簽名，系統照收",RED),(7.1,"不在家也能簽","沒人在家簽收，\n掛號最多在郵局等 15 天","上班的人要自己找時間去領",G)):
    T(s,x,2.0,5.6,1.2,a,50,k,True);T(s,x,3.4,5.5,1.4,z,30,INK,True);T(s,x,4.9,5.5,.6,n,22,SUB)
T(s,.92,6.75,11.6,.4,"來源：ETtoday 2026-11-02；郵件處理規則第 48、50 條",14,SUB)
note(s,"所以有兩個需求：本人不在家也要能簽，而且別人不能代簽。我們直接試給大家看。")
# ---- 3 demo, 4 reveal
def shots(s,ls):
    for i,(f,a,z,k) in enumerate(ls):
        x=.92+i*2.95;T(s,x,1.5,2.85,.45,a,22,k,True);T(s,x,1.95,2.85,.45,z,17,SUB);q=pic(s,f"screens/{f}.png",x,2.5,w=2.45,alt=a);v=1-4.65/(2.45*q.image.size[1]/q.image.size[0]);q.crop_bottom=v;q.height=I(4.65)
s=extra("Demo：你能代簽嗎？");shots(s,[("全班_1_選身分","1 加入","掃描 QR Code，選身分",G),("住戶_2_簽名","2 門鈴響，簽名","每個住戶都可以簽",G),("送貨員_2_掃描","3 掃描 QR Code","每個送貨員都可以掃",G),("送貨員_3_已送出","4 等結果","箱子只會為一組人打開",G)])
note(s,"簡報停在這一頁，按 Alt+Tab 切到戰情室。在戰情室各點一個住戶和送貨員的號碼，再按門口的門鈴。東西放好、上鎖後，每支手機會同時揭曉真假。揭曉後先開「簽名給誰看」，點左邊再點右邊，之後 Alt+Tab 回簡報，按下一頁。箱子的鑰匙等這些都做完再轉。")
s=extra("揭曉：為什麼只有一組打得開");shots(s,[("揭曉_假住戶","假住戶","簽得再像，金鑰不對",RED),("揭曉_真住戶","真住戶","金鑰是登記過的那一把",G),("揭曉_假送貨員","假送貨員","這件不是派給他",RED),("揭曉_真送貨員","真送貨員","這件派給他",G)])
note(s,"大家簽的名字可以一模一樣，但伺服器認的是手機裡的金鑰。掃到同一個 QR Code 也沒用，因為那件不是派給他。")
# ---- 5 flowchart
LIGHT="F3F8F5"
def cam(s,x=1760,y=990,k=1):
    q=W/3520*k;return pic(s,"flowchart/流程圖.png",W/2-x*q,H/2-y*q,W*k,H*k,"!!flow","完整流程圖")
CELL=[(880,495),(2640,495),(2640,1485),(880,1485)]
full=pr.slides.add_slide(blank);cam(full);finish(full,LIGHT);ls=[]
for x,y in CELL:
    s=pr.slides.add_slide(blank);cam(s,x,y,2.5);pill(s,False,"看全圖",full);finish(s,LIGHT);ls.append((x,y,s))
for x,y,s in ls:link(full,(x-880)*W/3520,(y-495)*W/3520,W/2,H/2).click_action.target_slide=s
pill(full,x=6.02,y=3.55)
s=pr.slides.add_slide(blank);cam(s);pill(s,x=6.02,y=3.55);finish(s,LIGHT)
HOME=mapslide()
s=topic(1)
for x,w,n,a,z,f,h in ((.92,3.2,1,"住戶用手機簽名","看門口影像，確認後才簽","screens/住戶_2_簽名.png",3.75),(4.75,3.9,2,"門口出現 QR Code","只能用一次，180 秒內有效","screens/門口_3_QR.png",0),(9.25,3.2,3,"箱子開一次","放好東西，自動上鎖","screens/門口_5_關門.png",0)):
    c=shape(s,x,1.65,.62,.62,G);put(c.text_frame,str(n),22,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,x,2.4,3.9,.5,a,26,INK,True);T(s,x,2.92,3.9,.4,z,17,SUB)
    if h:pic(s,f,x,3.5,h=h,alt=a)
    else:pic(s,f,x,3.5,w=4.1 if n==2 else 3.4,alt=a)
s=topic(2);q=pic(s,"slides_zh/06_使用前後.png",1.85,1.45,w=9.6,alt="使用前後比較");q.crop_top=.09;q.crop_bottom=.012;q.height=I(5.4*.898)
q.top=I(1.65)
s=topic(3)
rows=[("","住戶不在家","送貨員怎麼開箱","每一件的本人簽名"),("Ring","可代為應答","沒有開箱","未提到"),("Amazon Key","可以收","一次性車庫存取","未提到"),("群睿 SS2508-BOX","網頁通知","掃 QR Code、輸入密碼","未提到"),("Yale 包裹箱","可以收","一次性密碼","未提到"),("我們","看影像、簽名","簽名產生的 QR Code","有，綁定件號和時間")]
tb=s.shapes.add_table(6,4,I(.92),I(1.65),I(11.5),I(4.7)).table;tb.horz_banding=False
for j,w in enumerate((2.6,2.5,3.5,2.9)):tb.columns[j].width=I(w)
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        c=tb.cell(i,j);c.fill.solid();us=i==5;c.fill.fore_color.rgb=C.from_string(G if us else PALE if i==0 else WH);c.vertical_anchor=V.MIDDLE;p=c.text_frame.paragraphs[0];q=p.add_run();q.text=v;font(q,20,WH if us else G if i==0 or j==0 else INK,us or i==0 or j==0)
T(s,.92,6.65,11.5,.5,"「未提到」指產品公開說明沒寫到。我們沒有實際測試這些產品。",14,SUB)
s=topic(4);T(s,3.55,.62,7.5,.7,"系統硬軟體架構",30,INK,True);q=pic(s,"slides_zh/08_系統硬軟體架構.png",1.17,1.5,w=11,alt="系統硬軟體架構");q.crop_top=.09;q.crop_bottom=.012;q.height=I(11*9/16*.898)
for f in("02_箱子的裝置","03_網路與閘道","07_多箱與MQTT","04_開箱前三道檢查","05_一次投遞流程"):
    s=pr.slides.add_slide(blank);pic(s,f"slides_zh/{f}.png",0,0,W,H,alt=f);pill(s);finish(s,WH,False)
s=extra("不是送貨員也能用：訪客按鈴");pill(s)
for i,(a,z) in enumerate((("訪客按鈴","不用先選件"),("住戶看即時影像","60 秒內決定"),("用手機開門","也要登記過的手機簽章"),("放東西、上鎖","和包裹走同一套檢查"))):
    c=shape(s,.92,1.75+i*1.28,.7,.7,G);put(c.text_frame,str(i+1),24,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,1.9,1.68+i*1.28,5.2,.5,a,28,INK,True);T(s,1.9,2.2+i*1.28,5.2,.4,z,18,SUB)
q=pic(s,"screens/訪客_1_住戶決定.png",8.1,1.5,h=5.75,alt="住戶決定要不要開門")
s=extra("簽名給誰看");pill(s)
for x,f,a,z in((.92,"送貨員手機_1_看到浮水印簽名","做法一：看到簽名","蓋上件號和日期，不能拿去用在別件"),(7.0,"送貨員手機_2_只看到驗證結果","做法二：只看到結果","送貨員拿不到簽名圖")):
    T(s,x,1.55,5.6,.6,a,30,G,True);T(s,x,2.15,5.6,.5,z,19,SUB);q=pic(s,f"screens/{f}.png",x,2.75,w=4.3,alt=a);q.crop_bottom=1-4.4/(4.3*2400/1170);q.height=I(4.4)
s=topic(5);r=shape(s,1.9,2.55,9.6,.2,"DFE7E2",kind=1)
for i,(a,z,done) in enumerate((("遠端簽收","住戶遠端簽名\n送貨員看到\n浮水印簽名",1),("保護簽名","送貨員只看到\n驗證結果",1),("擋下冒用","假住戶、假送貨員\n都打不開",1),("下一步","暫停時再請住戶同意\n整棟共用收件箱\n貨到付款",0))):
    x=.92+i*2.95;c=shape(s,x+.65,1.95,1.4,1.4,G if done else ROAD);put(c.text_frame,str(i+1) if done else "+",40,WH,True,A.CENTER);c.text_frame.vertical_anchor=V.MIDDLE
    T(s,x,3.65,2.75,.6,a,28,G,True,A.CENTER);T(s,x,4.35,2.75,1.8,z,20,INK,False,A.CENTER);T(s,x,6.1,2.75,.4,"已完成" if done else "還沒做",18,G if done else SUB,True,A.CENTER)
s=topic(6)
for x,a,z in((.92,"住戶","不用趕回家等，\n也不用跑郵局"),(7.0,"送貨員","一次送完，\n不用再跑第二趟")):
    T(s,x,1.9,3.8,1,a,48,G,True);T(s,x,3.0,3.8,1.6,z,28,INK,True)
T(s,.92,5.5,11.5,.9,"簽名不只留下紀錄，也是打開箱子的條件",32,G,True)
s=topic(7)
for x,a,z in((.92,"硬體","Arduino UNO R3\nRaspberry Pi 4\n7 吋觸控螢幕、相機\nSG90 馬達、光感測器\n雷射切割箱"),(5.0,"軟體","C++、Python、JavaScript\nMosquitto（MQTT）\nFlask、SQLite\nCloudflare Tunnel"),(9.1,"AI 工具","Claude Code\nCodex\n用來寫程式、畫圖、\n整理文件")):
    T(s,x,1.75,3.8,.7,a,34,G,True);T(s,x,2.65,3.8,3.6,z,23)
s=extra("參考資料");pill(s)
T(s,.92,1.6,11.6,5.4,"1. 郵件處理規則第 48、50 條\nhttps://law.moj.gov.tw/LawClass/LawAll.aspx?PCode=K0050021\n2. ETtoday，物流司機偽造收件人電子簽名，2026-11-02\nhttps://www.ettoday.net/news/20261102/3264586.htm\n3. Ring, Alexa+ Greetings\nhttps://ring.com/support/articles/kc57h/alexa-plus-greetings\n4. Amazon, Key In-Garage Delivery\nhttps://www.aboutamazon.com/news/amazon-prime/what-is-amazon-key-in-garage-delivery\n5. 群睿 SS2508-BOX\nhttps://www.gainwise.com.tw/zh-TW/product/SS2508-BOX.html\n6. Yale, Smart Delivery Box FAQ\nhttps://support.shopyalehome.com/en_us/delivery-box-faq-BJ6QfZxHD",17)
m=HOME
for i,q in CIRC:q.click_action.target_slide=TOPIC[i]
for s,q,to in PILL:q.click_action.target_slide=to or m
# what the teacher asked for first, spare pages last and hidden
order=[order[i] for i in (1,2,3,0,4,5,16,17,19,6,7,8,9,10,11,12,13,14,15,24,25,26,27,18,20,21,22,23)]
SEC=[10,30,20,30,150,20,30,15,20,10,10,10,10,10,2,5,5,20,20,15,10,10,0]+[0]*5
assert len(SEC)==len(order),len(order)
for s,x in zip(order,SEC):
    n=s.notes_slide.notes_text_frame;n.text=(f"【約 {x} 秒】" if x else "【備用，被問到再講】" if order.index(s)>22 else "")+(n.text or "")
print("total",sum(SEC))
for s in order[23:]:s._element.set("show","0")
L=pr.slides._sldIdLst;by={pr.part.related_part(e.rId).slide.slide_id:e for e in list(L)}
for s in order:e=by[s.slide_id];L.remove(e);L.append(e)
pr.save(sys.argv[2])
