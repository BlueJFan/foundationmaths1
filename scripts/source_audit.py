import json,sys
from pathlib import Path
import pymupdf as pdf
w='week_%02d'%int(sys.argv[1])
base=Path('extracted',w)
out=Path('tmp/pdfs',w)
out.mkdir(exist_ok=True,parents=True)
def sheets(group,items,width,height,cols,rows):
    for i,(label,doc,num) in enumerate(items):
        j=i%(cols*rows)
        if not j:
            dst=pdf.open()
            page=dst.new_page(width=cols*width,height=rows*height)
        x=j%cols*width
        y=j//cols*height
        page.insert_text((x+4,y+11),label,fontsize=10,color=(.5,0,0))
        rect=pdf.Rect(x,y+14,x+width,y+height)
        if doc:page.show_pdf_page(rect,doc,num)
        else:page.insert_image(rect,filename=label)
        if j==cols*rows-1 or i==len(items)-1:
            name=out/f'{group}{i//(cols*rows)}.png'
            page.get_pixmap(clip=pdf.Rect(0,0,width*cols,height*(1+j//cols))).save(name)
            print(name.resolve())
if __name__=='__main__':
    files=json.loads(Path('extracted/course_manifest.json').read_text())['weeks'][w]
    assert sorted(base.rglob('*.md'))==sorted(Path(d['text_path']) for d in files)
    pics=sorted((base/'pages').rglob('*.png'))
    assert pics==sorted(Path(p) for d in files for p in d['visual_pages'])
    audit=[]
    sheets('png',[(str(p),None,0) for p in pics],490,365,3,3)
    more=[]
    for d in files:
        src=pdf.open(d['source_path'])
        assert len(src)==d['pages']
        audit.append(f"- {d['text_path']} (pages 1–{len(src)})")
        for p in d['visual_pages']:audit.append('  - '+p)
        for i in range(len(src)):
            if not any(p.endswith(f'_{i+1:02}.png') for p in d['visual_pages']):
                more.append((d['file']+' p'+str(i+1),src,i))
    sheets('pdf',more,410,310,3,4)
    Path('audits').mkdir(exist_ok=True)
    auditfile=Path('audits',w+'.md')
    if not auditfile.exists():auditfile.write_text('# '+w+' source coverage\n\nManifest matched. Reviewed Markdown and the listed PNGs. Other pages rendered from the original PDFs.\n\n'+'\n'.join(audit)+'\n',encoding='utf8')
