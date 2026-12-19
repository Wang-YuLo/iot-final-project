#set document(title:"Remote Acknowledgment of Parcel Delivery", author:"Lin, Hang-Wu")
#let ink=rgb("#173349")
#let teal=rgb("#006b62")
#set page(paper:"a4",margin:(x:20mm,y:22mm),header:context [#text(9pt,fill:teal,weight:"bold")[INTRODUCTION TO IoT    /    PROJECT PROPOSAL] #h(1fr) #text(9pt)[NTU   ·   DEC 2026]],footer:context [#line(length:100%,stroke:0.5pt+teal) #text(size:9pt)[Lin, Hang-Wu   /   B09605011 #h(1fr) Remote receipt   ·   #counter(page).display() / 2]])
#set text(font:"Arial",size:11pt,fill:ink)
#set par(leading:0.62em)
#show heading.where(level:2): it=>block(above:14pt,below:6pt)[#text(14pt,fill:teal)[#it.body]]
#let panel(body)=block(fill:rgb("#e6f4ef"),width:100%,inset:12pt,radius:5pt,body)
#text(size:26pt,weight:"bold")[Remote parcel sign-off \
through a smart doorbell]
#v(5pt)
#text(size:11pt)[Lin, Hang-Wu   ·   B09605011   ·   December 19, 2026]
== The problem
A courier arrives at a home in Taiwan. The resident can answer the doorbell from work, but the shipment requires acknowledgment. Saying “you may open the box” before a parcel goes in leaves a question unanswered. What can the courier show the carrier if the box closes empty or the resident declines the delivery?

#panel[*Our question*  Can a resident authorize one deposit, check what happened at the box, and acknowledge that specific delivery while the courier is still present?]

We assume a participating carrier accepts remote acknowledgment for designated orders. A shipment requiring personal collection stays in the original workflow. Chunghwa Post distinguishes its own iBox service from private boxes. This experiment makes no change to postal procedures. #link("https://www.post.gov.tw/post/internet/Postal/index.jsp?ID=297&control_type=page&group_name=&news_cat=4&news_no=72980")[#text(fill:teal)[See the postal notice.]]
== Two decisions for one delivery
*1   Authorize access.* The courier selects an eligible test order and rings the physical bell. A resident sees the order, box ID and countdown on a phone. Approval permits one opening of the model box. The courier still has no receipt.

*2   Acknowledge the deposit.* After the lid opens, the parcel depresses a switch and the lid closes. Only then can the resident review the order, enter a test name and confirm acceptance. The carrier service issues a receipt code for that session. The courier submits it once to close the order.

If the box closes empty, the lid reopens before redemption, or time runs out, the service stops the transaction. The courier follows the carrier’s exception procedure. A resident who cannot respond still misses the handoff.
#pagebreak()
#text(size:23pt,weight:"bold")[What the prototype will test]
== What current products already do
#link("https://ring.com/support/articles/kc57h/alexa-plus-greetings")[*Ring with Alexa+*] can relay delivery instructions. #link("https://www.aboutamazon.com/news/amazon-prime/what-is-amazon-key-in-garage-delivery")[*Amazon Key*] verifies the parcel and driver location for garage access. Taiwan’s #link("https://www.gainwise.com.tw/zh-TW/product/SS2508-BOX.html")[*Gainwise SS2508-BOX*] supports QR-based access, authorized passwords and web notifications. Their published features motivate our comparison. We have not tested the products.

Our contribution is a rule for when the carrier may close a job. Opening permission, physical evidence and explicit acceptance must refer to the same delivery. Even a valid receipt for order A cannot close order B.
== System and trust boundary
#panel[*Arduino UNO*  Bell, lid switch, parcel switch and permission LED \
#text(fill:teal)[USB serial  ↔  Raspberry Pi 4  ↔  HTTP on an isolated LAN] \
*Python and SQLite*  Session checks, receipt service and event log \
*Two browser views*  Resident approval and courier redemption]

The Pi hosts a mock carrier and gives the two roles separate access codes. Each attempt has a random 128-bit session ID and a 120-second window from the bell press. The service computes an #link("https://www.rfc-editor.org/rfc/rfc2104")[HMAC-SHA256] over the version, box, order, session, acceptance and typed name. It accepts the code only once, while that session remains eligible.

The service controls the key. The code authenticates its decision, not the identity of a legal signer. The switch detects an object but cannot identify the parcel. The LED models a latch. The demo uses fictitious data, a trusted local network and no live logistics API.
== Evidence and trade-off
Replay each event log under three rules: close on authorization, close on detected deposit, or require remote acceptance and redemption. Test normal delivery, an empty close, refusal, timeout, a changed box and an old code. Count premature completions, successful eligible deliveries and time to completion. Record how often adding the second decision costs the courier extra waiting time.

*Decision criterion.* Reject every invalid test without blocking the normal path. A reduction in failed deliveries outside the lab would require a separate field study.
