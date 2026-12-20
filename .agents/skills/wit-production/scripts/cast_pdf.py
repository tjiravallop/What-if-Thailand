"""Make the art review booklet from cast_review.py output. Requires reportlab."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import json,sys

def make(root,out):
    first=json.loads((root/'catalog.json').read_text())['first']
    book=Canvas(str(out),pagesize=(1260,1040))
    book.setTitle("What If Thailand | P9 Art R2 | Pending review")
    for start in range(0,len(first),3):
        group=first[start:start+3]
        title='    /    '.join(x.split('/')[1] for x in group)
        key='p'+str(start)
        book.bookmarkPage(key)
        book.addOutlineEntry(title,key)
        book.setFillColor(HexColor('#112c30'))
        book.rect(0,0,1260,1040,fill=1,stroke=0)
        book.setFillColor(HexColor('#ffdc91'))
        book.setFont('Helvetica-Bold',19)
        book.drawString(27,998,'WHAT IF THAILAND    /    F3   +   P9    /    ART R2')
        book.drawRightString(1233,998,'PENDING REVIEW      %02d / 40'%(start//3+1))
        for j in range(3):
            name=root/('sheet-%03d.jpg'%(start+j+1))
            book.drawImage(str(name),27,668-j*318,1206,310)
        book.showPage()
    book.save()

if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]))
