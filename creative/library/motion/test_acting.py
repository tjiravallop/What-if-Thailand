"""Offline recipe and handoff checks. Run from the library directory."""
from collections import Counter
import jsonschema
from acting import check, index, load, recipes, refs, search

schema = load('acting.schema.json')
jsonschema.Draft202012Validator.check_schema(schema)
assert len(index) == 233
assert len({r['id'] for r in recipes}) == 8
assert len({i for r in recipes for i in refs(r)}) == 17
for recipe in recipes:
    check(recipe)
    jsonschema.validate({'recipe': recipe}, schema)
    assert search(recipe['id']) == [recipe]
assert search('เดิน','ระแวง') == [recipes[2]]
assert not search('unlisted-action')
report = load('acting-qa.json')
events = load('acting-events.json')['events']
assert len(report) == 24
assert all(not q['cross'] and q['slip'] == 0 for q in report)
assert sum(row['frames'] for row in report) == 856 * 3
assert Counter(e['actor'] for e in events) == {f'ACT{i}':31 for i in range(1,4)}
last = {}
for e in events:
    assert 0 <= e['frame'] < 856 and e['foot'] == e['part'][0]
    assert e['motion'] in index
    if e['type'] == 'foot_contact':
        assert e['frame'] - last.get(e['actor'], -4) >= 4
        last[e['actor']] = e['frame']
print('OK: schema, 8 recipes, 17 sources, 3 casts, 93 events')
