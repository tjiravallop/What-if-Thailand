import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request as u
import wave

ROOT = pathlib.Path.cwd()


def get_api_key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    vault_glob = list(
        pathlib.Path.home().glob(
            "Library/Application Support/OpenBot/agent-api-keys/.vault/*/GEMINI_API_KEY"
        )
    )
    for p in vault_glob:
        txt = p.read_text(encoding="utf-8").strip()
        if txt:
            return txt
    raise RuntimeError("GEMINI_API_KEY not found in environment or local vault")


def call_gemini(api_key: str, model: str, parts: list, config: dict):
    req = u.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        json.dumps({"contents": [{"parts": parts}], "generationConfig": config}).encode(),
        {"x-goog-api-key": api_key, "Content-Type": "application/json"},
    )
    with u.urlopen(req, timeout=240) as res:
        r = json.load(res)["candidates"][0]
        print("FINISH:", r.get("finishReason"), r.get("finishMessage"), flush=True)
        return r["content"]["parts"]


def run_one(ep_id: int):
    api_key = get_api_key()
    episodes = json.loads((ROOT / "episodes.json").read_text(encoding="utf-8"))
    ep = {e["id"]: e for e in episodes}[ep_id]
    d = ROOT / f"{ep_id:02d}"
    d.mkdir(parents=True, exist_ok=True)
    scenes = ep["scenes"]
    acts = [s["spoken"] for s in scenes]
    n_acts = len(acts)
    lang = ep.get("lang", "th").lower()
    script = "\n\n".join(acts)

    if lang == "th":
        assert not re.search(r"ครับ|ค่ะ|คะ(?:[ ?]|$)", script), f"gendered ending in ep {ep_id}"
    (d / "script.txt").write_text(script, encoding="utf-8")

    voice = d / "voice.wav"
    proof_p = d / "proof.json"

    for attempt in range(3):
        try:
            if not voice.exists():
                parts = call_gemini(
                    api_key,
                    "gemini-2.5-flash-preview-tts",
                    [{"text": ep["stylePrompt"] + "\n\n" + script}],
                    {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {
                            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": ep["voice"]}}
                        },
                    },
                )
                with wave.open(str(voice), "wb") as w:
                    w.setparams((1, 2, 24000, 0, "NONE", ""))
                    w.writeframes(base64.b64decode(parts[0]["inlineData"]["data"]))

            dur = float(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)]
                )
            )
            print(f"VOICE {ep_id:02d} ({ep['voice']}, {n_acts} scenes) dur={dur:.2f}s", flush=True)

            if not proof_p.exists():
                mp3 = subprocess.check_output(
                    ["ffmpeg", "-loglevel", "error", "-i", str(voice), "-ar", "24000", "-ac", "1", "-f", "mp3", "-"]
                )
                if lang == "th":
                    prompt = (
                        f"ฟังเสียงภาษาไทยนี้จริง ตรวจทุกคำเทียบบททั้ง {n_acts} ย่อหน้า "
                        "รายงานเฉพาะข้อผิดพลาดจริงที่เปลี่ยนความหมาย อ่านเพี้ยน เลขผิด คำตก เสียงซ้ำ เสียงขาด หรือมีคำลงท้ายระบุเพศ "
                        "ถ้าไม่มีข้อผิดพลาดให้ใส่ OK พร้อมระบุวินาทีเริ่มของแต่ละย่อหน้าแบบวินาทีสะสมให้ครบทุกย่อหน้า "
                        f"(รวม {n_acts} ค่า ค่าแรกเป็น 0) และประเมินจังหวะการพูด (comfortable / too_slow / too_fast) "
                        'ตอบเป็น JSON เท่านั้น: {"starts":[0,...],"errors":"OK","pacing":"comfortable","numbers":"ตัวเลขที่ได้ยินจริง"}\n\n'
                        + script
                    )
                else:
                    prompt = (
                        f"Listen to this English narration and audit every word against the {n_acts} paragraphs. "
                        "Report only real meaning-changing errors, mispronunciations, wrong numbers, repeated phrases, or cutoffs. "
                        f"If clean, set errors to OK. Provide exact cumulative start timestamps in seconds for all {n_acts} paragraphs (first is 0) "
                        "and pacing (comfortable / too_slow / too_fast). "
                        'Return JSON only: {"starts":[0,...],"errors":"OK","pacing":"comfortable","numbers":"heard figures"}\n\n'
                        + script
                    )
                res_parts = call_gemini(
                    api_key,
                    "gemini-flash-latest",
                    [
                        {"text": prompt},
                        {"inlineData": {"mimeType": "audio/mpeg", "data": base64.b64encode(mp3).decode()}},
                    ],
                    {"responseMimeType": "application/json"},
                )
                proof = json.loads(res_parts[-1]["text"])
                proof_p.write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"PROOF {ep_id:02d}:", json.dumps(proof, ensure_ascii=False), flush=True)
            return
        except Exception as e:
            print(f"ERR {ep_id:02d} try {attempt + 1}: {str(e)[:220]}", flush=True)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Failed ep {ep_id}")


if __name__ == "__main__":
    targets = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [1]
    for idx in targets:
        run_one(idx)
