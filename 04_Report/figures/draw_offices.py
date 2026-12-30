"""Draw 08_post_offices: how many post offices never open while a working resident is free.
Free means outside weekdays 08:00-18:00. From Chunghwa Post open data set 5950, read on 2026-12-30:
991 of the 1264 offices with listed hours, and all 30 in the mountain townships.  python draw_offices.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RED,REST,INK,SUB="#c8202f","#cfd5d2","#141414","#5a5f5c"
plt.rcParams.update({"font.family":"Arial","svg.fonttype":"none"})
fig,axes=plt.subplots(1,2,figsize=(3.5,2.75))
for ax,(name,part,whole) in zip(axes,[("All of Taiwan",991,1264),("Mountain townships",30,30)]):
    share=round(100*part/whole)
    for i in range(100):
        ax.add_patch(plt.Rectangle((i%10+.08,9-i//10+.08),.84,.84,color=RED if i<share else REST,linewidth=0))
    ax.set_xlim(0,10);ax.set_ylim(0,10);ax.set_aspect("equal");ax.axis("off")
    ax.text(0,12.3,f"{share}%",fontsize=22,fontweight="bold",color=INK,va="center")
    ax.text(0,10.6,name,fontsize=8.5,color=SUB,va="center")
fig.subplots_adjust(left=.02,right=.98,top=.80,bottom=.17,wspace=.12)
fig.text(.02,.105,"■",color=RED,fontsize=10);fig.text(.075,.11,"Never open while the resident is off work",fontsize=8,color=INK)
fig.text(.02,.025,"■",color=REST,fontsize=10);fig.text(.075,.03,"Open at least some of that time, mostly Saturday 9-12",fontsize=8,color=INK)
here=Path(__file__).resolve().parent
for ext in ("png","svg"):fig.savefig(here/f"08_post_offices.{ext}",dpi=300)
