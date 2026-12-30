"""Draw 08_pickup_hours: when someone away from 08:00 to 18:00 on weekdays can collect an item.
Hours come from Chunghwa Post open data set 5950, read on 2026-12-30.  python draw_pickup.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AWAY=(8,18)
GREY,GREEN,INK,SUB="#c9cecb","#00693e","#141414","#5a5f5c"
PANELS=[("Mountain post office\n(Jianshi, Hsinchu)",[(8.5,12),(13,16.5)],[],"0 h a week"),
        ("Office open on Saturday\n(Dongmen, Taipei)",[(8.5,17.5)],[(9,12)],"3 h a week"),
        ("Box at home\n(this project)",[(0,24)],"all","Any time at home")]
plt.rcParams.update({"font.family":"Arial","font.size":8,"svg.fonttype":"none"})
fig,axes=plt.subplots(1,3,figsize=(7.16,2.25),sharey=True)
for ax,(name,week,sat,total) in zip(axes,PANELS):
    for day in range(7):
        spans=week if day<5 else [(0,24)] if sat=="all" else sat if day==5 else []
        for a,b in spans:
            cuts=[(a,min(b,AWAY[0]),GREEN),(max(a,AWAY[0]),min(b,AWAY[1]),GREY),(max(a,AWAY[1]),b,GREEN)] if day<5 else [(a,b,GREEN)]
            for x,y,color in cuts:
                if y>x:ax.barh(day,y-x,left=x,height=.72,color=color,edgecolor="white",linewidth=.8)
    ax.set_title(name,fontsize=8.5,color=INK)
    ax.set_xlabel(total,fontsize=10,fontweight="bold",color=INK,labelpad=4)
    ax.set_xlim(0,24);ax.set_ylim(6.6,-.6)
    ax.set_xticks([0,8,12,18,24],["0","8","12","18","24"]);ax.set_yticks(range(7),"Mon Tue Wed Thu Fri Sat Sun".split())
    ax.tick_params(length=0,colors=SUB)
    ax.set_facecolor("#f6f8f7")
    for s in ax.spines.values():s.set_visible(False)
fig.legend([plt.Rectangle((0,0),1,1,color=c) for c in (GREEN,GREY)],["Can collect","Available, but the resident is away (weekdays 08:00-18:00)"],
           loc="lower center",ncol=2,frameon=False,fontsize=8)
fig.tight_layout(rect=(0,.08,1,1),w_pad=1.5)
here=Path(__file__).resolve().parent
for ext in ("png","svg"):fig.savefig(here/f"08_pickup_hours.{ext}",dpi=300)
