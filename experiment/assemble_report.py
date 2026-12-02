"""Future-only portable DOCX/PDF layout. No draft or API request is generated here."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,shutil,subprocess,tempfile
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(version,office,output):
 if version not in ['v1','v2']:raise SystemExit('Use v1/v2.')
 executable=office or shutil.which('soffice') or shutil.which('soffice.com')
 if not executable:raise SystemExit('Install LibreOffice or specify --office-exe; no personal-cache fallback is used.')
 folder=ROOT/'report/generation/latest';source=folder/'report.json';status=load(folder/'status.json');raw=load(folder/'response.raw.json')
 assert status['returned_model']=='solar-pro4-260806' and status['status']=='success' and status['request_sha256']==load(ROOT/'report/generation/provenance.json')['historical_original_request_SHA256']
 text=raw['choices'][0]['message']['content'].strip()
 if text.startswith('```'):text=text.split('\n',1)[1].rsplit('```',1)[0]
 d=load(source);assert json.loads(text)==d,'Do not edit generated Solar prose.'
 from reproduce import verify_report
 verify_report(d)
 out=(ROOT/output).resolve();assert out.is_relative_to(ROOT.resolve()) and out!=folder.resolve(), 'Output must be a new folder inside this package.';out.mkdir(parents=True,exist_ok=False)
 word=Document();sec=word.sections[0];sec.page_width=Inches(8.2677);sec.page_height=Inches(11.6929);sec.left_margin=sec.right_margin=Inches(.5833)
 for style in ['Normal','Title','Heading 1','Caption']:word.styles[style].font.name='DejaVu Sans'
 word.styles['Normal'].font.size=Pt(10.5);word.core_properties.author='Solar Pro4 / solar-pro4-260806'
 word.styles['Caption'].font.color.rgb=RGBColor(0,0,0)
 word.add_heading(d['title'],0);word.add_paragraph(d['subtitle'])
 plan=load(ROOT/'experiment/r10_outputs/asset_plan.json');figs={f['id']:f for f in plan['figures']};tables={t['id']:t for t in plan['tables']};all_text=[]
 for s in d['sections']:
  h=word.add_heading(s['heading'],1)
  if s['heading'] in ['Human coadministration','Conclusions']:h.paragraph_format.page_break_before=True
  for b in s['blocks']:
   if b['type']=='paragraph':
    p=word.add_paragraph(b['text']);all_text.append(b['text'])
    if s['heading']=='Directly calculated screening':p.paragraph_format.keep_together=True
    if s['heading']=='Conclusions':
     p.paragraph_format.keep_together=True;p.paragraph_format.keep_with_next=b.get('evidence_role')!='scope'
   elif b['type']=='figure':
    p=word.add_paragraph()
    if b['figure_id']=='figure02':p.paragraph_format.page_break_before=True
    p.add_run().add_picture(str(ROOT/figs[b['figure_id']]['path']),width=Inches(7));p.paragraph_format.keep_with_next=True
    p=word.add_paragraph(b['caption'],'Caption');p.paragraph_format.keep_together=True;all_text.append(b['caption'])
   else:
    import csv
    data=list(csv.reader((ROOT/tables[b['table_id']]['path']).open(encoding='utf-8-sig')))
    label='' if b['caption'].startswith('Table ') else 'Table '+str(tables[b['table_id']]['number'])+'. '
    p=word.add_paragraph(label+b['caption']);p.paragraph_format.keep_with_next=True;all_text.append(b['caption'])
    # Automatic pagination; preserve readable10.5pt prose/9pt tables and all Solar words.
    t=word.add_table(rows=1,cols=len(data[0]));t.style='Light Shading Accent 1'
    for i,c in enumerate(data[0]):t.rows[0].cells[i].text=c
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for row in data[1:]:
     rr=t.add_row()
     for i,c in enumerate(row):rr.cells[i].text=c
    for ri,row in enumerate(t.rows):
     row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
     for cell in row.cells:
      shading=OxmlElement('w:shd');shading.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fill','DDE6EE' if ri==0 else 'F0F3F6' if ri%2 else 'FFFFFF');cell._tc.get_or_add_tcPr().append(shading)
      for p in cell.paragraphs:
       for r in p.runs:r.font.size=Pt(9);r.font.color.rgb=RGBColor(0,0,0)
    all_text.extend(' '.join(row) for row in data)
 registry={r['id']:r for r in load(ROOT/'data/reference_registry.json')};used=set(re.findall(r'\bR\d+\b','\n'.join(all_text)))
 for id,r in registry.items():
  m=re.search(r'PMID (\d+)',r['text'])
  if m and m[1] in '\n'.join(all_text):used.add(id)
 word.add_heading('References',1)
 for id in sorted(used,key=lambda x:int(x[1:])):word.add_paragraph('['+id+'] '+registry[id]['text']+'\n'+registry[id]['url'])
 docx=out/'Diazepam_Methadone_Data_Mining_Report.docx';word.save(docx);before=sha(docx)
 with tempfile.TemporaryDirectory(prefix='r10_office_') as temporary:
  profile=Path(temporary).resolve().as_uri()
  subprocess.run([str(executable),'-env:UserInstallation='+profile,'--headless','--convert-to','pdf','--outdir',str(out),str(docx)],check=True,timeout=180)
 assert before==sha(docx)
 with pymupdf.open(out/'Diazepam_Methadone_Data_Mining_Report.pdf') as doc:pages=len(doc)
 audit={'source_Solar_unchanged':True,'DOCX_actual_rendered':True,'pages_including_references':pages,'within20pages':pages<=20,'manual_all_page_review':'PENDING','new_Solar_calls':0,'historical_latest_run_count':1,'historical_previous_independent_runs':2}
 (out/'document_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8');assert pages<=20,'Fix layout/skill and regenerate; do not edit prose.'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--version',required=True);p.add_argument('--office-exe');p.add_argument('--output',default='report/rebuilt');a=p.parse_args();main(a.version,a.office_exe,a.output)
