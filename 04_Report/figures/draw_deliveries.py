"""Draw 09_deliveries: the eight deliveries people made on 2026-12-24, from the server log (timing.py).  python draw_deliveries.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RED,INK,SUB="#c8202f","#141414","#5a5f5c"
STEPS=[("Resident signs","#00693e"),("Courier scans","#7fb59a"),("Item in, box locks","#cfd5d2")]
# bell to signature, signature to scan, scan to locked (seconds). The second one was not finished within 90 s of the scan.
RUNS=[(39.8,6.5,17.8),(25,8,90),(13.6,5.1,11.2),(17.7,17.2,20.5),(6.5,9.5,15.9),(7.0,6.6,13.0),(7.0,14.2,17.4),(11.2,6.7,19.5)]
FAILED=1
plt.rcParams.update({"font.family":"Arial","font.size":8,"svg.fonttype":"none"})
fig,ax=plt.subplots(figsize=(3.5,2.6))
for y,run in enumerate(RUNS):
    x=0
    for k,(v,(_,color)) in enumerate(zip(run,STEPS)):
        bad=y==FAILED and k==2
        ax.barh(y,v,left=x,height=.7,color="white" if bad else color,edgecolor=RED if bad else "white",linewidth=1,hatch="////" if bad else None)
        x+=v
    if y==FAILED:ax.text(78,y,"Not finished: stopped at 90 s",ha="center",va="center",fontsize=6.8,color=RED,fontweight="bold",bbox=dict(fc="white",ec="none",pad=1))
    else:ax.text(x+1.5,y,f"{x:.0f} s",va="center",color=INK,fontweight="bold")
ax.set_ylim(len(RUNS)-.4,-.6);ax.set_xlim(0,126)
ax.set_yticks(range(len(RUNS)),[str(i+1) for i in range(len(RUNS))]);ax.set_ylabel("Delivery",color=SUB)
ax.set_xlabel("Seconds after the bell",color=SUB)
ax.tick_params(length=0,colors=SUB)
for s in ax.spines.values():s.set_visible(False)
fig.legend([plt.Rectangle((0,0),1,1,color=c) for _,c in STEPS],[n for n,_ in STEPS],loc="upper center",ncol=3,frameon=False,fontsize=7.5,columnspacing=1,handlelength=1.1)
fig.tight_layout(rect=(0,0,1,.93),pad=.4)
here=Path(__file__).resolve().parent
for ext in ("png","svg"):fig.savefig(here/f"09_deliveries.{ext}",dpi=300)
