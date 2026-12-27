"""Produce a portable owner package after the R02 master and acceptance checks."""
import csv
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from production.lib.utils import THAI_FONT_PATH
from .director import OUT, ROOT, HERE, read, rel, save, sha256_file
from .master import CP2, MANIFEST
from .audit import require


def acceptance():
    folder = ROOT/'exports/acceptance_tests'
    regression = read(folder/'at01_at11_results.json')
    crowd = read(ROOT/'exports/at12_p7_crowd/at12_result.json')
    tests = {**regression['tests'],'AT12':crowd}
    require(set(tests)=={f'AT{i:02}' for i in range(1,13)},'Incomplete acceptance run')
    results = {k:v['status'] for k,v in tests.items()}
    bench = {}
    for test in ['at01_cold','at03_warm','at03_edit_b','at03_edit_sub','at04_dep']:
        detail = read(folder/test/'build_report.json')
        bench[test] = dict(cache=detail['cache'],seconds=detail['timings']['total_wall_ms']/1000,
                           shots={s['shot_id']:s['cache_status'] for s in detail['shots']})
    save(CP2/'acceptance.json',dict(results=results,fixture_12s=bench))
    require(set(results.values())=={'PASS'},results)
    return bench


def report():
    bench=acceptance()
    log=read(CP2/'build_report.json')
    audit=read(CP2/'audit.json')
    qa=read(CP2/'review_qa.json')
    require(not qa['errors'] and log['qc']['passed'],'QC required')
    require(log['outputs']['master_mp4_sha256']==audit['master']['sha256'],'Stale master')
    board=read(CP2/'board.json')
    cache=audit['cache']
    sound=audit['sound']
    spent=log['timings']['total_wall_ms']/1000
    with (CP2/'P8_cues.csv').open('w',encoding='utf-8-sig',newline='') as f:
        sheet=csv.writer(f)
        sheet.writerow(['ช็อต','วินาทีเริ่ม','วินาทีจบ','ฉาก','กล้อง','ตัวละครหลัก','บทบรรยาย',
                        'เฟรมเริ่มเสียง','เฟรมจบเสียง','เฟรมเริ่มซับ','เฟรมจบซับ','เสียงประกอบ','รุ่น'])
        for b,c in zip(board,audit['captions'],strict=True):
            sheet.writerow([b['id'],b['start']/24,b['end']/24,b['resolved'],b['camera']['kind'],
                            ', '.join(b['states']),b['line'],c['speech_start'],c['speech_end'],
                            c['start'],c['end'],b['sound'],b['revision']])
    lines=['# P8 Full · Checkpoint 2 · R02','','**รอเจ้าของตรวจ** ชุดทดลอง P8_FULL_TEST_01 บน work ฐาน 429c3eb แยกจาก EP001 ของ AGY',
           '', '## สิ่งที่เปลี่ยนจาก R01','',
           'ใช้ภาพและจังหวะตัดเดิมทั้ง 8 ช็อต เพิ่มเสียงไกด์ไทยในเครื่องด้วย PyThaiTTS MakHam Paradee เสียงบรรยากาศ เอฟเฟกต์ และซับไทยตามช่วงพูด ใช้หน้ารีวิวเพื่อสลับ R01 แบบเงียบกับ R02 ส่งออกคอมเมนต์เป็น JSON ก่อนปิดหน้า',
           '', '## ผลตรวจไฟล์','',
           '- ทั้งสองขนาดมี 1,152 เฟรม 48 วินาที 24 fps H.264 BT.709 พร้อมเสียง AAC สเตอริโอ 48 kHz',
           '- มาสเตอร์ 1080 × 1920 และฉบับมือถือ 540 × 960 มีซับฝังภาพ SRT แยกให้สำหรับแก้ไข',
           f"- เสียงก่อนเข้ารหัส {sound['samples_per_channel']:,} ตัวอย่างต่อช่อง ไฟล์เต็มวัดได้ {sound['lufs']} LUFS และ {sound['true_peak_dbtp']} dBTP",
           f"- เวลาภาพกับเสียงต่างกัน {log['qc']['audio']['duration_delta_ms']} ms ไม่มีคิวล้นช่วง ซับครบ 8 คิว ตำแหน่งซับสุดท้ายต่ำกว่ากรอบโทรศัพท์ {audit['subtitle_boxes'][-1][1]-1538} พิกเซล",
           f"- ตรวจขอบเขตภาพดำและภาพค้างตามเกณฑ์ P8 ไม่พบข้อผิดพลาด เทียบกับ 24 ภาพ R01 ช่วงที่ไม่มีซับหรือป้าย ค่าคลาดเคลื่อนเฉลี่ยของสี RGB สูงสุด {max(x['rgb_mae'] for x in audit['images']):.2f} จาก 255",
           '- ทดสอบ AT01–AT12 ผ่านครบ ทดสอบหน้าออฟไลน์บน Chromium ที่ความกว้าง 375 และ 1280 พิกเซล รวมปักหมุด นำเข้าข้อมูล และปฏิเสธไฟล์คนละรุ่น',
           '', '## ช็อตและจุดตรวจ','',
           '| ช่วงเวลา | ภาพ | บทบรรยาย | คิวเสียง | เวลาเรนเดอร์ภาพ |',
           '|---|---|---|---|---|']
    for b,shot in zip(board,log['shots'],strict=True):
        lines.append(f"| {b['id']} · {b['start']//24}–{b['end']//24} วิ | {b['title']} | {b['line']} | {b['sound']} | {shot['render_ms']/1000:.1f} วิ |")
    lines.extend(['','จุดที่ควรฟังเป็นพิเศษคือจังหวะชะงัก S04 เสียงฝีเท้าที่เปลี่ยนจากชานชาลาเข้าในตู้ S05–S06 และเสียงเตือน S08 ลองปิดเสียงเพื่อตรวจการอ่านซับด้วย',
                  '', '## เวลาและการใช้ซ้ำ','',
                  f"- ชุด 48 วินาทีใช้เวลาสร้าง {spent:.1f} วินาที หรือ {spent/48:.2f} วินาทีต่อภาพยนตร์หนึ่งวินาที ระหว่างรันมีการทดสอบอื่นร่วมด้วย มีแคชเดิม {log['cache']['hits']} ช็อต",
                  f"- ตรวจแฮชและข้อมูลสตรีมแคช FFV1 ซ้ำ {len(cache['verified'])}/8 ช็อต ใช้ {cache['lookup_seconds']:.2f} วินาที ขนาด {cache['bytes']/1024**3:.2f} GiB เวลาตรวจนี้ยังไม่รวมการประกอบมาสเตอร์ใหม่",
                  f"- ในชุดทดสอบแยก 12 วินาที ใช้เวลา {bench['at01_cold']['seconds']:.1f} วินาทีเมื่อสร้างครั้งแรก และ {bench['at03_warm']['seconds']:.1f} วินาทีเมื่อใช้ภาพเดิมครบ 3 ช็อต",
                  '- จำลองการแก้คิวเสียงและซับในแผน 48 วินาทีแล้วคีย์ภาพคงเดิม แก้กล้อง S02 หรือค่า seed ฝูงชน S03 แล้วคีย์เปลี่ยนเฉพาะช็อตที่แก้',
                  '- ไม่มีการใช้ API เสียเงิน ไม่ได้วัดค่าเครื่องและค่าแรง จึงยังไม่สรุปต้นทุนรวม',
                  '', '## ข้อจำกัด','',
                  'งานนี้เป็นร่างตรวจระบบ ยังไม่ได้ยืนยันการออกเสียงแทนเจ้าของ การอนุมัติฉากเพื่อใช้เชิงพาณิชย์ หรือสิทธิ์เสียงสำหรับเผยแพร่ ตัวตรวจระงับ release ตามสถานะ DRAFT_ONLY',
                  '', 'ฐานทดสอบ Rig ใช้คอมมิตที่รวม P6 V2 แล้ว เก็บผลต่างกับ 2763fd1 ไว้ใน build_report.json เครื่องมือตรวจผลเทียบกับไฟล์ก่อนหน้าที่เจ้าของอนุมัติ การออกแบบท่าทางและความสมจริงยังต้องประเมินด้วยตา'])
    (CP2/'P8_report_R02.md').write_text('\n'.join(lines)+'\n',encoding='utf8')


def package():
    report()
    log=read(CP2/'build_report.json')
    master=Path(log['outputs']['master_mp4'])
    mobile=Path(log['mobile_preview']['mobile_mp4'])
    require(sha256_file(master)==log['outputs']['master_mp4_sha256'],'Master changed')
    with ZipFile(OUT/'P8_CP2.zip','w',ZIP_DEFLATED,compresslevel=2) as z:
        for p in (master,mobile,Path(log['outputs']['srt']),CP2/'P8_Review_R02.html',
                  CP2/'P8_report_R02.md',CP2/'P8_cues.csv',OUT/'P8_storyboard.jpg'):
            z.write(p,p.name)
        for p in [*sorted(CP2.glob('*.json')),CP2/'review_desktop.png',CP2/'review_mobile.png',
                  ROOT/'exports/acceptance_tests/at01_at11_results.json',ROOT/'exports/at12_p7_crowd/at12_result.json']:
            z.write(p,'reports/'+p.name)
        for p in [*sorted(HERE.glob('*.*')),ROOT/'production/p8.py',ROOT/'production/lib/utils.py',
                  ROOT/'production/lib/cache.py',ROOT/'production/producers/f3_rig.py',
                  THAI_FONT_PATH.parent/'Noto_font_license.txt',OUT/'stage.html',MANIFEST,OUT/'assets.json',
                  *sorted((CP2/'voice').glob('*.wav')),CP2/'foley.wav']:
            if p.is_file():
                z.write(p,'source/'+rel(p))
        z.write(Path(log['outputs']['master_wav']),'audio/P8_mix_48k.wav')
    with ZipFile(OUT/'P8_CP2.zip') as z:
        require(z.testzip() is None,'ZIP failed CRC')
    print('Verified',OUT/'P8_CP2.zip')


if __name__=='__main__':
    package()
