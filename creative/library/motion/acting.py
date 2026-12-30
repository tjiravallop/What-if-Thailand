"""Offline search. Match the registry first, then rank reusable combinations."""
import argparse
import json
from collections import Counter
from pathlib import Path

def load(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding='utf8'))

db = load('motions.json')
index = {m['id']: m for m in db['motions']}
recipes = load('acting-recipes.json')

def refs(r):
    return [b[k] for b in r['beats'] for k in ('id','overlay') if k in b]

def check(r):
    for key in refs(r):
        row = index.get(key)
        if not row or row['status']=='MISSING' or row['domain']!='human':
            raise ValueError('Check source before acting: '+key)

def search(situation, emotion=''):
    words = situation.casefold().split()
    mood = emotion.casefold().strip()
    results = []
    for r in recipes:
        check(r)
        ids = refs(r)
        text = ' '.join([r['id'],r['situation'],*ids,*(index[i]['label'] for i in ids)]).casefold()
        score = sum(w in text for w in words)
        if words and not score:
            continue
        if mood and mood not in r['emotion'].casefold():
            continue
        results.append((score,r))
    return [r for score,r in sorted(results,key=lambda item:-item[0])]

def priorities():
    uses = Counter(i for r in recipes for i in refs(r))
    links = Counter(i for q in db['requests'] for i in set(q['ids']))
    for i in sorted(index,key=lambda k:(-uses[k],-links[k],k)):
        row = index[i]
        if row['status']=='ADAPT':
            print(uses[i],links[i],row['group'],i,row['label'],sep='\t')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('situation',nargs='?',default='')
    parser.add_argument('--emotion',default='')
    parser.add_argument('--adapt',action='store_true')
    parser.add_argument('--json',action='store_true')
    a = parser.parse_args()
    if a.adapt:
        priorities()
    else:
        matches = search(a.situation,a.emotion)
        if not matches:
            raise SystemExit('No recipe match. Check find.py before reporting MISSING.')
        if a.json:
            if len(matches)!=1:
                raise SystemExit('Choose a single recipe ID first')
            print(json.dumps({'recipe':matches[0]},ensure_ascii=False))
        else:
            for r in matches:
                print(r['id'],r['emotion'],r['situation'],*refs(r))
