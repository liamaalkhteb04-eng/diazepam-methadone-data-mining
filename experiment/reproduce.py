"""Public-input exact-score analysis and unchanged saved-response verification; offline only."""
from pathlib import Path
from fractions import Fraction
from itertools import combinations
from collections import Counter
import json,csv,hashlib,shutil,sys,subprocess,os
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'experiment/r10_outputs'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write(p,rs):
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def verify_report(d):
 facts=load(ROOT/'data/reported_facts.json');assert d['verification']==facts
 assert [b.get('evidence_role') for b in d['sections'][-1]['blocks']]==['hypothesis','observation','scope']
 assert facts['center_A_shared']==facts['center_B_shared']==facts['center_A_Jaccard']==facts['center_B_Jaccard']==0
 assert facts['changed_scores']==facts['increases']+facts['decreases']==67
 assert facts['CYP2C19_emergence_min']=={'PM':[18,13,21],'EM':[10,8,12]}
 assert facts['synergy_established'] is False and facts['additive_vs_supra_additive_distinguishable'] is False
 return True
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 sets={k:{r['cid']:r for r in read(ROOT/f'data/inputs/{k}_sets.csv')} for k in ['A','B']}
 assert len(sets['A'])==59 and len(sets['B'])==62
 for k in ['A','B']:
  assert len(sets[k])==len(read(ROOT/f'data/inputs/{k}_sets.csv'))
  for r in sets[k].values():assert r['target_status']=='complete' and len(set(r['target_ids'].split(';')))==int(r['n_targets'])>0
 common=sorted(sets['A'].keys()&sets['B'].keys(),key=int);assert len(common)==23
 catalog={r['target_id']:r['target_name'] for r in read(ROOT/'data/inputs/target_catalog.csv')};pairs=[]
 for ca,cb in combinations(common,2):
  if sets['A'][ca]['parent']==sets['A'][cb]['parent']:continue
  r={'cid_a':ca,'cid_b':cb,'drug_a':sets['A'][ca]['drug'],'drug_b':sets['A'][cb]['drug'],'chembl_a':sets['A'][ca]['parent'],'chembl_b':sets['A'][cb]['parent']};scores={}
  for k in ['A','B']:
   a=set(sets[k][ca]['target_ids'].split(';'));b=set(sets[k][cb]['target_ids'].split(';'));s=a&b;u=a|b;j=Fraction(len(s),len(u));oc=Fraction(len(s),min(len(a),len(b)));scores[k]=(j,oc)
   r.update({k+'_n_a':len(a),k+'_n_b':len(b),k+'_shared':len(s),k+'_union':len(u),k+'_jaccard':float(j),k+'_jaccard_exact':str(j),k+'_overlap':float(oc),k+'_overlap_exact':str(oc),k+'_shared_ids':';'.join(sorted(s)),k+'_shared_names':'; '.join(catalog[t] for t in sorted(s))})
  r['changed_exact']=scores['A'][0]!=scores['B'][0];r['changed_original_float']=r['B_jaccard']-r['A_jaccard']!=0;r['value_origin']='analysis-calculated from frozen target IDs';pairs.append(r)
 assert len(pairs)==253 and len({(r['cid_a'],r['cid_b']) for r in pairs})==253
 write(OUT/'screening_pairs.csv',pairs)
 chosen=sorted([r for r in pairs if r['A_shared'] and r['B_shared']],key=lambda r:(-min(Fraction(r['A_overlap_exact']),Fraction(r['B_overlap_exact'])),-min(Fraction(r['A_jaccard_exact']),Fraction(r['B_jaccard_exact'])),tuple(sorted([r['chembl_a'],r['chembl_b']])),int(r['cid_a']),int(r['cid_b'])))[0]
 center=next(r for r in pairs if {r['cid_a'],r['cid_b']}=={'3016','4095'});write(OUT/'selected_pair_and_center.csv',[dict(role='center',**center),dict(role='overlap_example',**chosen)])
 mult=Counter((r['A_jaccard_exact'],r['B_jaccard_exact']) for r in pairs)
 coords=[{'A_exact':a,'B_exact':b,'A_jaccard':float(Fraction(a)),'B_jaccard':float(Fraction(b)),'pair_count':n} for (a,b),n in sorted(mult.items(),key=lambda x:(Fraction(x[0][0]),Fraction(x[0][1])))];write(OUT/'screening_coordinates.csv',coords)
 counter=Counter();inc=dec=0
 for r in pairs:
  a,b=Fraction(r['A_jaccard_exact']),Fraction(r['B_jaccard_exact']);counter['both_zero' if a==b==0 else 'equal_positive' if a==b else 'score_changed']+=1;inc+=b>a;dec+=b<a
 assert (counter['both_zero'],counter['equal_positive'],counter['score_changed'],inc,dec)==(173,13,67,29,38)
 cats=[{'category':k,'English_label':label,'pairs':counter[k],'denominator_pairs':253,'percent':100*counter[k]/253,'percent_display':f'{100*counter[k]/253:.2f}','criterion':criterion} for k,label,criterion in [('both_zero','Zero under both A and B','A_exact = B_exact = 0'),('equal_positive','Equal positive scores','A_exact = B_exact > 0'),('score_changed','Score changed','A_exact != B_exact')]]
 write(OUT/'screening_categories.csv',cats);save(OUT/'screening_category_audit.json',{'kind':'PUBLIC_INPUT_RECOMPUTATION','categories':cats,'common_drugs':23,'unique_pairs':253,'duplicate_pairs':0,'missing_target_ID_sets':0,'increased':inc,'decreased':dec,'center_shared_A_B':[center['A_shared'],center['B_shared']],'workbook_used':False})
 targets=[]
 for cid,name in [('3016','Diazepam'),('4095','Methadone')]:
  for k in ['A','B']:targets.append({'drug':name,'cid':cid,'definition':k,'unique_ChEMBL_target_IDs':len(set(sets[k][cid]['target_ids'].split(';'))),'target_IDs':sets[k][cid]['target_ids'],'source':f'data/inputs/{k}_sets.csv'})
 write(OUT/'center_target_counts.csv',targets)
 for name in ['Table1_database_extraction.csv','Table2_evidence_synthesis.csv']:shutil.copyfile(ROOT/'data/reported'/name,OUT/name)
 shutil.copyfile(ROOT/'data/CYP2C19_emergence_verified.csv',OUT/'CYP2C19_emergence_verified.csv')
 for r in read(ROOT/'data/CYP2C19_emergence_verified.csv'):
  expected=[18,13,21] if r['group'].startswith('Poor') else [10,8,12];assert [int(r[k]) for k in ['median_min','q1_min','q3_min']]==expected
 facts=load(ROOT/'data/reported_facts.json');assert facts['both_zero_pairs']==173 and facts['equal_positive_pairs']==13 and facts['increases']==inc and facts['decreases']==dec
 save(OUT/'expected_facts.json',facts)
 # No original article, course notice or participant-level file is opened.
 for i in range(1,5):subprocess.run([sys.executable,'-B',str(ROOT/'experiment/plot_figures.py'),str(i)],cwd=ROOT,check=True,timeout=120)
 sections=['Data sources and identifier linking','Directly calculated screening','Human coadministration','Metabolism, psychiatric relevance and individual differences']
 names=['Figure1_identifier_connections.png','Figure2_screening.png','Figure3_human_cotherapy.png','Figure4_CYP2C19_emergence.png']
 save(OUT/'asset_plan.json',{'figures':[{'id':f'figure0{i}','number':i,'path':'experiment/r10_outputs/'+n,'section':section,'script':'experiment/plot_figures.py'} for i,(n,section) in enumerate(zip(names,sections),1)],'tables':[{'id':'table01','number':1,'path':'experiment/r10_outputs/Table1_database_extraction.csv'},{'id':'table02','number':2,'path':'experiment/r10_outputs/Table2_evidence_synthesis.csv'}]})
 baseline=load(ROOT/'data/reproduction_baseline.json');checks=[{'file':n,'identical':sha(OUT/n)==h,'sha256':sha(OUT/n)} for n,h in baseline['artifact_SHA256'].items()]
 report=load(ROOT/'report/generation/latest/report.json');verify_report(report)
 assert all(x['identical'] for x in checks),[x for x in checks if not x['identical']]
 save(ROOT/'experiment/validation/reproduction.json',{'status':'PASS','public_input_only':True,'API_calls':0,'workbook_used':False,'raw_abstracts_used':False,'participant_records_used':False,'counts':baseline['counts'],'same_as_original_artifact_hashes':checks,'Table1_original_inventory_counts':'Frozen verified aggregates; not recalculated from an omitted workbook','emergence_median_IQR_minutes':baseline['emergence'],'core_conclusions_checked_against_stored_response':True})
 print(json.dumps({'status':'PASS','public_inputs_only':True,'API_calls':0,'counts':baseline['counts'],'unchanged_artifacts':len(checks)}))
if __name__=='__main__':main()
