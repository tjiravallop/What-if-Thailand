"""Validate a batch, embed its actual source layers in an offline viewer and package it."""
import argparse
import base64
import csv
from datetime import date
import json
from math import isfinite
from pathlib import Path
from urllib.parse import urlparse
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

ROOT=Path(__file__).resolve().parent
FILES=['far.png','mid.png','near.png','scene.json']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def numbers(x,n):
    return isinstance(x,list) and len(x)==n and all(type(a) in [float,int] and isfinite(a) for a in x)


def check(folder,job):
    for name in FILES:
        require((folder/name).is_file(), 'missing '+name)
    scene=json.loads((folder/'scene.json').read_text(encoding='utf-8-sig'))
    require(scene['id']==job['id'] and scene['camera']==job['camera'],'id / camera mismatch')
    require(type(scene['version']) is int and scene['version']>=1,'bad version')
    for k in ['anchor','changes','direction']:
        require(isinstance(scene.get(k),str) and scene[k].strip(), 'missing '+k)
    require(isinstance(scene['references'],list) and scene['references'],'no references')
    for ref in scene['references']:
        for k in ['page','photoDate','dateEvidence','author','license','licenseURL']:
            require(isinstance(ref.get(k),str) and ref[k].strip(),'missing '+k)
        for k in ['page','licenseURL']:
            url=urlparse(ref[k])
            require(url.scheme in ('http','https') and url.hostname and not url.hostname.endswith('.invalid'),'bad URL')
        require(date.fromisoformat(ref['photoDate']).year==2026,'check photo date separately')
        require(ref['license'] in ['CC0','PD','CC BY 4.0'],'requires separate rights review')
    t=scene['travel']
    require(numbers(t,3) and 0<=t[0]<t[1]<t[2]<=260,'bad pan distances')
    marks=scene['marks']
    if job['camera']=='AERIAL':
        require(marks==[],'aerial must have no side-view cast')
    else:
        require(isinstance(marks,list) and len(marks)==3,'expected three marks')
        ly=lh=0
        for mark in marks:
            require(numbers(mark,5),'mark needs [y,x,height,left,right]')
            y,x,h,l,r=mark
            require(0<=l<x<r<=1080 and ly<y<=1920 and lh<h<y and t[0]<x<1080-t[0],'bad marks or order')
            ly,lh=y,h
    for i,name in enumerate(FILES[:3]):
        with Image.open(folder/name) as pic:
            require(pic.format=='PNG' and pic.size==(1600,1920),'wrong size or format '+name)
            pic.load()
            alpha=pic.convert('RGBA').getchannel('A')
            if i==0:
                margin=int(260-t[0])
                require(alpha.crop((margin,0,1600-margin,1920)).getextrema()==(255,255),'holes in far pan area')
            else:
                require(alpha.getextrema()[0]==0 and alpha.getextrema()[1]>0,'empty or opaque '+name)
                visible=int(260-t[i])
                require(alpha.crop((visible,0,1600-visible,1920)).getbbox(),'off stage '+name)
    return scene


def uri(p):
    return 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--preview',action='store_true')
    opts=parser.parse_args()
    with (ROOT/'queue.csv').open(encoding='utf-8-sig') as fh:
        jobs=[j for j in csv.DictReader(fh) if j['batch']==opts.batch]
    require(len(jobs)==8,'expected one batch B01–B12')
    out=ROOT/'out'/opts.batch
    out.mkdir(parents=True,exist_ok=True)
    passed=[]
    report=[]
    for job in jobs:
        folder=ROOT/'work'/job['id']
        try:
            scene=check(folder,job)
            passed.append(dict(job=job,scene=scene,images=[uri(folder/n) for n in FILES[:3]]))
            report.append(job['id']+' · FILES OK · visual and source review pending')
        except (ValueError,KeyError,TypeError,AttributeError,IndexError,OSError) as exc:
            report.append(job['id']+' · FIX · '+str(exc))
    progress=ROOT/'work/PROGRESS.md'
    documented=progress.is_file() and bool(progress.read_text().strip())
    if not documented:
        report.append('Missing work/PROGRESS.md')
    report='\n'.join(report)
    print(report)
    (out/'REPORT.txt').write_text(report)
    payload=json.dumps(dict(items=passed,hero=uri(ROOT/'QA_ONLY_Hero.png'),batch=opts.batch),ensure_ascii=False,allow_nan=False)
    viewer=(ROOT/'viewer.html').read_text().replace('/*DATA*/',payload.replace('<',r'\u003c'))
    (out/'REVIEW.html').write_text(viewer)
    complete=len(passed)==len(jobs) and documented
    if not opts.preview:
        target=out.parent/(opts.batch+('.zip' if complete else '_PARTIAL.zip'))
        with ZipFile(target,'w',ZIP_DEFLATED) as z:
            for name in ['REVIEW.html','REPORT.txt']:
                z.write(out/name,name)
            if documented:
                z.write(progress,'PROGRESS.md')
            for entry in passed:
                for name in FILES:
                    src=ROOT/'work'/entry['job']['id']/name
                    z.write(src,src.relative_to(ROOT/'work'))
        print(target)
    return 0 if complete else 1


if __name__=='__main__':
    raise SystemExit(main())
