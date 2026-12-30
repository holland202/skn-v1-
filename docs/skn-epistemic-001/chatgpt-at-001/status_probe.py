"""Post-AT, constructed-only diagnostic of proposed R4 label coverage."""
import hmac
import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import skn_ref_pure as r
key=r.key_for(0)

def frame(x=0,v=.5,meas=19,step=20,orig=1,sender=1):
    payload=r.WIRE.pack(x,v,meas,step,orig,sender)
    return payload+hmac.digest(key,r.PREFIX+payload,"sha256")

cases={"FRAME_LENGTH":b"bad",
       "STATE_BITS_INVALID":frame(x=1<<20),"VALUE_INVALID":frame(v=float("nan")),
       "MEASUREMENT_STEP_INVALID":frame(meas=20),"MEASURER_INVALID":frame(orig=255)}
for proposed,b in cases.items():
    seen=set()
    packet,actual=r.decode(b,20,0,key,seen)
    print(proposed,"actual",actual,"rejected",packet is None,"sender_not_seen",not seen)
print("theta hex:",r.THETA.hex(),"expected:",float.fromhex("0x1.b27247aff148fp-5").hex())
