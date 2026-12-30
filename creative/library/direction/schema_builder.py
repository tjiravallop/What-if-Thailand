"""Regenerate the strict interchange schema with python schema_builder.py."""
import json
from pathlib import Path


def obj(**fields):
    return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)


def array(item, minimum=1):
    return dict(type="array", items=item, minItems=minimum)


def enum(*values):
    return dict(enum=list(values))


text = dict(type="string", minLength=1, pattern=r"\S")
frame = dict(type="integer", minimum=0)
resource = obj(id=dict(anyOf=[text, dict(type="null")]), need=text,
               status=enum("READY","ADAPT","MISSING"), rights=text)
ref = {"$ref":"#/$defs/resource"}
event = obj(frame=frame, type=enum("sound","silence","visual","roomTone"), sound={"anyOf":[ref,enum(None)]})
action = obj(role=text, character=ref, emotion=text, acting=text, motion=ref, events=array(event))
shot = obj(id=text, startFrame=frame, endFrame=frame, intent=text, reason=text, audit=text, lockReason=dict(type="string"),
           pattern=ref, camera=ref, recipe={"anyOf":[ref,enum(None)]}, actions=array(action),
           props=array(ref,0), transition=enum("cut","match","establish","hold"),
           continuity=obj(axis=enum("LR","RL"), anchor=text, fromShot={"anyOf":[text,enum(None)]}))
beat = obj(id=text, source=text, pace=enum("rush","rest","normal"), shots=array(shot))
scene = obj(id=text, stakes=text, environment=ref, terrain=ref, beats=array(beat))
plan = obj(version=enum("direction/1"), title=text, fps=enum(24), totalFrames=frame,
           gate=enum("HOLD"), sources=dict(type="object"), scenes=array(scene),
           gaps=array(text,0))
plan["$schema"]="https://json-schema.org/draft/2020-12/schema"
plan["$defs"]={"resource":resource}

if __name__ == "__main__":
    Path(__file__).with_name("shot-plan.schema.json").write_text(json.dumps(plan,indent=2)+"\n")
