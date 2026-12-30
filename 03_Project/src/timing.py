"""Print how long each finished delivery took:  python timing.py"""
import sqlite3,time
from statistics import mean
from gateway import HOME

MARKS=("選件","待簽名","待核銷","核銷","已交付")
NAMES=("select to bell","bell to signature","signature to scan","scan to locked","bell to locked")

def rows(db):
    runs={}
    for ts,sid,event in db.execute("SELECT ts,sid,event FROM events WHERE sid<>'' ORDER BY rowid"):
        runs.setdefault(sid,{}).setdefault(event,ts)
    for sid,t in runs.items():
        if all(m in t for m in MARKS):
            a=[t[m] for m in MARKS]
            yield [a[1]-a[0],a[2]-a[1],a[3]-a[2],a[4]-a[3],a[4]-a[1]]

def main():
    path=HOME/"bell.sqlite"
    if not path.exists():raise SystemExit("No record yet: "+str(path))
    db=sqlite3.connect(path)
    done=list(rows(db))
    ends=dict(db.execute("SELECT status,COUNT(*) FROM tasks GROUP BY status"))
    print("All tasks by final status:",ends)
    days={}
    for ts,status in db.execute("SELECT MIN(e.ts),t.status FROM tasks t JOIN events e ON e.sid=t.sid GROUP BY t.sid ORDER BY 1"):
        day=days.setdefault(time.strftime("%Y-%m-%d",time.localtime(ts)),{})
        day[status]=day.get(status,0)+1
    for day,count in days.items():print(day,count)
    print(f"Completed deliveries: {len(done)}")
    if not done:return
    print("| Step (seconds) | mean | fastest | slowest |\n|---|---|---|---|")
    for name,column in zip(NAMES,zip(*done)):
        print(f"| {name} | {mean(column):.1f} | {min(column):.1f} | {max(column):.1f} |")
if __name__=="__main__":main()
