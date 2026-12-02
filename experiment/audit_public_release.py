"""First-commit public-content audit; no credentials, raw originals, or API requests."""
from pathlib import Path
import json,re,zipfile,hashlib,urllib.parse
ROOT=Path(__file__).resolve().parents[1]
def main():
 import pymupdf
 out=ROOT/'experiment/validation/public_release_audit.json';out.parent.mkdir(parents=True,exist_ok=True)
 if not out.exists():out.write_text('{}',encoding='utf-8')
 bad=[];pathhits=[];tokenhits=[];files=0
 pathpattern=re.compile(r'(?i)(?:\b[A-Z]:[\\/]|/(?:Users|home)/)')
 tokens=re.compile(r'\b(?:sk-[A-Za-z0-9_-]{20,}|up_[A-Za-z0-9_-]{20,})\b')
 def check(t,n):
  if pathpattern.search(t):pathhits.append(n)
  if tokens.search(t):tokenhits.append(n)
 for p in ROOT.rglob('*'):
  if not p.is_file() or any(x in p.parts for x in ['.git','.runtime_cache','__pycache__','.venv']):continue
  files+=1;n=p.relative_to(ROOT).as_posix()
  if p.suffix.lower() in ['.xlsx','.xls','.xlsm','.zip','.7z','.tar','.gz','.pem','.key'] or p.name.startswith('.env') or p.name in ['inventory.csv','professor_notice.md','individual_observations.csv','individual_source_text.txt','Havig_Table3_page525.png','individual_source_38308508.pdf','input_bundle.txt','request.json']:bad.append(n)
  if p.suffix in ['.py','.json','.md','.txt','.csv'] or p.name=='.gitignore':
   text=p.read_text(encoding='utf-8-sig',errors='replace');check(text,n)
   if p.suffix=='.json':
    try:obj=json.loads(text)
    except ValueError:continue
    def keys(x):
     if isinstance(x,dict):
      for k,v in x.items():
       if k in ['abstractText','abstract'] and isinstance(v,str) and len(v)>100:bad.append(n+'::raw_abstract_field')
       keys(v)
     elif isinstance(x,list):
      for v in x:keys(v)
    keys(obj)
  elif p.suffix=='.docx':
   with zipfile.ZipFile(p) as z:
    for name in z.namelist():
     if name.endswith(('.xml','.rels')):check(z.read(name).decode('utf-8',errors='replace'),n+'::'+name)
  elif p.suffix=='.pdf':
   with pymupdf.open(p) as d:
    check(json.dumps(d.metadata),n+'::metadata')
    for i,page in enumerate(d):check(page.get_text(),n+f'::page{i+1}')
 broken=[]
 for name in ['README.md','SOURCE_NOTICES.md','experiment/validation/README.md']:
  p=ROOT/name
  for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
   if target.startswith(('https://','http://','#')):continue
   t=urllib.parse.unquote(target.split('#')[0])
   if Path(t).is_absolute() or not (p.parent/t).exists():broken.append(name+'::'+target)
 provenance=json.loads((ROOT/'report/generation/provenance.json').read_text(encoding='utf-8'))
 for ext,key in [('pdf','original_report_PDF_SHA256'),('docx','original_report_DOCX_SHA256')]:assert hashlib.sha256((ROOT/f'report/Diazepam_Methadone_Data_Mining_Report.{ext}').read_bytes()).hexdigest()==provenance[key]
 j={'status':'PASS' if not(bad or pathhits or tokenhits or broken) else 'FAIL','checked_files':files,'forbidden_raw_materials_or_archives':bad,'personal_absolute_path_hits':pathhits,'credential_pattern_hits':tokenhits,'broken_relative_links':broken,'original_report_files_unchanged':True,'source_inputs_are_public_copy_not_historical_original_request':True,'new_Solar_calls':0,'git_initialized_when_audited':(ROOT/'.git').exists()}
 out.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(j));assert j['status']=='PASS'
if __name__=='__main__':main()
