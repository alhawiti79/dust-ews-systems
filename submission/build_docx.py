"""Build an MDPI-styled Word manuscript from manuscript_final.md."""
import re, pathlib
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
H=pathlib.Path(__file__).parent; FIG=H.parent/'figures'
src=open(H/'manuscript_final.md').read()
FONT='Palatino Linotype'
d=Document(); sec=d.sections[0]; sec.page_height=Cm(29.7); sec.page_width=Cm(21.0)
sec.left_margin=sec.right_margin=Cm(1.9); sec.top_margin=Cm(2.5); sec.bottom_margin=Cm(2.2)
st=d.styles['Normal']; st.font.name=FONT; st.font.size=Pt(10); st.element.rPr.rFonts.set(qn('w:eastAsia'),FONT)
def para(text='',size=10,bold=False,italic=False,align=WD_ALIGN_PARAGRAPH.JUSTIFY,indent=0.0,before=0,after=0,exact=13):
    p=d.add_paragraph(); f=p.paragraph_format; f.alignment=align; f.first_line_indent=Cm(indent); f.space_before=Pt(before); f.space_after=Pt(after)
    f.line_spacing_rule=WD_LINE_SPACING.EXACTLY; f.line_spacing=Pt(exact)
    if text: run(p,text,size,bold,italic)
    return p
def run(p,text,size=10,bold=False,italic=False):
    # support **bold** segments
    for i,seg in enumerate(re.split(r'(\*\*[^*]+\*\*)',text)):
        if not seg: continue
        b=bold or (seg.startswith('**') and seg.endswith('**')); seg=seg.strip('*') if seg.startswith('**') else seg
        r=p.add_run(seg); r.font.size=Pt(size); r.bold=b; r.italic=italic; r.font.name=FONT
    return p
def label_para(label,text,size=9,before=0,after=0):
    p=para(size=size,before=before,after=after,exact=12); r=p.add_run(label+' '); r.bold=True; r.font.size=Pt(size); r.font.name=FONT; run(p,text,size); return p
def border_bottom(cell,top=False):
    tcPr=cell._tc.get_or_add_tcPr(); b=tcPr.find(qn('w:tcBorders'))
    if b is None: b=OxmlElement('w:tcBorders'); tcPr.append(b)
    for side in (['top'] if top else [])+['bottom']:
        e=OxmlElement(f'w:{side}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'8'); e.set(qn('w:color'),'000000'); b.append(e)
lines=src.split('\n'); i=0; mode=None
title=src.split('TITLE:')[1].split('\n')[0].strip()
para('Article',10,italic=True,align=WD_ALIGN_PARAGRAPH.LEFT,after=6)
para(title,18,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,after=10,exact=22)
para('Khaled M. Alhawiti',11,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,after=6)
para('Department of Computer Science, Faculty of Computers and Information Systems, University of Tabuk, Tabuk 47313, Saudi Arabia; khalhawiti@ut.edu.sa',8,align=WD_ALIGN_PARAGRAPH.LEFT,after=10,exact=10)
refs=[]; table=None; mode=None
for ln in lines[1:]:
    s=ln.rstrip()
    if s in ('HIGHLIGHTS','ABSTRACT','KEYWORDS','BACKMATTER','REFERENCES'): mode=s
    if s=='HIGHLIGHTS': para('Highlights',10,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,before=4,after=2); continue
    if s in ('ABSTRACT','KEYWORDS','BACKMATTER','REFERENCES'):
        if s=='REFERENCES': para('References',10,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,before=10,after=4)
        continue
    if not s: continue
    if mode=='HIGHLIGHTS' and not s.startswith('H1:'):
        if s.startswith('- '):
            p=para(size=9,indent=-0.4,exact=12); p.paragraph_format.left_indent=Cm(0.8); run(p,'• '+s[2:],9)
        else: para(s,9,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,before=2,exact=12)
        continue
    if mode=='ABSTRACT' and not s.startswith('H1:'): label_para('Abstract:',s,9,before=8,after=4); continue
    if mode=='KEYWORDS': label_para('Keywords:',s,9,after=10); mode=None; continue
    if s.startswith('H1:'): mode='BODY'; para(s[3:].strip(),10,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT,before=10,after=4); continue
    if s.startswith('H2:'): para(s[3:].strip(),10,italic=True,align=WD_ALIGN_PARAGRAPH.LEFT,before=6,after=3); continue
    if s.startswith('TABLE:'):
        cap=s[6:].strip(); m=re.match(r'(Table \d+\.)(.*)',cap); p=para(size=9,before=6,after=3,exact=12); r=p.add_run(m.group(1)); r.bold=True; r.font.size=Pt(9); run(p,m.group(2),9)
        table=[]; continue
    if s=='ENDTABLE':
        t=d.add_table(rows=len(table),cols=len(table[0])); t.alignment=WD_TABLE_ALIGNMENT.CENTER
        for ri,row in enumerate(table):
            for ci,val in enumerate(row):
                c=t.cell(ri,ci); c.text=''; pp=c.paragraphs[0]; pp.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=pp.add_run(val); rr.font.size=Pt(8); rr.font.name=FONT; rr.bold=(ri==0)
                if ri==0: border_bottom(c,top=True)
                if ri==len(table)-1: border_bottom(c)
        table=None; para(after=4); continue
    if table is not None: table.append([x.strip() for x in s.split('|')]); continue
    if s.startswith('FIGURE:'):
        fn,cap=[x.strip() for x in s[7:].split('|',1)]
        p=para(align=WD_ALIGN_PARAGRAPH.CENTER,before=6,exact=None) if False else d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(FIG/fn),width=Cm(16))
        m=re.match(r'(Figure \d+\.)(.*)',cap); p=para(size=9,after=8,exact=12); r=p.add_run(m.group(1)); r.bold=True; r.font.size=Pt(9); run(p,m.group(2),9); continue
    if mode=='BACKMATTER':
        k,v=s.split(':',1); label_para(k+':',v.strip(),9,after=3); continue
    if mode=='REFERENCES': refs.append(s); continue
    para(s,10,indent=0.75)
for n,rf in enumerate(refs,1):
    p=para(size=9,exact=11,after=1); p.paragraph_format.left_indent=Cm(0.7); p.paragraph_format.first_line_indent=Cm(-0.7); run(p,f'{n}.\t{rf}',9)
d.save(H/'Alhawiti_DustEWS_Systems_manuscript.docx'); print('saved',len(refs),'refs')
