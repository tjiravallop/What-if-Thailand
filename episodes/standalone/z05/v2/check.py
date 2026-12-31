from build import D,compile_plan,tc
import json
from collections import Counter
preserve={1:[10,11,12,25,35,45,46],2:[2,10,16,31,35],3:[7,8,9,24,25,37,39,40],4:[6,14,26,27,35,37,42,43],5:[2,14,15,25,27,35]}
def check():
    keys=Counter()
    total=changed=shots=three=0
    for n in range(1,6):
        d=D/f'{n:02}'
        old,p,actions=compile_plan(n)
        assert p==json.loads(next(d.glob('*json')).read_text())
        assert not p['tts']['enabled'] and p['gate']=='HOLD'
        sh=p['shots']
        assert [s['id'] for s in sh]==[s['id'] for s in old['shots']]
        assert all(old['shots'][i-1]['spokenText']==sh[i-1]['spokenText'] for i in preserve[n])
        assert [s['spokenText'] for s in sh if s['spokenText']]==(d/'voice.txt').read_text().splitlines()
        assert len(sh)==len(p['beats'])==len(p['takes'])
        assert sh[2]['f0']==72 and sh[3]['f1']==239 and 'WHAT IF THAILAND' in sh[2]['visual']
        assert [s['role'] for s in sh[2:4]]==['B','C']
        f=0
        for s,t,b,prev in zip(sh,p['takes'],p['beats'],old['takes']):
            end=f+s['frames']
            assert not s['renderReady'] and s['tc']==tc(f)+'–'+tc(end)
            assert all(x['f0']==f and x['f1']==end-1 for x in (s,t,b))
            assert t['id']==s['takeId'] and t['syncEvents']==s['syncEvents']
            assert t['spokenText']==s['spokenText']
            assert s['tc'] in (d/'SCRIPT.md').read_text()
            if t['spokenText']:
                assert s['voiceWindow']==[f+t['delay'],end-s['tail']-1]
                assert s['voiceBudgetFrames']==t['voiceBudgetFrames']==end-f-s['lead']-s['tail']>0
                assert t['voice']=='Charon' and t['normalizedPreview']==s['spokenText']
                keys[t['cacheKey']]+=1
                if any(t[k]!=prev[k] for k in ['speech','style','emotion']):
                    assert t['cacheKey']!=prev['cacheKey'],(n,s['id'])
            else:assert not s['voiceWindow'] and not t.get('speech')
            changed+=t['spokenText']!=prev['spokenText']
            three+=s['frames']==72
            f=end
        assert f==p['totalFrames']
        total+=f
        shots+=len(sh)
        def s(i):return sh[i-1]
        if n==1:
            assert 'เหลือหนึ่ง' in s(21)['visual'] and 'สุดท้าย' in s(2)['visual']
            assert s(17)['syncEvents'][0][0]>s(17)['voiceWindow'][1]
            assert s(40)['frames']>=72 and 'สุดทาง' in s(27)['visual']
        if n==2:
            assert s(22)['voiceWindow'][1]<dict((k,x) for x,k in s(22)['syncEvents'])['seatSoft']
            assert all('แถบขาว' in s(i)['visual'] for i in (2,20,23,29,32))
            assert s(31)['frames']==96 and '1 / 47' in s(35)['visual']
            assert s(35)['syncEvents'][-1]==[f-8,'seatSnap']
        if n==3:
            assert s(7)['sfx']==s(37)['sfx'] and all(not s(i)['spokenText'] for i in (18,32,33,34,37,40))
            assert 'ใบไม้' in s(6)['visual'] and 'ใบไม้' in s(33)['visual']
        if n==4:
            assert 'พี่หมึก' in s(23)['visual'] and 'พวงมาลัย' in s(38)['visual']
            assert 'ลายประ' in s(32)['visual'] and 'ทึบ' in s(42)['visual']
            assert s(2)['sfx']==s(39)['sfx'] and s(37)['frames']==48
        if n==5:
            assert [s(i)['recordingOffsetSeconds'] for i in (30,31,33,34)]==[0,2,114,117]
            assert s(30)['frames']+s(31)['frames']==120 and s(33)['frames']==72
            assert all(not s(i)['spokenText'] for i in (39,40))
            assert 'ไว้ใจตัวเอง' in s(4)['direction'] and 'กินด้วยนะ' in s(23)['direction']
            assert s(41)['voiceWindow'][1]<f-8
    print(shots,total,tc(total),sum(keys.values()),len(keys),changed,three)
    assert shots==205 and sum(keys.values())==131
if __name__=='__main__':check()
