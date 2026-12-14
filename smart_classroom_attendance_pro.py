"""Smart Classroom Attendance Pro - QR simulation + defaulter list.
Distinct from a basic tracker: each session issues a rotating QR token,
students 'scan' it (simulated), late scans are flagged, and defaulters
below 75% are reported with classes needed to recover."""
import hashlib, time
from dataclasses import dataclass, field

def qr_token(class_id, session_no, secret="school-secret"):
    raw=f"{class_id}|{session_no}|{secret}|{int(time.time())//300}"  # rotates every 5 min
    return hashlib.sha256(raw.encode()).hexdigest()[:10].upper()

@dataclass
class Student:
    roll: str; name: str; present: int=0; late: int=0; total: int=0
    @property
    def pct(self): return 100*(self.present+0.5*self.late)/self.total if self.total else 100
    def needed(self, target=75):
        # classes to attend consecutively to reach target%
        n=0
        while self.total+n==0 or 100*(self.present+0.5*self.late+n)/(self.total+n)<target:
            n+=1
            if n>200: break
        return n

def main():
    print("=== Smart Classroom Attendance Pro ===")
    students=[Student("01","Aarav"),Student("02","Meera"),Student("03","Kabir"),Student("04","Sana"),Student("05","Rohan"),Student("06","Isha")]
    # seed history: 20 sessions held
    history={"01":(19,1),"02":(18,0),"03":(13,2),"04":(20,0),"05":(11,1),"06":(16,2)}
    for s in students:
        s.present,s.late=history[s.roll]; s.total=20
    token=qr_token("10-A",21)
    print(f"Session 21 QR token (show on projector): CLASS10A-{token}  [rotates every 5 min]")
    scans=[("01",2),("02",4),("03",18),("04",1),("06",6)]  # roll, minutes after start; Rohan absent
    for roll,mins in scans:
        s=next(x for x in students if x.roll==roll)
        status="LATE" if mins>10 else "PRESENT"
        if status=="LATE": s.late+=1
        else: s.present+=1
        print(f"  scan roll {roll} {s.name} at +{mins}min -> {status}")
    for s in students: s.total+=1
    print("\nAttendance report (late = 0.5):")
    for s in sorted(students,key=lambda x:x.pct):
        print(f"  {s.roll} {s.name:<8} {s.pct:5.1f}%  ({s.present}P {s.late}L / {s.total})")
    print("\nDefaulter list (<75%):")
    defs=[s for s in students if s.pct<75]
    for s in defs: print(f"  {s.name}: {s.pct:.1f}% - attend next {s.needed()} classes in a row to reach 75%")
    if not defs: print("  none")

if __name__=="__main__": main()
