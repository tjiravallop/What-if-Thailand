"""Search the offline inventory without loading the renderer."""
import argparse
import json
from pathlib import Path

data = json.loads(Path(__file__).with_name("motions.json").read_text(encoding="utf8"))
parser = argparse.ArgumentParser()
parser.add_argument("term", nargs="?", default="")
parser.add_argument("--status", choices=data["count"])
parser.add_argument("--domain", choices=["human", "zombie", "mixed", "prop"])
parser.add_argument("--detail", action="store_true")
parser.add_argument("--route", choices=["native","adapter"])
args = parser.parse_args()
term = args.term.casefold()
matches = []
for row in data["motions"]:
    if args.status and args.status != row["status"]:
        continue
    if args.domain and args.domain != row["domain"]:
        continue
    call = row.get("oneScene", {})
    if args.route == "native" and not call:
        continue
    if args.route == "adapter" and not row.get("adapter"):
        continue
    links = [q for q in data["requests"] if row["id"] in q["ids"]
             and term and term in (q["code"] + " " + q["label"]).casefold()]
    words = [row["id"], row["label"], row["group"], row.get("master", ""),
             call.get("motion", ""), *call.get("aliases", [])]
    if not links and not any(term in word.casefold() for word in words):
        continue
    matches.append((row, links))
for row, links in sorted(matches, key=lambda x: (x[0]["id"].casefold() != term, list(data["count"]).index(x[0]["status"]))):
    if args.detail:
        print(json.dumps(dict(row, adjustments=data["controls"][row["controls"]],
                              relatedRequests=links), ensure_ascii=False))
    else:
        print(row["status"], row["id"], row["domain"], row["label"],
              ("motionTrack/" + row["id"] if row.get("adapter") else row.get("oneScene", {}).get("motion", "-")),
              " ".join(q["code"] for q in links))
if not matches:
    raise SystemExit("ไม่พบคำค้น ลองคำอื่นก่อนสรุปว่าขาดท่า")
