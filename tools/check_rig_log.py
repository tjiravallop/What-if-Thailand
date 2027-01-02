"""Check staged work locally, or the combined change between two revisions."""
import subprocess
import sys
from datetime import date

def git(*args):
    return subprocess.check_output(['git', *args])

def rows(ref):
    content = git('show', ref + ':RIG_ROADMAP.md').decode()
    return content.split('\n## บันทึกความคืบหน้า\n')[-1].splitlines()

def valid(line):
    cells = [c.strip() for c in line.strip().split('|')]
    if len(cells) != 9 or cells[0] or cells[-1] or not all(cells[1:-1]):
        return False
    try:
        if date.fromisoformat(cells[1]).isoformat() != cells[1]:
            return False
    except ValueError:
        return False
    return (cells[2] in {f'P{i}' for i in range(1,10)} and '/' in cells[3]
            and cells[4] in {'กำลังทำ','ติดขัด','รอรีวิว','ผ่าน','พัก'})

def main():
    revisions = sys.argv[1:]
    base, tip = revisions or ('HEAD', '')
    paths = ['creative/pose_rig/', 'creative/phase_05/motion_15/', 'creative/phase_05/cast_f3/']
    if not git('diff', '--name-only', '--no-renames', *(revisions or ['--cached']), '--', *paths):
        return
    old = rows(base)
    new = rows(tip)
    if new[:len(old)] != old or not new[len(old):] or not all(map(valid,new[len(old):])):
        sys.exit('เพิ่มแถวความคืบหน้า P1–P9 ใน RIG_ROADMAP.md ต่อท้ายประวัติเดิม และ git add ไฟล์นี้')

if __name__ == '__main__':
    main()
