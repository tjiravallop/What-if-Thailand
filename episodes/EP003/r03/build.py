"""Export the G1 reading copy. Times are proposed, not a render lock."""
import argparse
import csv
import json
import os
import shutil
import zipfile
from html import escape
from pathlib import Path
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parents[2]
season = here.parents[1] / "S01-story" / "r02"
parser = argparse.ArgumentParser()
parser.add_argument("out", type=Path)
out = parser.parse_args().out.resolve()
out.mkdir(parents=True, exist_ok=True)
prefix = "EP003-G1-R03"
exports = []


def read(path, sep=","):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=sep))


def target(suffix):
    path = out / (prefix + suffix)
    exports.append(path)
    return path


def table(suffix, rows):
    with target(suffix).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def clock(f):
    return f"{f//1440:02}:{f//24%60:02}+{f%24:02}f"


def stamp(f):
    ms = round(f*1000/24)
    return f"00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}"


cast = {a["actor"]: a for a in read(season/"cast.csv") if a["episode"] == "EP003"}
source = read(here/"script.psv", "|")
voices = {"B":"Charon B", "C":"Charon C", "FX":"เว้นคำพูด", "CARD":"การ์ดจบ",
          **{k:v["role"] for k,v in cast.items()}}
sections = ["รั้วด้านใน","เบี้ยขยัน","ใครล็อก","ประตูรถ","เครื่องดับ","สองคนได้ยิน",
            "บ้านเรา","โต๊ะเหล็ก","เหลือเครื่องเดียว","โทรกลับ","แม่ตัดสินใจ","อีกบาน","อีกเบอร์","ใต้พื้น","ส่งต่อ"]
known = {
    "F1": ("อโศก • ภาพย้อน", "episodes/EP001/v1.4/g4/index.json", "เลือกเฟรมเสื้อฟ้าผู้ใหญ่ ต้นแขนขวา เทปเหลือง ตัดก่อนเหตุปะทะ"),
    "F2": ("แตะบัตรและแชต", "episodes/EP002/r03/g2/shots.csv", "เทียบ SH35–38 ใช้การแตะบัตรครั้งเดิม ไม่สร้างเวลาหรือท่าใหม่"),
    "SCAN": ("เครื่องอ่านบัตร", "episodes/EP002/art/props/factory_badge_scanner.svg", "ตรวจตำแหน่งด้านขวาเทียบภาพเดิม ใช้เฉพาะเมื่อต้องประกอบเพิ่ม"),
    "UI": ("มือถือและแชต", "episodes/EP002/art/overlays/village_chat_rumor.html", "อิงฟอนต์และกรอบเดิม วาดสถานะแยกด้วย Canvas แยกเคสอ่อน แดง เข้ม และจอแม่"),
    "CARD": ("ท้ายตอน", "episodes/EP002/art/overlays/ep003_endcard.html", "เปลี่ยนเลขกับชื่อเป็น EP004 • รถรับส่ง"),
}
for key, title, use in [
    ("T47", "ไลน์กว้าง", "ตั้งแกนห้องโหลดซ้าย ทางหนีขวา"),
    ("T48", "ไลน์มุมกลับ", "เปลี่ยนมุมผ่านกลอนประตู รักษาทิศวิ่งไปทางออก"),
    ("T26", "บ้านแม่", "เติมโคมไฟและพัดลม อย่าใช้โต๊ะป้าจิ๋ม"),
    ("T28", "บ้านป้าจิ๋ม", "คงมุมเดิมจากท้าย EP002")]:
    path = Path("creative/environments/handoff") / key
    info = json.loads((root/path/"scene.json").read_text(encoding="utf-8-sig"))
    assert info["status"] == "OWNER_APPROVED"
    known[key] = (title, str(path/"far.png"), use)

for title, path, use in known.values():
    assert (root/path).is_file(), path
new = {}
for line in (season/"review/assets.txt").read_text().splitlines():
    k, *values = line.split("|")
    if k in {"N01","N02","N03","P01","P02"}:
        new[k] = values
keys = {**new, **known}
shots, audio, speech, captions = [], [], [], []
start = 0
# Voicing windows differ from picture cuts. No TTS for holds, signs or FX.
windows = {1:(0,66), 3:(144,228), 28:(2552,2632), 30:(2748,2812), 39:(3446,3520)}
for n, r in enumerate(source, 1):
    assert len(r) == 10 and None not in r and None not in r.values()
    end, scene, who = int(r["end"]), int(r["scene"]), r["voice"]
    assert start < end and who in voices
    assert set(r["cast"].split()) <= cast.keys()
    assert set(r["assets"].split()) <= keys.keys()
    cue = f"Q{n:02}"
    names = " · ".join(k+" "+cast[k]["pair"] for k in r["cast"].split())
    actor = "NARRATOR" if who in ("B","C") else who
    line = r["caption"].replace("/", "\n")
    spoken = "" if who in ("FX","CARD") else line.replace("\n"," ")
    assert line.count("\n") < 2 and (spoken or not line or line.startswith("["))
    a,b = windows.get(n, (start,end))
    assert start <= a < b <= end
    shot = dict(cue=cue, scene=scene, title=sections[scene-1], start=start, end_exclusive=end,
                time=clock(start)+"–"+clock(end), actor=actor, speaker=voices[who],
                pair=cast.get(actor,{}).get("pair",""), script=spoken, voice_in=a if spoken else "", voice_out=b if spoken else "", caption=line,
                cast=names, assets=r["assets"], action=r["action"], camera=r["camera"],
                sound=r["sound"], draw=r["draw"])
    shots.append(shot)
    audio.append(dict(cue=cue, picture_in=start, picture_out=end, caption_in=a if line else "",
                      caption_out=b if line else "", subtitle=line, sound=r["sound"]))
    if spoken:
        speech.append(dict(cue=cue, start=a, end_exclusive=b, seconds=round((b-a)/24,3),
                           actor=actor, speaker=voices[who], pair=shot["pair"], script=spoken))
    if line:
        captions.append(f"{len(captions)+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n")
    start = end

assert start == 3576 and len(shots) == 40
assert [s["end_exclusive"] for s in shots[:3]] == [72,144,240]
assert [s["scene"] for s in shots] == sorted(s["scene"] for s in shots)
assert set(s["scene"] for s in shots) == set(range(1,16))
assert cast["G03"]["pair"] == "W16/T16"
assert shots[27]["actor"] == "WORK" and shots[29]["actor"] == "HOME"
assert 2668 + (windows[28][1] - windows[28][0]) == windows[30][0]
assert shots[-1]["start"] == 3528 and shots[-1]["actor"] == "CARD"
assert all(s["script"] and "[" not in s["script"] for s in speech)
assets = []
for k in keys:
    uses = [s for s in shots if k in s["assets"].split()]
    assert uses
    if k in new:
        name, angle, plan, test = new[k]
        if k == "N03":
            angle += " • ผ่านกระจกหน้าเห็นยามหลังรั้ว"
        if k == "P01":
            plan += " แยกฝาพื้นใต้เบาะ ตอนนี้ใช้เฉพาะสถานะปิด"
        src, state = "", "เสนอขอภาพ"
    else:
        name, src, plan = known[k]
        state, angle, test = "เทียบของเดิม", "", "ตรวจมุมและสิทธิ์ก่อนใช้จริง"
    assets.append(dict(key=k, name=name, status=state, first=clock(uses[0]["start"]),
                       cues=" ".join(s["cue"] for s in uses), angle=angle, layers=plan,
                       check=test, path=src))
table("-shots.csv", shots)
table("-voice.csv", speech)
table("-sound.csv", audio)
table("-assets.csv", assets)
table("-cast.csv", list(cast.values()))
target("-TH.srt").write_text("\n".join(captions), encoding="utf-8-sig")

pages = []


def page(key, title, label, body):
    pages.append(f"""<article id="{key}"><header><a href="#intro">WHAT IF THAILAND　/　003</a>
    <strong>{label}</strong></header><h1>{title}</h1>{body}
    <footer>G1　/　R03　 ·　 24 FPS　 ·　 รอรีวิวและจับเวลาเสียงจริง　 /　 {len(pages)+1:02}</footer></article>""")


def tile(label, text):
    return f'<section><b>{label}</b><div>{text}</div></section>'


def grid(items):
    return '<div class="grid">'+"".join(items)+'</div>'


def quote(text):
    return '<p class="quote">'+text+'</p>'


def link(key, title):
    return f'<a href="#{key}">{title}</a>'


page("intro","คืนที่ไม่มีใครหลับ","บทละเอียด　•　02:29",
     '<p class="meta">โรงงานสมุทรปราการ　 /　 วันที่ 1　 /　 22:45</p>'
     +quote("แม่โทรหาลูกตามปกติ แต่คนที่หันตามเสียงโทรศัพท์ก่อน… คือผู้หญิงเสื้อฟ้า")
     +"""<p>ยามคล้องโซ่จากด้านใน รถรับส่งจอดอยู่นอกรั้ว คนบนรถกำลังจะลง พอเห็นว่าใครวิ่งตามยามมา คนขับถึงเข้าใจว่าทำไมยามถึงยอมอยู่ข้างในคนเดียว</p>
     <p>ในโรงงาน เครื่องจักรหยุดลงครั้งแรกของกะ เสียงมือถือสั่นบนโต๊ะเหล็กดังไปทั้งไลน์ ลูกพิมพ์บอกแม่ว่า “แม่ หนูปลอดภัย” แล้วกดส่งอีกข้อความ “อย่าโทร” แต่ข้อความหลังไปไม่ถึง แม่เลยขอให้ญาติช่วยกันโทร</p>
     <p>พอเสื้อฟ้าเฝ้าเครื่องที่หล่นอยู่ตรงทางออก ลูกกับเพื่อนเหลือเครื่องเดียว ทั้งคู่เร่งเสียงดังสุด วางมันลงในกล่องที่กำลังจะส่งเข้าไปในห้องโหลดของ คนที่ต้องโทรเข้ามาอีกครั้งคือแม่ คราวนี้ข้อความ “อย่าโทร” ดันไปถึงพอดี</p>"""
     + grid([tile("คำถามของคนดู","แม่จะเชื่อข้อความที่เพิ่งเด้ง หรือเสียงลูกที่เพิ่งได้ยิน?"),
             tile("คำตอบในตอน","แม่โทรเข้าเครื่องเพื่อน เสียงดึงเสื้อฟ้าออกจากทางหนี ลูกกลับออกมาได้ แต่รับสายแม่ไม่ได้"),
             tile("มุกที่พาเรื่องไปต่อ","ทั้งบ้านแบ่งงานกันดีจนโทรพร้อมกัน โต๊ะสเตนเลสช่วยขยายเสียงสั่น แม่ต้องบันทึกลูกเพิ่มอีกเบอร์"),
             tile("ภาพสุดท้าย","จากนิ้วแม่ที่บันทึกชื่อ ไปนิ้วคนขับบนพวงมาลัย ใต้เท้าผู้โดยสารมีใครบางคนเคาะสองที")])
     + '<h2>เลือกอ่าน</h2><div class="links">'+ "".join(link(k,v) for k,v in [
         ("read1","บทอ่านครึ่งแรก"),("read2","บทอ่านครึ่งหลัง"),("plan","ผังทางหนีและโทรศัพท์"),("Q01","กำกับรายคิว"),
         ("art","ขอภาพ"),("cast","ตัวละครและเสียง")])+'</div>'
     + '<p class="small">อิงบทยาว R02 และผลรีวิว f970073 · กำกับเป็น 40 คิวภาพ G1 สำหรับทำบอร์ดต่อ ตำแหน่งและเวลาทุกจุดเป็นข้อเสนอ</p>')

silent = {10:"รั้วสะเทือน ไฟถอยติด รถถอยห่าง",13:"มอเตอร์ดับ เว้นเงียบ แล้วมือถือเริ่มสั่น",
          22:"ครืด… ตึง! เครื่องสีอ่อนตกข้างเท้าเสื้อฟ้า",29:"กล่องไหลพ้นผนัง แม่เปิดฟังเสียงจากเครื่องเพื่อน",
          31:"แม่กดโทรกลับ เครื่องแดงดังในห้องโหลด เสื้อฟ้าพุ่งตามเสียง",
          36:"แม่พิมพ์ชื่อลูกลงในสมุดโทรศัพท์ หยุดคิด แล้วเติม “อีกเบอร์”",
          38:"ก๊อก ก๊อก… ฝาใต้รองเท้าขยับสองที",40:"ตัดดำ  EP004 • รถรับส่ง"}
notes = {1:"โซ่คล้องจากด้านใน เงาวิ่งมาทางยาม", 5:"ไฟเขียวรับบัตร ผ้าพันต้นแขนขวา เทปเหลือง",
         7:"เสียงวิทยุเมื่อหนึ่งนาทีก่อน",16:"ส่งสองฟอง คำว่าอย่าโทรยังหมุน",19:"ญาติสองคนตอบพร้อมกัน",
         26:"รางซ้ายส่งของ ประตูขวาทางหนี",28:"กระซิบส่งข้อความเสียงจากแชตเครื่องแดง",
         30:"ข้อความค้างส่ง “อย่าโทร” เพิ่งเด้งขึ้นมา",35:"แม่ได้รับ SMS จากเบอร์ยาม “แม่ หนูออกมาแล้ว ยืมมือถือพี่ยาม”"}
for idx, bounds in enumerate([(1,19),(20,40)],1):
    body = '<small>เวลาเริ่มอ่านหรือคิวภาพเป็น นาที:วินาที + เฟรม · ข้อความสีเทาและในวงเล็บไม่ต้องพากย์</small>'
    for n in range(bounds[0],bounds[1]+1):
        s = shots[n-1]
        line = escape(s["script"]) or "["+silent[n]+"]"
        extra = '<small>'+notes[n]+'</small>' if n in notes else ""
        label = {"NARRATOR":"เล่า","GUARD":"ยาม","HOME":"แม่","WORK":"เสื้อครีม","RUN":"ผู้โดยสาร",
                 "FX":"ภาพ / เสียง","CARD":"การ์ด"}[s["actor"]]
        body += f'<div class="line"><a href="#{s["cue"]}">{clock(s["voice_in"] if s["script"] else s["start"])}</a><b>{label}</b><div>{line}{extra}</div></div>'
    page(f"read{idx}", ["ใครล็อกประตูโรงงาน?","แม่… โทรกลับมาเดี๋ยวนี้เลย"][idx-1],
         f"บทอ่าน　/　{idx} จาก 2",body)

diagram = """<svg viewBox="0 0 900 395" role="img" aria-label="ห้องโหลดซ้ายและทางหนีขวา">
<defs><marker id="a" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#be4528"/></marker><marker id="b" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#04756a"/></marker></defs>
<rect width="900" height="395" rx="14" fill="#f1efe8"/>
<path d="M20 210V20H880V210H790M662 210H20M285 20V66M285 107V130M285 190V210" stroke="#203643" stroke-width="9" fill="none"/>
<rect x="157" y="70" width="340" height="33" fill="#cdc8bc"/>
<path d="M490 86H171" stroke="#be4528" stroke-width="6" marker-end="url(#a)"/>
<rect x="98" y="61" width="62" height="50" fill="#c18d56"/><rect x="108" y="73" width="42" height="25" rx="4" fill="#a63119"/>
<path d="M555 148H120" stroke="#be4528" stroke-width="6" stroke-dasharray="12 7" marker-end="url(#a)"/>
<path d="M566 90H726V342" stroke="#04756a" stroke-width="7" fill="none" marker-end="url(#b)"/>
<path d="M16 295H663M790 295H882" stroke="#203643" stroke-width="10"/>
<rect x="180" y="282" width="205" height="26" fill="#b25933"/>
<rect x="44" y="322" width="240" height="54" rx="10" fill="#2a4351"/>
<g font-size="21" font-weight="bold" fill="#203643"><text x="45" y="48">ห้องโหลดของ</text><text x="310" y="54">ช่องกล่อง • รางมือ</text>
<text x="300" y="184">บานเลื่อน • เสื้อฟ้าวิ่งตามเสียง</text>
<text x="525" y="60">เสา</text><text x="661" y="60" fill="#04756a">ทางคนหนี</text>
<text x="540" y="134">เครื่องแรก</text><text x="42" y="261">รั้วรถ • โซ่ยังล็อก</text>
<text x="562" y="260">ป้อมยาม</text><text x="745" y="259">ประตูเล็ก</text>
<text x="81" y="356" fill="white">รถรับส่งถอยออก</text><text x="742" y="357">จุดปลอดภัย</text></g></svg>"""
moments = [
    (1443,"ลูกส่งสองข้อความ","เครื่องสีอ่อนยังอยู่ในมือ • ฟองที่สองค้าง","แม่เห็นเพียง “แม่ หนูปลอดภัย”"),
    (1954,"เครื่องแรกหล่น","เสื้อฟ้าเฝ้าเครื่องสีอ่อนบนพื้น","ญาติพยายามโทรติดกัน"),
    (2552,"ลูกส่งเสียง","เพื่อนยื่นเคสแดงให้ • อัดเสียงถึง f2632","มีห้องแชตเก่ากับเพื่อนของลูก"),
    (2668,"แม่เปิดฟัง","กล่องกับเคสแดงพ้นผนังแล้ว","ฟัง 80f เท่ากับตอนอัด ไม่เปิดเสียงซ้ำให้ผู้ชม"),
    (2703,"ข้อความเก่าเพิ่งถึง","มือถือสีอ่อนยังอยู่บนพื้น","เห็น “อย่าโทร” ขณะเสียงลูกยังเล่นอยู่"),
    (2748,"ฟังจบ","กล่องจอดในห้องโหลดของ","แม่บ่นเบา ๆ แล้วเลือกโทรกลับจากแชตเพื่อน"),
    (2816,"โทรกลับ","เสียงดังจากเคสแดงฝั่งห้องโหลด","แม่รอสาย ลูกไม่มีเครื่องให้รับ"),
    (2892,"ปิดบานเลื่อน","เพื่อนลงกลอน ยามไขประตูเล็ก","เสียงเรียกเข้ายังดังต่อหลังประตู"),
    (3096,"ส่งข่าว","ลูกยืมเครื่องสีเข้มของยาม","แม่ได้รับ SMS แล้วบันทึก “ลูก อีกเบอร์”")]
lab = """<div id="lab"><b>ซ้อมลำดับภาพ • เลื่อนทีละเหตุการณ์</b>
<input type="range" aria-label="เหตุการณ์" id="step" min="0" max="8" value="4">
<p id="when"></p><div class="grid"><section><b>โรงงาน</b><div id="left"></div></section>
<section><b>บ้านแม่</b><div id="right"></div></section></div></div>"""
page("plan","กล่องไปซ้าย คนออกขวา","ผังกำกับ　/　ไม่ใช่ภาพจริง",diagram
     +'<p class="small">เส้นทึบสีอิฐคือกล่อง เส้นประคือเสื้อฟ้า ลูกศรเขียวคือคนหนี คนลอดช่องรางไม่ได้ ต้องเข้าทางบานเลื่อน เมื่อเท้าหลังพ้นจึงปิดบานนี้</p>'
     +lab+'<h2>สายที่รับไม่ได้</h2>'
     + "".join(f'<div class="line"><span>{clock(f)}</span><b>{title}</b><div>{a} · {b}</div></div>' for f,title,a,b in moments))
for i, title in enumerate(["คนที่อยู่ในรั้ว","รถที่ห้ามเปิดประตู","เมื่อเครื่องจักรเงียบ","สายที่มาไม่ถึง",
                           "โต๊ะสเตนเลส","โทร หรือไม่โทร","คนที่กดรับไม่ได้","เสียงจากข้างล่าง"]):
    body = ""
    for s in shots[i*5:i*5+5]:
        q = s["cue"]
        spoken = escape(s["script"] or s["caption"] or "—")
        if s["script"] and (s["voice_in"],s["voice_out"]) != (s["start"],s["end_exclusive"]):
            spoken += f' <small class="window">พูด {clock(s["voice_in"])}–{clock(s["voice_out"])}</small>'
        body += f"""<div class="shot" id="{q}"><div class="bar"><b>{q}　{clock(s["start"])} – {clock(s["end_exclusive"])}</b>
        <span>{s["title"]}　/　{s["assets"]}</span></div>
        <div class="say">{s["speaker"]}　{spoken}</div>
        <div><b>ภาพ</b>　{s["action"]}</div><div><b>กล้อง</b>　{s["camera"]}</div>
        <div><b>เสียง</b>　{s["sound"]}</div><div><b>วาด</b>　{s["draw"]}</div></div>"""
    page("unit"+str(i),title,f"คิวกำกับ　/　{i+1} จาก 8",body)

page("art","ภาพที่ต้องขอเพิ่ม","02 ภาพ　/　เสนอ 5 ชุด",
     '<p>เลข N และ P คือรหัสคำขอจากบทยาว ใช้ชั่วคราวจนกว่าจะรับเข้าคลัง ตรวจของเดิมก่อนวาดจริง</p>'
     + "".join(tile(a["key"]+"　"+a["name"]+"　 ·　"+a["first"],
                    a["angle"]+"<br>"+a["layers"]+"<br><strong>ตรวจ</strong>　"+a["check"]+"<small>"+a["cues"]+"</small>")
               for a in assets if a["key"] in new)
     +'<p>T47 และ T48 ปรับแสง 19:15 ไป 22:45 ให้ตรงกันทั้งสองมุม บ้านแม่ T26 แยกจาก T28 ของป้าจิ๋ม ตรวจไฟล์อ้างอิงและจุดใช้ในตาราง assets.csv</p>')
page("cast","ล็อกคนและเสียง","01 บท　/　ก่อนส่งต่อ",
     grid([tile(a["actor"]+"　"+a["pair"],a["role"]) for a in cast.values()])
     +"""<h2>ใครอยู่ในภาพ</h2><p>เสื้อฟ้าทิ้งคิว 084 ไปแล้ว ห้ามนำบัตรคิวกลับมาในโรงงาน ไม่มี G01 หรือ G02 ในกะนี้ ยามกับผู้โดยสารใช้ฐาน 21 คนละชุด ห้ามใส่เครื่องแบบยามให้คนบนรถ ทุกคนเป็นผู้ใหญ่ ไม่มีภาพกัด เลือด หรือเสียงเด็ก</p>
     <h2>ทิศทางเสียง</h2><p>Charon B พูดเหมือนเล่าให้เพื่อนฟัง มุกเล่นหน้าตาย C ลดเสียงเมื่อมีคนเข้ามาใกล้ แม่ห่วงลูกก่อนจะบ่น ยามผ่านวิทยุ ผู้โดยสารอยู่ท้ายรถ เลือกเสียงตัวละครจริงหลังฟังเทสต์ ไม่ให้อ่านชื่อคิวหรือข้อความในวงเล็บ</p>
     <p>ข้อเสนอพื้นเสียง ใช้มอเตอร์เป็นจังหวะจนถึง Q13 เว้นดนตรีให้โทรศัพท์ครองพื้นที่ถึง Q22 จึงค่อยเติมจังหวะต่ำเบา ๆ ตอนวางแผน ถอยออกก่อนแม่ฟังข้อความ Q29 ปล่อยเสียงเรียกเข้าเดี่ยว ๆ ใน Q31 และเสียงพัดลมใน Q36 งดเสียงตกใจทับก๊อกสองที</p>
     <h2>ก่อนล็อกเวลา</h2><p>ฟัง 0–10 วินาทีและดูซ้ำแบบปิดเสียง ตรวจว่าเห็นยามอยู่ฝั่งเดียวกับเงา ตรวจเครื่องแรกกับเครื่องแดงคนละตำแหน่งก่อนแม่โทรกลับ ตรวจกลอนปิดหลังเท้าพ้น ตรวจว่าแม่ยังไม่ได้คุยกับลูกสด ๆ และคนใต้รถยังไม่ตอบเป็นคำพูด</p>
     <p class="small">แนวตั้ง 1080 × 1920 เว้นพื้นที่ซับและ UI ขวา ใช้ safe zone x 60–900, y 260–1440 สำหรับหลักฐานสำคัญ ตรวจฉบับย่อ 540p ภายหลัง · ดูเส้นทางไฟล์อ้างอิงจริงใน assets.csv</p>""")

css = (here/"style.css").read_text()
nav = "".join(link(k,v) for k,v in [("intro","เรื่อง"),("read1","บทพูด"),("plan","ผัง"),("Q01","คิวภาพ"),("art","ขอภาพ"),("cast","ตัวละคร")])
html = f"""<!doctype html><html lang="th"><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP003 • คืนที่ไม่มีใครหลับ | G1 R03</title><style>{css}</style>
<nav>{nav}</nav><main>{''.join(pages)}</main><script>
const beats = {json.dumps(moments,ensure_ascii=False)};
const el = name=>document.getElementById(name);
function show() {{
  const [f,title,left,right]=beats[Number(el('step').value)];
  el('when').textContent='เฟรม '+f+'　/　'+title;
  el('left').textContent=left;
  el('right').textContent=right;
}}
el('step').oninput=show;show();
</script></html>"""
target(".html").write_text(html)
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROME") or shutil.which("chromium"),args=["--disable-gpu"])
    tab = browser.new_page(viewport={"width":375,"height":800})
    errors = []
    tab.on("pageerror",lambda e:errors.append(str(e)))
    tab.set_content(html)
    tab.evaluate("document.fonts.ready")
    assert tab.evaluate("document.documentElement.scrollWidth") <= 375
    assert tab.evaluate("[...document.links].every(a=>document.getElementById(a.hash.slice(1)))")
    tab.locator("#step").fill("6")
    assert "2816" in tab.locator("#when").inner_text() and not errors
    tab.set_viewport_size({"width":1000,"height":1414})
    tab.emulate_media(media="print")
    tall = tab.evaluate("[...document.querySelectorAll('article')].filter(a=>a.offsetHeight>1400).map(a=>[a.id,a.offsetHeight])")
    assert not tall,tall
    tab.pdf(path=str(target(".pdf")),prefer_css_page_size=True, print_background=True)
    browser.close()
with zipfile.ZipFile(out/(prefix+".zip"),"w",zipfile.ZIP_DEFLATED) as z:
    for f in exports:
        z.write(f,f.name)
    for f in ("README.md","build.py","script.psv","style.css"):
        z.write(here/f,"r03/"+f)
print(len(shots),"picture cues",len(speech),"voice lines",len(captions),"subtitles",start,"frames",len(pages),"pages")
