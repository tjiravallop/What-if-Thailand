"""Make the art review booklet from cast_review.py output. Requires reportlab."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import json,sys

def make(root,out,heads=False):
    first=json.loads((root/'catalog.json').read_text())['first']
    book=Canvas(str(out),pagesize=(1260,1040))
    book.setTitle("What If Thailand | P9 Head R3 | Pending review")
    rows=5 if heads else 3
    for start in range(0,len(first),rows):
        group=first[start:start+rows]
        title='    /    '.join(x.split('/')[1] for x in group)
        key='p'+str(start)
        book.bookmarkPage(key)
        book.addOutlineEntry(title,key)
        book.setFillColor(HexColor('#112c30'))
        book.rect(0,0,1260,1040,fill=1,stroke=0)
        book.setFillColor(HexColor('#ffdc91'))
        book.setFont('Helvetica-Bold',19)
        book.drawString(27,998,'WHAT IF THAILAND    /    F3   +   P9    /    HEAD R3')
        book.drawRightString(1233,998,'PENDING REVIEW      %02d / %02d'%(start//rows+1,len(first)//rows))
        if heads:
            book.setFont('Helvetica-Bold',16)
            for i,label in enumerate(('ORIGINAL P5','FRONT   0°','TURN   45°','SIDE   90°','TURN   135°','BACK   180°')):
                book.drawCentredString(175+182*i,960,label)
        for j in range(rows):
            name=root/(('head-' if heads else 'sheet-')+'%03d.jpg'%(start+j+1))
            if heads:
                book.drawImage(str(name),84,755-j*184,1092,182)
            else:
                book.drawImage(str(name),27,668-j*318,1206,310)
        book.showPage()
    book.save()

if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]),'--heads' in sys.argv[3:])
