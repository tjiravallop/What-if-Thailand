"""Select a body cue from the existing catalogue and validate the 02 handoff."""
from pathlib import Path
import json
import argparse
import jsonschema

def read(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding="utf8"))

book = read("catalog.json")

def select(term, intensity=80, style="Cinematic", onset=8, hold=24, release=8):
    matches = [k for k,v in book.items() if term.casefold() in (k+" "+v[0]+" "+v[1]).casefold()]
    if len(matches)!=1:
        raise ValueError(f"Select one catalogue entry. Matches {matches}")
    key=matches[0]
    cue=dict(emotion=key,intensity=intensity,actingStyle=style,bodyAction=book[key][0],
             gazeTarget=None,onsetFrames=onset,holdFrames=hold,releaseFrames=release)
    jsonschema.validate(cue,read("emotion.schema.json"))
    return cue

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("term")
    p.add_argument("--style",default="Cinematic")
    p.add_argument("--intensity",type=int,default=80)
    args=p.parse_args()
    print(json.dumps(select(args.term,args.intensity,args.style),ensure_ascii=False))
