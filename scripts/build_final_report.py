"""Render the editable Markdown report draft as a compact two-page PDF."""
import argparse
import html
from pathlib import Path
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
ROOT=Path(__file__).resolve().parents[1]

def inline(text):
    text=html.escape(text)
    text=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'`([^`]+)`',r'<font name="Courier" size="8">\1</font>',text)
    text=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<link href="\2" color="#355b72">\1</link>',text)
    return text

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'docs/Final_Report_Draft.pdf')
    args=p.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleM3',fontName='Helvetica-Bold',fontSize=19,leading=22,spaceAfter=8,textColor=colors.HexColor('#163b50')))
    styles.add(ParagraphStyle(name='HeadingM3',fontName='Helvetica-Bold',fontSize=10.5,leading=13,spaceBefore=9,spaceAfter=5,textColor=colors.HexColor('#163b50')))
    styles.add(ParagraphStyle(name='BodyM3',fontName='Helvetica',fontSize=9.4,leading=13,spaceAfter=6))
    styles.add(ParagraphStyle(name='CellM3',fontName='Helvetica',fontSize=8.5,leading=11))
    text=(ROOT/'docs/final_report_draft.md').read_text();blocks=text.strip().split('\n\n');story=[]
    for block in blocks:
        if block.startswith('<!-- pagebreak -->'):story.append(PageBreak());continue
        if block.startswith('# '):story.append(Paragraph(inline(block[2:]),styles['TitleM3']));continue
        if block.startswith('## '):story.append(Paragraph(inline(block[3:]),styles['HeadingM3']));continue
        if block.startswith('|'):
            rows=[]
            for line in block.splitlines():
                if re.match(r'^\|[\s:|\-]+\|$',line):continue
                rows.append([Paragraph(inline(c.strip()),styles['CellM3']) for c in line.strip('|').split('|')])
            widths=[65,90,90,95,128] if len(rows[0])==5 else None
            table=Table(rows,colWidths=widths,hAlign='LEFT',repeatRows=1)
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf0f3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#91a6b3')),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#d9e0e5')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
            story.extend([table,Spacer(1,7)]);continue
        story.append(Paragraph('<br/>'.join(inline(line) for line in block.splitlines()) if '  \n' in block else inline(' '.join(block.splitlines())),styles['BodyM3']))
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#ccd6dc'));canvas.line(54,43,558,43)
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#596871'))
        canvas.drawString(54,30,'DSC 200 | UCSD Rental Atlas | Draft for team review')
        canvas.drawRightString(558,30,str(doc.page))
    doc=SimpleDocTemplate(str(args.output),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=40,bottomMargin=56,title='UCSD Rental Atlas - M3 Final Report Draft',author='Shuang Liang, Eric Wei, Steve Zhao')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(args.output)
if __name__=='__main__':main()
