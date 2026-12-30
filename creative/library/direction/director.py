"""Deterministic pre-production planner. All intervals are half-open."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

from catalogs import Catalog, HERE

SCHEMA = Draft202012Validator(json.loads((HERE/"shot-plan.schema.json").read_text()))
# intent -> pattern, ordered fallback frames, performance, reason for the cut
RULES = {
    "hook": ("HK-01","FR-03 MV-02","ตกใจ","เห็นสิ่งผิดปกติก่อนเปิดพื้นที่"),
    "reveal": ("RV-01","FR-03 OP-03","เข้าใจ","คืนพร็อพเดิมในความหมายใหม่ งดซับนำ"),
    "reaction": ("RX-01","FR-02 PV-02","ลังเล","ให้ตาเปลี่ยนก่อนมือ ตัดที่ผลการตัดสินใจ"),
    "chase": ("CH-01","MV-03 FR-01 PV-03","เร่งรีบ","รักษาหลักยึดในภาพและทิศวิ่ง"),
    "quiet": ("ST-02","FR-02 MV-04","ระแวง","ล็อกภาพ ถอนเสียงให้เห็นสิ่งที่ยังขยับ"),
    "deadline": ("SP-03","FR-03 MV-01","กดดัน","ลดเวลาที่เหลือให้เห็น"),
    "plant": ("FP-01","PV-02 FR-03","สงสัย","ให้เห็นตำแหน่งเบาะแสก่อนนำกลับมา"),
    "choice": ("EN-03","FR-02 PV-02","ชั่งใจ","ค้างก่อนมือขยับ ให้คนดูเลือกเอง"),
    "danger": ("JS-02","PV-01 MV-04","กลัว","เปิดขอบภาพให้ภัยเข้ามา"),
    "setup": ("MD-01","FR-01 PV-02 MV-01","ระวัง","เห็นทางไปต่อ เหลือบางส่วนหลังฉากหน้า"),
}
# REF_004: one observable question per cut, not a compulsory effect.
AUDIT = {
    "hook":"I01 ปิดเสียงแล้วเห็นสิ่งที่จะเสียก่อนรู้ผลไหม",
    "danger":"I02 เทียบภัยกับหลักเดิม ปิดเสียงแล้วรู้ไหมว่าใกล้ขึ้น",
    "quiet":"I03 ฟังอย่างเดียว เสียงที่เคยได้ยินหายไปตรงไหน",
    "chase":"I10 หยุดก่อนหลบ ชี้สิ่งที่ขวางและทางออกได้ไหม",
    "deadline":"I07 บังตัวเลขแล้ว ยังเห็นสิ่งที่กำลังจะเสียไหม",
    "reaction":"I04 ตรึงกล้อง ตรวจว่าเห็นเหตุก่อนตาหรือมือเปลี่ยน",
    "plant":"I08 พักชั้นหน้าให้มองเห็นเบาะแสโดยไม่ต้องซูม",
    "reveal":"I06 หยุดก่อนเปิดคำตอบ เห็นข้อจำกัดหรือยัง ซับเฉลยก่อนหรือเปล่า",
    "choice":"หยุดก่อนมือขยับ คนดูใหม่บอกทางเลือกและผลเสียได้ไหม",
    "setup":"I01 เห็นจุดสนใจเดียวก่อนตัวประกอบเริ่มขยับไหม",
}
KEYS = [
    ("choice",r"คุณจะ|คุณล่ะ|จะเลือก|would you"),
    ("reveal",r"เฉลย|ที่แท้|เผย|ปรากฏว่า|reveal"),
    ("quiet",r"เงียบ|กลั้นหายใจ|silence"),
    ("reaction",r"ชะงัก|สะดุ้ง|ลังเล|ผงะ|ยิ้ม|ตกใจ|flinch"),
    ("chase",r"วิ่ง|ไล่|พุ่งตาม|หนี|chase|run"),
    ("deadline",r"วินาที|นับถอย|เหลือเวลา|deadline"),
    ("danger",r"โผล่|เงาดำ|แทรก|บุกรุก"),
    ("plant",r"วาง|สังเกต|พบ|จ้อง|plant"),
]


def intent(line):
    return next((k for k,rx in KEYS if re.search(rx,line,re.I)), "setup")


def movement(line):
    for rx, key in [(r"ชะงัก|หยุดนิ่ง","freeze"),(r"สะดุ้ง|ผงะ","flinch"),
                    (r"เบรก","f3.brake"),(r"วิ่ง|ไล่|run","f3.run"),
                    (r"เดิน","f3.walk"),(r"ถอยหลัง","retreat"),
                    (r"มอง|จ้อง|เหลือบ","glance")]:
        if re.search(rx,line,re.I):
            return key
    return "f3.idleBreath"


def select_pattern(cat, kind, problem):
    if problem and kind != "hook":
        for p in cat.patterns.values():
            if problem in p["situations"]:
                return p
        raise ValueError("unknown catalog situation "+problem)
    return cat.patterns["DIR-"+RULES[kind][0]]


def allocate(weights, budget, ranges):
    """Water fill inside catalog ranges first. Fallbacks are surfaced by review()."""
    if not weights or budget < 24*len(weights):
        raise ValueError("need more time or fewer cuts")
    lower = [lo if hi else 24 for lo,hi in ranges]
    upper = [hi or budget for _,hi in ranges]
    if sum(lower)>budget:
        upper,lower = lower,[min(lo,24) for lo in lower]
    if sum(upper)<budget:
        lower,upper = upper,[budget]*len(weights)
    lengths=lower.copy()
    # One frame at a time is cheap at <=3240 frames and avoids float boundary drift.
    for _ in range(budget-sum(lengths)):
        eligible=(i for i,n in enumerate(lengths) if n<upper[i])
        best=min(eligible,key=lambda i:lengths[i]/weights[i])
        lengths[best]+=1
    return lengths


def plan(script, seconds, cat):
    if not isinstance(script,dict):
        raise ValueError("expected a JSON object")
    if seconds not in (60,90,135):
        raise ValueError("seconds must be 60/90/135")
    ref = cat.ref
    result = dict(title=script["title"], version="direction/1", fps=24, totalFrames=24*seconds,
                  gate="HOLD", sources=cat.pins, scenes=[], gaps=[])
    work = []
    for i, src in enumerate(script["scenes"],1):
        scene = dict(id=f"SC{i:02}",stakes=src["stakes"],environment=ref("environment",src["environment"]),
                     terrain=ref("terrain",src["terrain"]),beats=[])
        result["scenes"].append(scene)
        paragraphs = src.get("beats")
        if paragraphs is None:
            paragraphs = [line for line in src["script"].splitlines() if line.strip()]
        for j, block in enumerate(paragraphs,1):
            if isinstance(block,str):
                block = {"text":block}
            lines = [x.strip() for x in re.split(r"[|。]|(?<=[.!?])\s+",block["text"])]
            if not all(lines):
                raise ValueError("empty action")
            opening = not work
            if opening and len(lines)==1:
                lines.insert(0, "จับรายละเอียดแรกของเหตุ • "+lines[0])
            if opening and len(lines)!=2:
                raise ValueError("opening needs one or two visual actions")
            kinds = ["hook"]*2 if opening else [intent(x) for x in lines]
            pace = "rush" if {"chase","deadline","danger"} & set(kinds) else (
                "rest" if {"quiet","choice","reaction"} & set(kinds) else "normal")
            beat = dict(id=f"{scene['id']}B{j:02}", source=block["text"], pace=pace, shots=[])
            scene["beats"].append(beat)
            for line, kind in zip(lines,kinds):
                work.append((src,block,beat,line,kind))
    recipe = cat.records["recipe"]["RCP-CAM-01"]
    lengths = [step["frames"] for step in recipe["sequence"]]
    weights = [{"rush":3,"normal":5,"rest":6}[b["pace"]] for _,_,b,_,_ in work[2:]]
    patterns=[select_pattern(cat,kind,block.get("problem")) for _,block,_,_,kind in work]
    lengths.extend(allocate(weights, seconds*24-sum(lengths),[p["frames24"] for p in patterns[2:]]))
    last = None
    start = 0
    for index, ((src, block, beat, line, kind), length) in enumerate(zip(work,lengths)):
        _, cameras, emotion, why = RULES[kind]
        selected = patterns[index]
        if block.get("problem") and index>=2:
            why = block["problem"]+" • "+selected["thaiName"]
        camera = recipe["sequence"][index]["preset"] if index<2 else next(
            "CAM-"+x for x in cameras.split() if "CAM-"+x != last["camera"]["id"])
        lock = block.get("lockReason","")
        if lock:
            if index<2 or beat is scene["beats"][0] and not beat["shots"] or not lock.strip():
                raise ValueError("lock requires previous coverage in this scene")
            camera = last["camera"]["id"]
        role = block.get("role",src["role"])
        actor = script["cast"][role]
        motion = block.get("motion",movement(line))
        events = [dict(frame=start,type="visual",sound=None)]
        if kind in ("quiet","choice") or index==1:
            events.append(dict(frame=start,type="silence",sound=None))
        else:
            sound = block.get("sound")
            if not sound:
                if motion=="f3.run" and src.get("surface")=="asphalt":
                    sound="FT_STREET_RUN_ASPHALT"
                elif kind=="reaction":
                    sound="FL_BREATH_GASP_SHORT"
                elif motion=="f3.brake":
                    sound="FT_HEEL_PLANT_BRAKE"
                elif "ใบเสร็จ" in line or "ซอง" in line:
                    sound="FL_PAPER_FLUTTER"
                elif "ข้อความเข้า" in line:
                    sound="เสียงข้อความเข้ามือถือ"
                elif kind=="hook":
                    sound="เสียงสัมผัสแรก "+line
                elif motion in ("f3.idleBreath","glance"):
                    sound=None
                else:
                    sound="FL_CLOTH_MOVEMENT_RUSTLE"
            if sound:
                events.append(dict(frame=start+min(8,length-1),type="sound",sound=ref("sound",sound)))
            else:
                events.append(dict(frame=start,type="roomTone",sound=None))
        action = dict(role=role, character=ref("character",actor), emotion=block.get("emotion",emotion),
                      acting=line, motion=ref("motion",motion), events=events)
        transition = "establish" if not beat["shots"] and beat["id"].endswith("B01") else (
            "match" if kind=="reveal" else "hold" if kind=="choice" else "cut")
        shot = dict(id=f"SH{index+1:03}",startFrame=start,endFrame=start+length,
                    intent=kind, reason=why, audit=AUDIT[kind], lockReason=lock, pattern=ref("direction",selected["id"]),
                    camera=ref("camera",camera), recipe=ref("recipe",recipe["id"]) if index<2 else None,
                    actions=[action], props=[ref("prop",p) for p in src["props"]],
                    transition=transition, continuity=dict(axis=src["axis"],anchor=src["anchor"],
                                                          fromShot=last["id"] if last else None))
        beat["shots"].append(shot)
        start += length
        last = shot
    result["gaps"] = gaps(result)
    return result


def shots(data):
    for scene in data["scenes"]:
        for beat in scene["beats"]:
            for shot in beat["shots"]:
                yield scene,beat,shot


def refs(scene, shot):
    for name in ("terrain","environment"):
        yield name, scene[name]
    for name in ("pattern","camera","recipe"):
        if shot[name]:
            yield ("direction" if name=="pattern" else name), shot[name]
    for p in shot["props"]:
        yield "prop",p
    for a in shot["actions"]:
        yield "character",a["character"]
        yield "motion",a["motion"]
        for e in a["events"]:
            if e["sound"]:
                yield "sound",e["sound"]


def gaps(data):
    return sorted({f"{r['status']} {k} {r['need']}" for sc,_,s in shots(data)
                   for k,r in refs(sc,s) if r["status"]!="READY"})


def validate(data, cat, release=False):
    errors = [f"SCHEMA {e.json_path}: {e.message}" for e in SCHEMA.iter_errors(data)]
    if errors:
        return errors
    if data["sources"] != cat.pins:
        errors.append("SOURCE_DRIFT")
    if release:
        errors.append("RIGHTS HOLD internal planning only")
    if gaps(data)!=data["gaps"]:
        errors.append("GAP_LIST stale")
    seen, cast = set(), {}
    expected = 0
    last = None
    for scene in data["scenes"]:
        for node in [scene]+scene["beats"]:
            if node["id"] in seen:
                errors.append("DUPLICATE "+node["id"])
            seen.add(node["id"])
    steps = cat.records["recipe"]["RCP-CAM-01"]["sequence"]
    for i,(scene,beat,s) in enumerate(shots(data)):
        sid = s["id"]
        def fail(msg):
            errors.append(sid+" "+msg)
        if sid in seen:
            fail("DUPLICATE")
        seen.add(sid)
        start, end = s["startFrame"], s["endFrame"]
        if start!=expected:
            fail("OVERLAP" if start<expected else "FRAME_GAP")
        if start>=end:
            fail("EMPTY")
        expected=end
        for kind,r in refs(scene,s):
            real = cat.ref(kind,r["need"])
            if real != r:
                fail(f"INVALID_ID_OR_RIGHTS {kind} {r['need']}")
            if real["rights"]=="BLOCKED":
                fail("RIGHTS_BLOCKED "+r["need"])
            if release and real["status"]!="READY":
                fail("NOT_READY "+r["need"])
        if not s["actions"] or len({a["role"] for a in s["actions"]}) != len(s["actions"]):
            fail("CAST_DUPLICATE")
        if s["intent"] not in RULES or (i<2 and s["lockReason"]):
            fail("INTENT")
        if i<2:
            if (s["intent"]!="hook" or s["recipe"]!=cat.ref("recipe","RCP-CAM-01")
                    or end-start!=steps[i]["frames"] or s["camera"]["id"]!=steps[i]["preset"]
                    or s["pattern"]["id"]!="DIR-HK-01"):
                fail("HOOK")
        elif s["recipe"] or s["intent"]=="hook":
            fail("RECIPE_OUTSIDE_HOOK")
        state = s["continuity"]
        if state["fromShot"]!=(last["id"] if last else None):
            fail("BROKEN_LINK")
        if last:
            repeated=s["camera"]["id"]==last["camera"]["id"]
            if s["lockReason"].strip() and (not repeated or s["transition"]=="establish"):
                fail("INVALID_LOCK")
            if repeated and not s["lockReason"].strip():
                fail("REPEATED_CAMERA")
            if beat is not scene["beats"][0] or s is not beat["shots"][0]:
                if state["axis"]!=last["continuity"]["axis"]:
                    fail("AXIS_FLIP")
                if state["anchor"]!=last["continuity"]["anchor"] or s["props"]!=last["props"]:
                    fail("CONTINUITY")
            elif s["transition"]!="establish":
                fail("SCENE_RESET")
        for a in s["actions"]:
            role = a["role"]
            if cast.setdefault(role,a["character"])!=a["character"]:
                fail("CAST_DRIFT "+role)
            types = []
            for e in a["events"]:
                types.append(e["type"])
                if not start<=e["frame"]<end:
                    fail("EVENT_RANGE")
                if (e["type"]=="sound") != bool(e["sound"]):
                    fail("SOUND_ID")
            model = cat.records["motion"].get(a["motion"]["id"],{})
            actor = cat.asset.get(a["character"]["id"],{}).get("use",{})
            if model.get("domain") in ("human","zombie") and actor and (
                (model["domain"]=="zombie") != bool(actor.get("zombie"))
            ):
                fail("MOTION_DOMAIN")
            if a["events"][0]["frame"] != start:
                fail("VISUAL_START")
            allowed = ("silence",) if s["intent"] in ("quiet","choice") or i==1 else ("roomTone","sound")
            if len(types)!=2 or types[0]!="visual" or types[1] not in allowed:
                fail("SOUND_BEAT")
        last=s
    if expected!=data["totalFrames"] or expected not in (1440,2160,3240):
        errors.append("DURATION")
    if last is None or last["id"] == next(shots(data))[2]["id"]:
        errors.append("HOOK incomplete")
    return errors+list(cat.cast_errors(cast))


def review(data,cat):
    """Editorial advice only. A pattern may span cuts or describe a short insert."""
    notes = []
    sequence = list(shots(data))
    planted = set()
    roles = []
    intents = []
    for sc,b,s in sequence:
        role=s["actions"][0]["role"]
        roles.append(role)
        intents.append(s["intent"])
        sid=s["id"]
        keys={p["id"] for p in s["props"] if p["id"]}
        if s["intent"]=="plant":
            planted.update(keys)
        if s["intent"]=="reveal" and not keys.intersection(planted):
            notes.append(f"{sid} ตรวจว่าคนดูใหม่เคยเห็นเบาะแสก่อนเปิดเฉลย")
        if len(roles)>=4 and len(set(roles[-4:]))>=3:
            notes.append(f"{sid} เปลี่ยนคนถี่ ลองส่งผ่านเสียงหรือสิ่งของก่อนเปลี่ยนมุม")
        if len(intents)>=4 and len(set(intents[-4:]))==1:
            notes.append(f"{sid} ตรวจความซ้ำของจังหวะ ลองพักที่ปฏิกิริยา")
        if s["intent"]=="hook":
            continue
        pattern=cat.patterns.get(s["pattern"]["id"])
        if pattern:
            lo,hi=pattern["frames24"]
            if hi and not lo <= s["endFrame"]-s["startFrame"] <= hi:
                notes.append(f"{sid} เทียบช่วงแนะนำ {lo}–{hi}f กับการตัดจริง")
    return notes


def listing(data,cat):
    lines=[f"# {data['title']} · HOLD", "",
           f"24 fps · {data['totalFrames']} เฟรม · ตรวจสิทธิ์ก่อนผลิตทุกครั้ง", "",
           "ช็อต | ฉาก / บีต | เฟรม [ต้น,ปลาย) | การแสดง | ภาพ / ตัด | เสียง | เหตุผล",
           "---|---|---|---|---|---|---"]
    for sc,b,s in shots(data):
        a=s["actions"][0]
        e=a["events"][-1]
        sound=e["sound"]["need"] if e["sound"] else ("คงเสียงพื้น" if e["type"]=="roomTone" else "เงียบ")
        lines.append(f"{s['id']} | {b['id']} {b['pace']} | {s['startFrame']}–{s['endFrame']} | "
                     f"{a['role']} {a['character']['need']} · {a['acting']} ({a['emotion']}, {a['motion']['need']}) | "
                     f"{s['pattern']['need']} {s['camera']['need']} {s['transition']} {s['continuity']['axis']} | "
                     f"{sound} F{e['frame']} | {s['reason']} {s['lockReason']} · {s['audit']}")
    lines.extend(["","## ฉากและพร็อพ",""])
    for sc in data["scenes"]:
        first=sc["beats"][0]["shots"][0]
        lines.append(f"- {sc['id']} {sc['stakes']} · {sc['environment']['need']} · {sc['terrain']['need']} · "
                     +first["continuity"]["anchor"]+" · "+", ".join(x["need"] for x in first["props"]))
    notes = review(data,cat)
    if notes:
        lines.extend(["","## จุดตรวจของผู้กำกับ",""]+["- "+x for x in notes])
    return "\n".join(lines+["","## งานค้าง",""]+["- "+x for x in data["gaps"]])+"\n"


def timeline(data):
    # OneScene beat bounds are inclusive. No fabricated actor or camera coordinates.
    return dict(id="direction_preview", fps=24,totalFrames=data["totalFrames"],gate="HOLD",
                beats=[dict(id=s["id"],f0=s["startFrame"],f1=s["endFrame"]-1,
                            cameraId=s["camera"]["id"],recipeId=(s["recipe"] or {}).get("id"),
                            sourceBeat=b["id"],environment=sc["environment"]["id"],
                            actorPair=(s["actions"][0]["character"]["id"] or "").removeprefix("actor:") or None,
                            motionId=s["actions"][0]["motion"]["id"])
                       for sc,b,s in shots(data)])


def main():
    parser=argparse.ArgumentParser()
    commands=parser.add_subparsers(dest="cmd", required=True)
    build=commands.add_parser("plan")
    build.add_argument("script",type=Path)
    build.add_argument("--seconds",type=int,choices=[60,90,135])
    build.add_argument("--out",required=True,type=Path)
    check=commands.add_parser("check")
    check.add_argument("file",type=Path)
    check.add_argument("--release",action="store_true")
    args=parser.parse_args()
    cat=Catalog()
    if args.cmd=="plan":
        doc=json.loads(args.script.read_text(encoding="utf8"))
        data=plan(doc,args.seconds or doc["seconds"],cat)
    else:
        data=json.loads(args.file.read_text(encoding="utf8"))
    errors=validate(data,cat,getattr(args,"release",False))
    if errors:
        raise ValueError("\n".join(errors))
    if args.cmd=="plan":
        for suffix,item in [(".plan.json",data),(".onescene.json",timeline(data)),(".md",listing(data,cat))]:
            out=args.out.with_suffix(suffix)
            content=item if isinstance(item,str) else json.dumps(item,ensure_ascii=False,indent=2)+"\n"
            out.write_text(content,encoding="utf8")
    print("Review:",len(review(data,cat)),"notes")
    print("PASS structural • HOLD",data["totalFrames"],"frames",len(data["gaps"]),"open items")


if __name__=="__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.CalledProcessError) as exc:
        sys.exit("ERROR "+str(exc))
