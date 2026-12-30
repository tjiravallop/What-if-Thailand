import json
import unittest
from copy import deepcopy

from director import (Catalog, HERE, SCHEMA, gaps, listing, plan, review, shots,
                      timeline, validate)
from schema_builder import plan as generated_schema


class DirectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = Catalog()
        cls.docs = {n: json.loads((HERE/"examples"/(n+".json")).read_text())
                    for n in ("suspense", "chase", "drama")}

    def setUp(self):
        self.data = plan(self.docs["drama"], 135, self.cat)
        self.rows = [s for _,_,s in shots(self.data)]

    def reject(self, tag):
        self.assertIn(tag, " ".join(validate(self.data,self.cat)))

    def test_matrix_and_snapshots(self):
        self.assertEqual(SCHEMA.schema, generated_schema)
        SCHEMA.check_schema(generated_schema)
        self.assertEqual(len(self.cat.patterns),33)
        for name,doc in self.docs.items():
            for sec in [60,90,135]:
                with self.subTest(name=name,sec=sec):
                    data = plan(doc,sec,self.cat)
                    self.assertEqual(validate(data,self.cat),[])
                    out = timeline(data)
                    self.assertEqual([f for b in out["beats"] for f in range(b["f0"],b["f1"]+1)],
                                     list(range(sec*24)))
                    if doc["seconds"]==sec and self.cat.pins["terrain"]:
                        for suffix,content in [(".md",listing(data,self.cat)),(".onescene.json",out),
                                               (".plan.json",data)]:
                            raw=(HERE/"examples"/(name+suffix)).read_text()
                            self.assertEqual(content,raw if suffix==".md" else json.loads(raw))

    def test_multiple_scenes_and_text(self):
        doc=deepcopy(self.docs["chase"])
        other=deepcopy(doc["scenes"][0])
        other.pop("beats")
        other.update(axis="RL",script="เขาชะงัก\nเงียบ | คุณจะเปิดไหม")
        doc["scenes"].append(other)
        data=plan(doc,90,self.cat)
        self.assertFalse(validate(data,self.cat))
        self.assertEqual(data["scenes"][1]["beats"][0]["shots"][0]["transition"],"establish")

    def test_time_and_event(self):
        self.rows[4]["startFrame"]+=1
        self.rows[5]["startFrame"]-=1
        self.rows[6]["actions"][0]["events"][1]["frame"]=self.rows[6]["endFrame"]
        for tag in ("OVERLAP","FRAME_GAP","EVENT_RANGE"):
            self.reject(tag)

    def test_typed_and_fake_id(self):
        for k in ["motion","character"]:
            self.rows[4]["actions"][0][k]["id"]="not-in-catalog"
        self.rows[2]["camera"]=self.cat.ref("motion","freeze")
        self.reject("INVALID_ID")
        self.assertIsNone(self.cat.ref("motion","unknown")["id"])

    def test_rights(self):
        self.assertTrue(validate(self.data,self.cat,release=True))
        self.rows[0]["camera"]["rights"]="approved"
        self.reject("RIGHTS")
        self.rows[1]["props"].append(self.cat.ref("prop","prop:T10.helmet"))
        self.reject("RIGHTS_BLOCKED")

    def test_cast(self):
        lead=self.rows[0]["actions"][0]["character"]
        for s in self.rows:
            a=s["actions"][0]
            if a["role"]=="เจ้าของห้อง":
                a["character"]=lead
        self.reject("CAST_COLLISION")
        self.rows[3]["actions"][0]["character"]=self.cat.ref("character","actor:02/02A")
        self.reject("CAST_DRIFT")
        self.assertTrue(list(self.cat.cast_errors({"new":self.cat.ref("character","actor:02/02A")})))

    def test_axes_hook_and_repetition(self):
        self.rows[1]["recipe"]=None
        self.rows[4]["continuity"]["axis"]="LR"
        self.rows[3]["camera"]=self.rows[2]["camera"]
        for tag in ("AXIS_FLIP","REPEATED_CAMERA","HOOK"):
            self.reject(tag)

    def test_gap_and_structure(self):
        self.data["gaps"]=[]
        self.reject("GAP_LIST")
        del self.rows[0]["props"]
        self.reject("SCHEMA")

    def test_no_terrain(self):
        cat=deepcopy(self.cat)
        cat.records["terrain"]={}
        cat.pins["terrain"]=None
        data=plan(self.docs["chase"],90,cat)
        self.assertIn("MISSING terrain S01_FLAT",gaps(data))
        self.assertFalse(validate(data,cat))

    def test_problem_and_review(self):
        doc=deepcopy(self.docs["drama"])
        self.assertIn("DIR-FP-01",[s["pattern"]["id"] for s in self.rows])
        doc["scenes"][0]["beats"][1]={"text":"เฉลยทันที","problem":"claim_vs_reality"}
        data=plan(doc,60,self.cat)
        self.assertEqual(data["scenes"][0]["beats"][1]["shots"][0]["pattern"]["id"],"DIR-RV-03")
        self.assertTrue(any("เบาะแส" in x for x in review(data,self.cat)))


if __name__=="__main__":
    unittest.main()
