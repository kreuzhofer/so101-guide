"""Outlines of the TPU jaw pads and the SolidCraft batch that builds them.

The half-width profiles below were measured from the gripping faces of the stock
SO-101 jaws (TheRobotStudio/SO-ARM100, Moving_Jaw_SO101.stl and
Wrist_Roll_Follower_SO101.stl), inset by 0.25 mm. Pads F1-F4 go on the fixed
finger, M1-M3 on the moving jaw, from the base towards the tip.

    uv run --with shapely python hardware/gripper-pads/pad_outlines.py

writes pads_batch.json next to this file. Run it in SolidCraft with the MCP
`batch` tool (path: pads_batch.json) on an empty design; the result is
so101_tpu_jaw_pads.sc. Pad thickness and the grooves are user parameters of
that design.

The underside (z = 0) is flat: it is glued to the jaw and lies on the build
plate. The grooves are on the top, gripping face.
"""
import json
from pathlib import Path
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
T=1.5; GW=0.8; GD=0.5; PITCH=2.5; G0=1.25; GN=14
# half-width profiles (y, hw) along each pad, measured from the stock STL faces, 0.25 mm inset
pads = {
 "Pad_F1": dict(cx=0,  prof=[(0,10.49),(2.14,9.85),(4.56,9.29),(7.01,8.82),(11.95,8.11),(19.15,7.40)]),
 "Pad_F2": dict(cx=24, prof=[(0,7.36),(19.16,5.95)]),
 "Pad_F3": dict(cx=41, prof=[(0,5.90),(4.76,5.40),(9.5,4.67)]),
 "Pad_F4": dict(cx=55, prof=[(0,4.80),(0.4,4.76),(1.4,4.47),(2.4,4.31),(3.4,3.96),(4.4,3.66),(5.4,3.29),(6.4,2.85),(7.4,2.29),(7.9,1.82),(8.4,1.38),(8.7,0.8)]),
 "Pad_M1": dict(cx=71, prof=[(0,9.61),(2.24,9.10),(6.84,8.33),(13.78,7.55),(36.75,5.88)]),
 "Pad_M2": dict(cx=89, prof=[(0,5.83),(4.77,5.34),(9.5,4.62)]),
 "Pad_M3": dict(cx=103, prof=[(0,4.53),(2.38,4.00),(4.93,3.20),(6.16,2.66),(7.32,1.96),(7.85,1.53),(8.29,1.02),(8.46,0.6)]),
}
cmds=[
 {"command":"parameters.add","params":{"name":"pad_t","expression":"1.5 mm","comment":"pad thickness"}},
 {"command":"parameters.add","params":{"name":"groove_d","expression":"0.5 mm","comment":"groove depth on the gripping face"}},
 {"command":"parameters.add","params":{"name":"groove_w","expression":"0.8 mm","comment":"groove width"}},
 {"command":"parameters.add","params":{"name":"groove_pitch","expression":"2.5 mm","comment":"groove spacing"}},
]; vol=0; xs=[]
for name,p in pads.items():
    cx=p["cx"]; right=[(round(cx+hw,3),y) for y,hw in p["prof"]]; left=[(round(cx-hw,3),y) for y,hw in reversed(p["prof"])]
    pts=right+left
    poly=Polygon(pts); 
    xs += [x for x,_ in pts]
    cmds += [
     {"command":"sketch.create","params":{"plane":"XY","name":f"{name}_Sketch"}},
     {"command":"sketch.line","params":{"points":[list(q) for q in pts],"closed":True}},
     {"command":"sketch.constraint.fix","params":{"entities":[f"l{i+1}" for i in range(len(pts))]}},
     {"command":"sketch.finish","params":{}},
     {"command":"solid.extrude","params":{"distance":"pad_t","operation":"new","name":name,"body_name":name}},
    ]
    grooves=unary_union([box(-100,G0+k*PITCH-GW/2,200,G0+k*PITCH+GW/2) for k in range(GN)])
    vol += poly.area*T - poly.intersection(grooves).area*GD
xmin,xmax=min(xs)-2,max(xs)+2
cmds.append({"command":"solid.box","params":{"length":xmax-xmin,"width":"groove_w","height":"2*groove_d","center":[(xmin+xmax)/2,G0,"pad_t"],"operation":"cut","name":"Groove"}})
cmds.append({"command":"solid.pattern.rectangular","params":{"features":["Groove"],"dir1":[0,1,0],"count1":GN,"spacing1":"groove_pitch","name":"Grooves"}})
json.dump({"commands": cmds}, open(Path(__file__).with_name("pads_batch.json"), "w"), indent=1)
print("expected volume", round(vol,2), "steps", len(cmds))
