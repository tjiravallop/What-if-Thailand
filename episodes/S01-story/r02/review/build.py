"""Build the standalone G1 director's review from R02. No edits to story inputs."""
import argparse
import base64
import csv
import io
import json
import os
import shutil
from collections import defaultdict
from html import escape as h
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

D = Path(__file__).resolve().parent
R, ROOT = D.parent, D.parents[3]
ART = Path("creative/environments/handoff")
CAM = Path(".agents/skills/wit-production/scripts/camera_scale.js")
parser = argparse.ArgumentParser()
parser.add_argument("out", type=Path)
parser.add_argument("--pdf", action="store_true")
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
prefix = "WIT-S01-R02-"
files = []


def source(name):
    with (R / (name + ".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def table(name, header, rows):
    p = out / (prefix + name + ".csv")
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split("|"))
        for row in rows:
            assert len(row) == len(header.split("|")), row
            writer.writerow(row)
    files.append(p)


def read(name, sep="|"):
    return [s.split(sep) for s in (D / (name + ".txt")).read_text().splitlines() if s]


def ep(n):
    return f"EP{int(n):03}"


season = {r["episode"]: r for r in source("season")}
notes = {ep(n): fields for n, *fields in read("director")}
routes = {ep(n): stages + ["CARD"] for n, *stages in read("map", " ")}
requests = {k: fields for k, *fields in read("assets")}
assert list(season) == list(routes) == list(notes) == [ep(i) for i in range(3, 31)]
assert len(requests) == 30
scenes, uses = defaultdict(list), defaultdict(list)
names = {k: v[0] for k, v in requests.items()}
names.update(G="กราฟิก Canvas", CARD="การ์ดท้าย G1", F1="เทียบ EP001",
             F2="เทียบ EP002 R03", O="อโศกประกอบใหม่จากชั้นภาพเปล่า")
manifest = []


def add(code, path, note):
    assert (ROOT / path).is_file(), path
    manifest.append([code, str(path), note])


for code in sorted({k for row in routes.values() for r in row for k in r.split("+") if k.startswith("T")}):
    path = ART / code
    info = json.loads((ROOT / path / "scene.json").read_text(encoding="utf-8-sig"))
    assert info["id"] == code and info["status"] == "OWNER_APPROVED"
    names[code] = info["title"]
    for layer in ["scene.json", "far.png", "near.png"]:
        if layer != "near.png" or (ROOT / path / layer).exists():
            add(code, path / layer, info["title"] + " • ตรวจแสงและระยะใหม่")
add("F1", "episodes/EP001/v1.4/g4/index.json", "ใช้ตรวจตัวตนและสิ่งของ")
add("F2", "episodes/EP002/r03/g2/shots.csv", "อ้างอิงบอร์ด ตรวจงานจริงก่อนตัดย้อน")
for layer in "far mid near door_open indicator puddle shadow_maroon shadow_taxi shadow_white vehicle_maroon vehicle_taxi vehicle_white".split():
    ext = ".png" if layer.startswith("vehicle") else ".webp"
    add("O", Path("episodes/EP001/v1.4/g4/shots/SC01_SH01") / (layer + ext), "ประกอบใหม่ ตรวจชั้นภาพเปล่าทีละชั้น")
for tag, paths in {
    "EP003/028": "prop_f01_factory_cart prop_f01_pallet_boxes",
    "EP009/015–017": "prop_h01_privacy_curtain prop_h01_med_trolley prop_h01_waiting_bench_4seat prop_h01_exam_bed prop_h01_wheelchair",
    "EP006": "EP002_Furniture_Props/furn_laundry_basket_clothes",
    "EP027": "EP002_Furniture_Props/furn_vhf_radio_desk_lamp",
    "EP003/008/016": "EP002_Furniture_Props/furn_pajim_teak_table",
    "EP004/012/018": "EP002_Furniture_Props/prop_t34_rolling_shutter",
    "EP012/018": "Thai_Props_StreetLife/thai_noodle_food_cart",
    "EP013/019/027": "T14_TopDown_Boats/boat_cross_river_ferry",
}.items():
    for item in paths.split():
        add(tag, ART / "props_library" / (item + ".png"), "มุมบนใช้ในผังเท่านั้น" if "T14" in item else "เช็กมุมและมือก่อนจัดวาง")
for tag, item in zip(["EP028", "P03", "EP009", "EP009/029", "EP003/016", "EP028"],
                     "factory_badge_scanner.svg taxi_green_yellow_clean.png hero_arm_bandage.svg wrist_handkerchief.svg village_chat_rumor.html phone_rumor_alert_sh10.html".split()):
    folder = "overlays" if item.endswith("html") else "props"
    add(tag, Path("episodes/EP002/art") / folder / item, "เทียบต้นแบบก่อนดัดแปลง")
add("G", CAM, "ตัวช่วยกล้องและกรอบขยาย")
table("library", "ใช้ที่|ไฟล์ใน repo|ข้อจำกัด", manifest)
rows, reviews = [], []
for r in source("direction"):
    e, s, t = r["episode"], int(r["scene"]), r["time"]
    assert s == len(scenes[e]) + 1
    scenes[e].append(r)
    ids = routes[e][s - 1].split("+")
    for k in ids:
        uses[k].append((e, s, t))
    focus = notes[e]
    rows.append([e, s, t, r["camera"], "+".join(ids), " • ".join(names[k] for k in ids),
                 focus[2] if s == 1 else focus[3] if s == int(focus[1]) else "",
                 focus[6] if s == int(focus[1]) else "",
                 "พื้นที่ปลอดภัย ผู้ใหญ่อยู่ด้วย งดภัยและเสียงขู่" if "เฉพาะพื้นที่ปลอดภัย" in r["camera"] else ""])
assert len(rows) == 339
for e, (level, key, hook, move, edit, joke, canvas, question) in notes.items():
    group = scenes[e]
    assert len(group) == len(routes[e]) == (15 if e == "EP003" else 12)
    assert group[1]["time"] == "00:10–00:20" and group[0]["time"] == "00:00–00:10"
    reviews.append([e, season[e]["title"], level, season[e]["hook"], hook, key,
                    group[int(key)-1]["time"], move, edit, joke, canvas, question])
table("scenes", "ตอน|ช่วง G1|เวลา R02|กล้องเดิม|รหัสรวม|ฉากและสิ่งที่ใช้|กล้องเสนอ|Canvas เสนอ|เด็ก", rows)
table("review", "ตอน|ชื่อ|ความเห็น|ฮุกเดิม|ภาพเปิดเสนอ|ช่วงหลัก|เวลา R02|กล้องเสนอ|จังหวะและบท|มุก|Canvas|คำถามคนดู", reviews)


def ref(item):
    e, s, t = item
    return f"{e} / {s:02} · {t}"


def priority(k):
    return "ลองจัดของเดิมก่อน" if k in {"N07", "N19", "N21", "P07"} else "ขอภาพตามมุม"


order = sorted(requests, key=lambda k: (uses[k][0], k))
table("requests", "รหัส|ประเภท|แผน|สถานที่หรือวัตถุ|มุมที่ขอ|ชั้นภาพ|เกณฑ์ตรวจ|ใช้ครั้งแรก|จำนวนช่วง|ทุกจุดใช้งาน G1",
      [[k, "BG" if k.startswith("N") else "Prop", priority(k), *requests[k], ref(uses[k][0]),
        len(uses[k]), " • ".join(map(ref, uses[k]))] for k in order])
dialogue = source("dialogue")
old = [r for r in dialogue if r["episode"] == "EP011" and 9 <= int(r["cue"]) <= 14]
assert [(int(r["beat_start"]), int(r["beat_end_exclusive"])) for r in old] == [
    (832, 914), (914, 938), (938, 1033), (1033, 1115), (1115, 1268), (1268, 1292)]
timing = [
    (9, 832, 914, "DAD", "ประตูเปิดอยู่ครับ", "02:25:10 เริ่มตรงเสียง"),
    (10, 914, 938, "SFX", "[เสียงไอจากลำโพง]", "ไอ A ใต้เวลาเดิม"),
    (11, 938, 1033, "NARRATOR", old[2]["script"], "คงเดิม"),
    (None, 1033, 1072, "HOLD", "", "ค้างคนรอฟัง ไม่ขึ้นนาฬิกาที่สอง"),
    (12, 1072, 1154, "DAD", "ประตูเปิดอยู่ครับ", "02:25:20 ใช้ไฟล์คิว 9 ซ้ำ"),
    (14, 1154, 1178, "SFX", "[เสียงไอจากลำโพง]", "ใช้ไอ A ซ้ำ"),
    (13, 1178, 1292, "NARRATOR", "สิบวิเป๊ะ ไอยังตรงกันเลยครับ", "ลองอ่าน 4.75 วินาที"),
]
assert all(a[2] == b[1] for a, b in zip(timing, timing[1:]))
assert timing[4][1]-timing[0][1] == timing[5][1]-timing[1][1] == 240
table("EP011", "คิวเดิม|เริ่มเดิม|จบเดิมไม่รวม|เริ่มเสนอ|จบเสนอไม่รวม|ชนิด|บทหรือซับเสนอ|กำกับ",
      [[n, old[n-9]["beat_start"] if n else "", old[n-9]["beat_end_exclusive"] if n else "", a, b, actor, line, note]
       for n, a, b, actor, line, note in timing])
print(len(reviews), len(rows), len(order), len(manifest), "OK")

pages = []


def page(anchor, label, title, content, kind=""):
    pages.append(f"""<article id="{anchor}" class="{kind}">
    <header><a href="#start">WIT &nbsp; / &nbsp; S01 &nbsp; · &nbsp; G1</a><b>{label}</b></header>
    <h1>{title}</h1>{content}
    <footer>WHAT IF THAILAND &nbsp; · &nbsp; R02 &nbsp; / &nbsp; รอรีวิว &nbsp; · &nbsp; {len(pages)+1:02}</footer></article>""")


def box(title, detail):
    return f"<section><h3>{title}</h3>{detail}</section>"


def link(dest, text):
    return f'<a href="#{dest}">{h(text)}</a>'


def grid(items):
    return '<div class="grid">' + "".join(items) + '</div>'


def block(title, text):
    return f'<div class="item"><b>{title}</b> {text}</div>'


def leveltag(level):
    return f'<span class="tag c{["เก็บ","ปรับ","แก้ก่อนวาด"].index(level)}">{level}</span>'


page("start", "01 บท &nbsp; / &nbsp; EP003–030", "ให้คนดูเห็นเบาะแสก่อนเสียงเล่า",
     """<p class="lead">จุดแข็งของชุดนี้คือของธรรมดาที่เปลี่ยนความหมายได้ในภาพเดียว ทั้งโทรศัพท์ในกล่อง ล้อรถที่ไม่หมุน และสายจากแม่ตอนจบ จุดที่น่าตัดที่สุดคือคำเฉลยที่ดังมาพร้อมภาพเฉลย คนดูยังไม่ทันเดาเอง</p>
     <p>ดูบท R02 ฐาน 7be2e92 ครบ 28 ตอน 339 ช่วงภาพ รวมการ์ดท้าย ข้อเสนอด้านล่างยังไม่เปลี่ยนบทหรืออนุมัติภาพ ตัวเลขช่วงอิง direction.csv ใน G1 รอแยกช็อตจริงที่ G2</p>"""
     + grid([box("แก้ก่อนวาด · 12 ตอน", "เริ่ม EP005 ศอกหรือมือ, EP011 เวลาเสียง, EP024 ถุงข้าวข้ามคืน, EP025 ไฟป้ายสองมุม และ EP029 ฮุกบอกจำนวนล่วงหน้า"),
             box("ปรับ 9 ตอน · เก็บแกน 7 ตอน", "เก็บการฟังเสียงเคาะ EP004 การรอเสื้อตอบ EP022 และความเงียบ EP030 ไว้คนละจังหวะ อย่าเติมเสียงกระแทกทุกจุดตัด")])
     + """<h2>เลือกอ่านตามตอน</h2><div class="index">"""
     + "".join(link(e, e[2:] + "   " + s["title"]) for e, s in season.items()) + "</div>"
     + "<h2>เครื่องมือก่อนทำบอร์ด</h2><p>" + "　".join(link(*p) for p in [
         ("rhythm", "จังหวะทั้งซีซัน"), ("craft", "กล้องและงานภาพ"), ("time", "ซ่อมเสียง EP011"),
         ("requests", "ใบขอฉากและพร็อพ")]) + "</p>"
     + '<p class="small">เปิด HTML เพื่อลองกล้องและเลื่อนเวลา · ไฟล์ scenes.csv จับคู่รหัสทุกช่วง · requests.csv แจกแจงจุดใช้ทั้งหมด · library.csv ชี้ไฟล์ที่ตรวจว่ามีอยู่จริง</p>')

page("rhythm", "EDIT &nbsp; / &nbsp; 24 FPS", "เปลี่ยนวิธีลุ้นระหว่างตอน",
     """<p class="lead">ทุกตอนวางฮุกและ Signature ในช่วง 0–10 วินาที ตามด้วยบริบทอีก 10 วินาที มี 27 ตอนใช้ 12 ช่วงเท่ากัน โครงนี้ใช้จัดงานได้ แต่อย่าตัดภาพหรือพักเสียงที่วินาที 10 และ 20 ตรงกันทุกครั้ง</p>"""
     + block("0–3 วินาที", "ให้เห็นเหตุที่ผิดปกติก่อน เก็บคำว่าเหตุการณ์สมมติเป็นป้ายเล็กบนภาพจริง ทดสอบหยุดที่เฟรม 71 ต้องถามคำถามได้หนึ่งข้อโดยยังไม่รู้คำตอบ")
     + block("3–10 วินาที", "ผู้เล่าเข้า “ถ้าเกิดซอมบี้ระบาดในประเทศไทย…” ขณะภาพทำงานต่อ ใช้ชื่อช่องทับพื้นที่ว่าง EP003 ให้โซ่ต่อเข้าลูกกลิ้ง EP020 ค้างที่ดุมล้อ ไม่ขึ้นหน้าโลโก้เต็มจอคั่น")
     + block("10–20 วินาที", "ใช้วันกับสถานที่บนภาพแทนประโยคที่พูดซ้ำ ถ้าเปิดด้วยอนาคต เช่น EP016 ให้ใช้ป้าย “ก่อนหน้านั้น” เพียงครั้งเดียว ลองอ่านจริงก่อนกำหนดจุดหายใจ")
     + grid([
         box("03–08 • ใกล้ตัว", "เริ่มเสียงโทรศัพท์ไล่คน → เคาะตอบ → เห็นตู้ว่าง → รถผ้าที่ไร้เสียง → ประตูเปิดไม่ได้ → ฝูงคนเข้าหา เลี่ยงจบสองตอนติดด้วยภาพหน้าจอ ให้กระจกเริ่มร้าวขณะยังอ่านแชต"),
         box("09–13 • ฟังแล้วมองหา", "EP009 จบคำฝากด้วยกลอนประตู EP010 ให้คนเห็นแขนในกระจกก่อนเฉลย EP011 ให้จับเสียงซ้ำเอง EP012 เปลี่ยนเป็นเสียงกุญแจท่ามกลางคนหนี EP013 พักเสียงแล้วนับคนด้วยภาพ"),
         box("14–17 • อาคารเดียวกัน", "เสี่ยงวนกับเลขชั้น จำนวนเตียง แบตและชื่อ ใช้การตกของถังแทนผังใน 14 ให้ผังทำงานครั้งเดียวใน 15 แล้วกลับไปมองมือส่งโทรศัพท์กับหน้าคนที่ถูกขีดชื่อออกใน 16–17"),
         box("18–22 • ข้าวห้าตอนติด", "อย่าเล่าระบบส่งข้าวทุกตอน ให้คนจำบานม้วนที่กำลังปิด เสียงตุบผิดคาด ล้อใหญ่ที่นิ่ง ไอหม้อ และเสื้อที่ยังไม่ตอบ ตัดจากการรอในครัวไปแนวรถจอดเงียบก่อนเสียงมุกวิน"),
         box("23–27 • ทางกลับบ้าน", "กลับไปเดินจริงใน 23 ไล่ตามถุงใน 24 ห้ามซ้อนนาฬิกา แผนที่ และรหัสในกรอบเดียว ใน 25–27 ให้ตัดสลับร่องรอยกับมือผู้ใหญ่ที่ลงมือหาของหรือส่งข่าว"),
         box("28–30 • เก็บหนี้เรื่อง", "EP028 เปิดด้วยหลักฐานการทำงานผิดวัน EP029 ให้ภาพเก่าพาคนไปตรวจทางจริง อย่าทวนแค่ใครเป็นใคร EP030 ยอมให้เงียบ 3 วิที่แม่วางสาย มุกตั๋วไดโนเสาร์จบก่อนฉากนี้")])
     + block("ทดสอบก่อนอัด", "เปิดปิดเสียงรอบหนึ่ง ให้คนที่ไม่อ่านบทตอบว่าใครรออะไร ทำไมยังไปไม่ได้ แล้วเปิดเสียงดูว่าคำเล่าบอกเร็วไปไหม ถ้ามุกแย่งคำตอบให้ตัดมุกก่อน"))

page("craft", "F3 &nbsp; / &nbsp; 9 × 16", "วาดเท่าที่ภาพต้องใช้",
     """<p class="lead">กล้องเข้าใกล้เมื่อคนดูต้องอ่านหลักฐาน ถอยเมื่อความหมายเปลี่ยนเพราะสิ่งรอบตัว ถ้าคนกำลังเลือกว่าจะทำอะไร ให้หยุดกล้องรอดูมือกับใบหน้า</p>"""
     + block("กล้อง 1080 × 1920", "วางตาคนหลักราว y 580–720 เก็บหลักฐานใน x 60–900 และ y 260–1440 เว้นแถบซับกับปุ่มด้านขวา ย่อดูที่ 540p ทุกครั้ง 1.00→1.09 ใน 22f หมายถึงดัน 9% ตลอด 22 เฟรม ใช้ smoothstep ชะลอหัวท้ายแล้วหยุด")
     + block("ชั้นภาพ", "รวมฉาก ตัวคน เงา และของในมือในพิกัดเดียว แปลงกล้องรอบจุดสนใจครั้งเดียว คืนค่า transform ก่อนวาดซับ เวลา และกรอบขยาย ฉากกว้าง 1600 สูง 1920 เลื่อนแนวนอนได้ข้างละ 260px จากกลางที่ 1× แต่เลื่อนแนวตั้งไม่ได้ ตรวจขอบ near แยกจาก far")
     + block("ตามหลัง 180°", "EP005 วางเท้าลงขั้นจริงแล้วใช้ projectToVP กับ scaleAtY ให้คนใหญ่ไปเล็กแบบ Pilot T17 ราวบังขาสลับขั้น เงาสัมผัสต้องตามเท้า ไม่บีบหัวแยกจากตัว ถ้าต้องวิ่งยาวให้เสาปาด 9–11f ที่รอยต่อสองฉาก ตัดตอนเสาบังมากที่สุด เบลอเฉพาะฉากหลัง")
     + block("Canvas / HTML", "ใช้ Canvas ทำไฟ ตัวเลข เส้นทาง แชตและของเล็กประมาณไม่เกิน 15% ของภาพ ส่วนมือ ของที่เป็นปม และของใหญ่เกิน 20% ใช้ชิ้น F3 แยกฝ่ามือ → วัตถุ → นิ้ว วางเงาสัมผัส กรอบ drawCalloutCard ต้องเติมข้อความเอง ให้อ่านได้ 30–36f แล้วเว้นหน้าคนรับรู้ 10–15f")
     + block("T • ฉากที่มี", "T47 กับ T48 เป็นไลน์คนละด้าน ปรับจาก 19:15 เป็น 22:45 ให้ตรงกัน T31 และ T32 ใช้ในรถเก๋งเท่านั้น T26–28 ต้องจัดวิวหน้าต่างและเฟอร์นิเจอร์ T33 เปลี่ยนเป็นศูนย์ตามญาติได้ T38 ตัดเฉพาะเคาน์เตอร์เปลี่ยนป้ายเป็นของหายที่สถานีใน EP025 T39 ใช้เฉพาะหน้าโต๊ะ T41 ลองจัดใหม่ก่อนขอ N21")
     + block("O / F1 / F2", "O ประกอบอโศกจากชั้นภาพเปล่าที่ระบุใน library.csv ตรวจรถกับเงาใหม่ งด frame.jpg และ Z02.webp รวมทั้งเด็กในเหตุรุนแรง F1 กับ F2 ใช้เทียบ EP001 และบอร์ด EP002 R03 ต้องตรวจเฟรมจริงก่อนตัดย้อน ฟ้าใสคง 09/09A ใน EP001 ส่วน SH08 เดิมเป็น 01/01A ให้ใช้เสียงหรือแชตเชื่อม")
     + block("ล็อกสามคน", "G01 26/26A ส้ม แขนซ้าย มือขวาฝากโทรศัพท์ 085 • G02 W08/T08 เทา หลังมือขวา อยู่ในรถ TAX 24/24A • G03 W16/T16 ฟ้า ต้นแขนขวา เทปเหลือง ทิ้ง 084 แล้ว ห้ามสลับกับพนักงานเสื้อครีม")
     + block("เด็กอยู่กับผู้ใหญ่", "EP026 ช่วง 6 วาดรูปกับอาสา EP027 ช่วง 4–5 คัดเลขในศูนย์ ผู้ใหญ่ไปท่าเรือเอง EP030 ช่วง 7 รถจอดในศูนย์กับคุณตา ตรวจเสียงและภาพก่อนหลังทั้งสี่ช่วง ใช้ของบนโต๊ะคั่น งดเสียงขู่ การไล่ล่า ภาพปกเด็กตกใจ และเด็กในฝูงชนที่หนีภัย"))

page("time", "EP011 &nbsp; / &nbsp; ช่วง 04–05", "ให้คนดูจับเสียงซ้ำได้จริง",
     """<p class="lead">คิว 9 เริ่มเฟรม 832 คิว 12 เริ่ม 1033 ต่างกัน 201 เฟรม หรือ 8.375 วินาที ขณะที่ภาพขึ้น 02:25:10 และ 02:25:20 ถ้าต้องการให้ได้ยินครบสิบวินาที ต้องเพิ่ม 39 เฟรม</p>
     <p>ข้อเสนอใช้เสียงพูดกับไอชุดเดียวกันทั้งสองรอบ ค้างหน้าคนฟังก่อนรอบสอง แบ่งเวลา 39 เฟรมจากบทผู้เล่า และย้ายไอมาไว้ก่อนคำเฉลย คิวถัดไปยังเริ่มเฟรม 1292 เหมือนเดิม</p>
     <table><tr><th>คิว</th><th>เฟรมเสนอ</th><th>สิ่งที่ได้ยิน / เห็น</th><th>วิธีกำกับ</th></tr>"""
     + "".join(f"<tr><td>{n or 'เพิ่ม'}</td><td>{a}–{b}</td><td>{line or 'เงียบ'}</td><td>{note}</td></tr>" for n,a,b,_,line,note in timing)
     + """</table><p class="small">24 fps รวมเฟรมแรก เว้นเฟรมท้าย · เสียงตรงกันที่ 832 และ 1072 · ไอที่ 914 และ 1154 · ตรวจความยาวไฟล์เสียงจริงอีกครั้ง</p>"""
     + box("EP025 • ดูไฟก่อนคำนวณ", "แบ่งจอบนล่างค้างให้เห็นป้ายห้างดับสามดวงพร้อมกัน 48f มือถือบนรถไฟ 17:50 เทียบกล้องรถ 17:42 จึงรู้ว่ากล้องรถช้า 8 นาที จากนั้นกลับไปภาพกระเป๋าที่กล้องรถบันทึก 17:46 แก้เป็น 17:54 หลังประตูเปิด 4 นาที ข้อมูลนี้บอกเวลา ไม่ยืนยันว่าใครถือกระเป๋า เก็บตราที่แขนไว้ทีหลัง")
     + box("EP022 • มุกต้องไม่กลบสัญญาณ", "ช่วง 5 เก็บ [ติ๊ด!] เฟรม 1187–1195 รวม 8f ระหว่างคำอุทานกับประโยคถัดไป ไม่ส่งคิวนี้เข้า TTS ช่วง 9 ปล่อยเสียงฝีเท้า 72f จังหวะเสื้อเบอร์ 7 ขึ้นยังไม่ส่งของ ต้องเห็นเบอร์ 9 ชูตอบก่อน")
     + box("EP024 • ทางเลือกบทสั้น", "ช่วง 3 ลอง “เมื่อคืนถนนว่าง เช้านี้มีถุงข้าวค่อย ๆ ขยับเข้าป้อมเองครับ” ช่วง 8 ค่อยให้วินรับข้าวกับการ์ดจากคนขับ เช็กทิศเชือกกับรถจากฉาก EP001 ก่อนลงเส้น"))

def artlink(k):
    return link(k, k) if k in requests else k


for e, title, level, original, hook, key, t, move, edit, joke, canvas, question in reviews:
    meta = season[e]
    lines = ""
    for i, (scene, ids) in enumerate(zip(scenes[e], routes[e]), 1):
        mark = ' class="focus"' if i == int(key) else ""
        lines += (f'<tr{mark}><td>{i:02}</td><td>{scene["time"]}</td>'
                  + f'<td>{h(scene["camera"])}</td><td>{" · ".join(map(artlink, ids.split("+")))}</td></tr>')
    page(e, f'{meta["place"]} &nbsp; / &nbsp; วันที่ {meta["day"]} &nbsp; · &nbsp; {meta["seconds"]} วิ',
         f'{e} &nbsp; {h(title)} {leveltag(level)}',
         f'<p class="lead">“{h(original)}”</p><b>คำถามชวนลุ้น</b>　{question}'
         + grid([box("ฮุกภาพ • 0–3 วิ", hook), box(f"กล้องเสนอ • ช่วง {int(key):02} / {t}", move)])
         + block("จังหวะ", edit) + block("มุก", joke) + block("Canvas", canvas)
         + """<h2>กล้องเดิม R02 และฉากที่เสนอให้ใช้</h2><table class="map">
         <tr><th>ช่วง</th><th>เวลา @24fps</th><th>ภาพเดิมก่อนข้อเสนอด้านบน</th><th>รหัส</th></tr>"""
         + lines + """</table><p class="small">T ฉากเดิม · N ขอฉาก · P ขอพร็อพ · G วาดกราฟิก · O ประกอบอโศก · F1/F2 เทียบงานเดิม · CARD การ์ดจบ</p>""", "episode")


def ticket(k):
    name, views, layers, test = requests[k]
    by_ep = defaultdict(list)
    for e, i, t in uses[k]:
        by_ep[e].append(f"{i:02}")
    listing = "　".join(link(e, e) + " / " + ", ".join(ii) for e, ii in by_ep.items())
    return (f'<section id="{k}"><h2>{k}　{name}</h2><b>{priority(k)}</b> · เริ่ม {ref(uses[k][0])}'
            + block("มุม", views) + block("แยกชั้น", layers) + block("ตรวจรับ", test)
            + f'<p class="small">{listing}</p></section>')


for i in range(0, len(order), 3):
    page("requests" if i == 0 else "art" + str(i), f'ART BRIEF &nbsp; / &nbsp; {i//3+1} of 10',
         "ขอภาพตามลำดับใช้ครั้งแรก",
         "<p>รหัสชั่วคราว N สำหรับฉาก และ P สำหรับพร็อพ แต่ละชุดอาจมีหลายมุม ตัวเลขหลังตอนคือช่วง G1 ตรวจเวลาทุกจุดได้ใน requests.csv ทั้งหมดยังรอรีวิว</p>"
         + "".join(ticket(k) for k in order[i:i+3]), "art")

plates = {}
for k in ["T47", "T48", "T31", "T38", "T43"]:
    with Image.open(ROOT / ART / k / "far.png") as img:
        thumb = img.convert("RGBA")
        thumb.thumbnail((800, 960))
        bg = Image.new("RGB", thumb.size, "#b2d0d8")
        bg.paste(thumb, mask=thumb.getchannel("A"))
        buf = io.BytesIO()
        bg.save(buf, "JPEG", quality=85)
        plates[k] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        print(k, img.size)

demo = """<article id="demo"><header>CAMERA LAB <a href="#start">กลับสารบัญ</a></header>
<h1>ลองจังหวะบนเฟรมตั้ง</h1><div class="lab">
<canvas width="1080" height="1920" aria-label="ตัวอย่างเฟรมแนวตั้ง"></canvas>
<div><label>เลือกตัวอย่าง<select id="mode"><option value="T47">EP003 • T47 ไลน์กว้าง</option>
<option value="T48">EP003 • T48 มุมกลับ</option><option value="T31">EP007 • T31 เบาะหลัง</option>
<option value="T38">EP009 • T38 เคาน์เตอร์</option><option value="T43">EP009 • T43 ทางเดิน</option>
<option value="loop">EP011 • ระยะห่างเสียง</option><option value="sync">EP025 • เวลากล้องสองตัว</option></select></label>
<div id="camera"><label>เลื่อนจุดสนใจในฉาก<input id="pan" type="range" min="-260" max="260" value="0"></label>
<label>ซูมปลายทาง<input id="zoom" type="range" min="100" max="125" value="109"></label>
<label><input id="safe" type="checkbox" checked> แสดงพื้นที่วางหลักฐาน</label></div>
<label>เฟรม <output id="read"></output><input id="pos" type="range" min="0" max="71" value="22"></label>
<button id="play">เล่น</button> <button id="again">เริ่มใหม่</button>
<p id="desc"></p><p class="small">ตัวอย่างจัดภาพและจับเวลาแบบไม่มีเสียง ใช้เฉพาะ far.png ย่อจากคลัง ภาพกราฟิกใช้ทดสอบแนวคิด ยังไม่ใช่ฉากประกอบจริง</p></div></div></article>"""
navigation = "".join(link(k, v) for k, v in [("start", "สารบัญ"), ("rhythm", "จังหวะ"),
    ("demo", "ลองกล้อง"), ("time", "เสียง"), ("requests", "ขอภาพ")])
html = ("<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
        "<title>WIT • S01 / G1 • รีวิว R02</title><style>" + (D/"style.css").read_text()
        + '</style><nav>' + navigation + '</nav><main>' + "".join(pages[:4]) + demo
        + "".join(pages[4:]) + "</main><script>" + (ROOT/CAM).read_text()
        + "\nconst plates = " + json.dumps(plates) + ";\n" + (D/"canvas.js").read_text() + "</script></html>")
report = out / (prefix + "director.html")
report.write_text(html)
files.append(report)
if args.pdf:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME") or shutil.which("chromium"), args=["--disable-gpu"])
        tab = browser.new_page()
        errors = []
        tab.on("pageerror", lambda error: errors.append(str(error)))
        tab.set_content(html)
        tab.evaluate("document.fonts.ready")
        tab.emulate_media(media="print")
        tall = tab.evaluate("""Array.from(document.querySelectorAll('article'))
            .filter(a=>a.offsetHeight>1390).map(a=>[a.id,a.offsetHeight])""")
        assert not tall, tall
        pdf = report.with_suffix(".pdf")
        tab.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
        files.append(pdf)
        tab.emulate_media(media="screen")
        tab.set_viewport_size({"width": 375, "height": 800})
        assert tab.evaluate("document.documentElement.scrollWidth") <= 375
        assert tab.evaluate("[...document.links].every(a=>document.getElementById(a.hash.slice(1)))")
        for mode, f, expected in [("loop", 1072, "รอบสอง"), ("sync", 110, "17:54"), ("T31", 22, "1.09")]:
            tab.select_option("#mode", mode)
            tab.locator("#pos").fill(str(f))
            tab.wait_for_function(f"document.querySelector('#desc').textContent.includes('{expected}')")
        assert not errors, errors
        browser.close()
with ZipFile(out / (prefix + "director.zip"), "w", ZIP_DEFLATED) as bundle:
    for path in files:
        bundle.write(path, path.name)
    for name in ["README.md", "build.py", "canvas.js", "style.css", "assets.txt", "map.txt", "director.txt"]:
        bundle.write(D / name, "review/" + name)
print("Exported", len(pages), "pages")
