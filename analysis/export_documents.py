"""Export existing Vancouver-style manuscript/supplement to native DOCX."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts';OUT.mkdir(exist_ok=True)

def scientific_run(p, text, bold=False):
    # Native Word sub/superscripts retain editable mathematical notation.
    for word,symbol in [('theta','θ'),('tau','τ'),('mu','μ'),('delta','δ'),('alpha','α')]:
        text=re.sub(r'\b'+word+r'(?=\b|²)',symbol,text)
    text=text.replace('theta_i','θ_i').replace(']^(−1/2)',']\u2060^(−1/2)')
    pattern=r'([yvUwLθ]_(?:min,i|i)|SE_(?:pool|i)|[LU]90|\^\(−1/2\))'
    for token in re.split(pattern,text):
        if not token:continue
        sub=re.fullmatch(r'([yvUwLθ]|SE)_(min,i|pool|i)',token)
        if sub:
            run=p.add_run(sub[1]);run.bold=bold
            run=p.add_run(sub[2]);run.font.subscript=True;run.bold=bold
        elif token in ('L90','U90'):
            run=p.add_run(token[0]);run.bold=bold
            run=p.add_run('90');run.font.subscript=True;run.bold=bold
        elif token=='^(−1/2)':
            run=p.add_run('−1/2');run.font.superscript=True;run.bold=bold
        else:
            run=p.add_run(token);run.bold=bold

def inline(p,text):
    pattern=r'(\[[^\]]+\]\(https?://[^)]+\)|\*\*.*?\*\*|`[^`]+`)'
    for part in re.split(pattern,text):
        if not part:continue
        link=re.fullmatch(r'\[([^\]]+)\]\((https?://[^)]+)\)',part)
        if link:
            rid=p.part.relate_to(link[2],RT.HYPERLINK,is_external=True)
            h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rid)
            run=OxmlElement('w:r');rp=OxmlElement('w:rPr')
            color=OxmlElement('w:color');color.set(qn('w:val'),'195B7A');rp.append(color)
            fonts=OxmlElement('w:rFonts');fonts.set(qn('w:ascii'),'Times New Roman');fonts.set(qn('w:hAnsi'),'Times New Roman');rp.append(fonts)
            run.append(rp);t=OxmlElement('w:t');t.text=link[1];run.append(t);h.append(run);p._p.append(h)
        else:
            scientific_run(p,part.strip('`') if part.startswith('`') else part[2:-2] if part.startswith('**') else part,part.startswith('**'))

def table(doc,lines):
    cells=[[v.strip() for v in line.strip().strip('|').split('|')] for line in lines]
    cells=[row for row in cells if not all(re.fullmatch(r'[:\- ]+',v or '-') for v in row)]
    n=len(cells[0]);tab=doc.add_table(rows=1,cols=n);tab.autofit=False
    widths=([1.55,2.35,1.2,1.4] if n==4 and 'Aggregate' in cells[0][0] else [1.4,1.6,1.5,2.0] if n==4 else [1.0,2.0,1.1,1.3,1.1] if n==5 else [1.65,4.85] if n==2 else [1.7,2.2,2.6] if n==3 else [6.5/n]*n)
    if len(widths)!=n:widths=[6.5/n]*n
    for col,w in zip(tab.columns,widths):col.width=Inches(w)
    for i,row in enumerate(cells):
        tr=tab.rows[0] if i==0 else tab.add_row()
        pr=tr._tr.get_or_add_trPr();flag=OxmlElement('w:cantSplit');pr.append(flag)
        if i==0:
            repeat=OxmlElement('w:tblHeader');repeat.set(qn('w:val'),'true');pr.append(repeat)
        for j,value in enumerate(row):
            cell=tr.cells[j];cell.width=Inches(widths[j]);p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(4)
            inline(p,value.replace('P(HR<','P(HR < ').replace('P(HR>','P(HR > ').replace('P(0.90≤HR≤1.10)','P(0.90 ≤ HR ≤ 1.10)'))
            p.paragraph_format.keep_with_next=(i<len(cells)-1)
            if j:p.alignment=2
            for run in p.runs:run.font.size=Pt(10);run.bold=(i==0)
            tcpr=cell._tc.get_or_add_tcPr();shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'EAEFF2' if i==0 else 'FFFFFF');tcpr.append(shade)
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
    tab._tbl.tblPr.append(borders)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def export(source,name,figures=False):
    doc=Document();section=doc.sections[0];section.page_width=Inches(8.5);section.page_height=Inches(11)
    section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(1)
    for style in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption','Footer']:
        s=doc.styles[style];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
        s.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
        for key in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
            s.element.rPr.rFonts.attrib.pop(qn('w:'+key),None)
    normal=doc.styles['Normal'];normal.font.size=Pt(12);normal.paragraph_format.line_spacing=1.1;normal.paragraph_format.space_after=Pt(6)
    if not figures:
        normal.paragraph_format.line_spacing=1.0;normal.paragraph_format.space_after=Pt(5)
    doc.styles['Caption'].font.size=Pt(10);doc.styles['Caption'].font.bold=False;doc.styles['Caption'].font.italic=False
    doc.styles['Title'].font.size=Pt(18);doc.styles['Title'].paragraph_format.space_after=Pt(12)
    for style,size in [('Heading 1',15),('Heading 2',13)]:
        s=doc.styles[style];s.font.size=Pt(size);s.paragraph_format.space_before=Pt(12);s.paragraph_format.space_after=Pt(6)
    for edge in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):edge.set(qn('w:val'),'nil')
    foot=section.footer.paragraphs[0];foot.add_run('Beta-blocker reproducibility study').font.size=Pt(9)
    tab=OxmlElement('w:ptab');tab.set(qn('w:alignment'),'right');tab.set(qn('w:relativeTo'),'margin');tab.set(qn('w:leader'),'none');foot.add_run()._r.append(tab)
    f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');foot._p.append(f)
    lines=source.read_text().splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            batch=[]
            while i<len(lines) and lines[i].strip().startswith('|'):batch.append(lines[i]);i+=1
            table(doc,batch);continue
        if line.startswith('# '):inline(doc.add_paragraph(style='Title'),line[2:])
        elif line.startswith('## '):
            h=doc.add_paragraph(style='Heading 1');inline(h,line[3:])
            if line[3:] in ('Figure legends','References'):h.paragraph_format.page_break_before=True
        elif line.startswith('### '):inline(doc.add_paragraph(style='Heading 2'),line[4:])
        else:
            if figures and line.startswith('**Figure '):
                number=1 if line.startswith('**Figure 1.') else 2
                fig=ROOT/'results'/('forest.png' if number==1 else 'thresholds.png')
                p=doc.add_paragraph();p.paragraph_format.keep_with_next=True
                if number==2:p.paragraph_format.page_break_before=True
                p.add_run().add_picture(str(fig),width=Inches(6.45))
                cap=doc.add_paragraph(style='Caption');inline(cap,line)
            else:
                p=doc.add_paragraph();inline(p,line)
                if line.startswith('**Table '):p.paragraph_format.keep_with_next=True
        i+=1
    doc.core_properties.title=lines[0].lstrip('# ')
    doc.core_properties.subject='Author-review research draft; retrospective reproducibility study'
    doc.core_properties.author=''
    path=OUT/name;doc.save(path);print(path)

export(ROOT/'manuscript/DRAFT.md','Beta_Blocker_Manuscript_2026-12-06.docx',True)
export(ROOT/'manuscript/SUPPLEMENT.md','Beta_Blocker_Supplement_2026-12-06.docx')
