from pathlib import Path
import csv,json,os,argparse,math
ROOT=Path(__file__).resolve().parents[1];INPUT=ROOT/'data/inputs';OUT=ROOT/'experiment/r10_outputs';Q=ROOT;O=OUT
os.environ['MPLCONFIGDIR']=str(ROOT/'.runtime_cache/matplotlib')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def figure(root,rows):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
 out=Path(root)/'experiment/r10_outputs';plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8})
 fig=plt.figure(figsize=(7,6.5));ax=fig.add_axes([.015,.44,.97,.45]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
 def box(x,y,w,h,t):ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.006',fc='#edf3f7',ec='#64818e',lw=.8));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8)
 xs=[.012,.247,.515,.776];ws=[.19,.222,.216,.208]
 for y,texts in [(.59,['Diazepam\nCID3016 / CHEMBL12','Human complex\nCHEMBL2094121\nactivity1412501\nassayCHEMBL829006','GABRA1 / P14867\nGABRB3 / P28472\nGABRG2 / P18507','GABA receptor activation\nR-HSA-977443']),(.17,['Methadone\nCID4095 / CHEMBL651','Human single protein\nCHEMBL233\nactivity24411913\nassayCHEMBL5046487','OPRM1 / P35372\nENSG00000112038','Opioid signalling\nR-HSA-111885'])]:
  for x,w,t in zip(xs,ws,texts):box(x,y,w,.29,t)
  for i,label in enumerate(['binding example','components','membership']):
   ax.add_patch(FancyArrowPatch((xs[i]+ws[i],y+.145),(xs[i+1]-.007,y+.145),arrowstyle='-|>',mutation_scale=10,lw=.8,color='#526b78'));ax.text((xs[i]+ws[i]+xs[i+1])/2,y+.325,label,ha='center',fontsize=7)
 ax.text(.5,.025,'Same component genes → separate Open Targets lookup below; clinical study branches from drugs (Figure3).',ha='center',fontsize=7.5)
 fig.suptitle('Figure1. Identifier joins and disease-annotation evidence',fontsize=12,weight='bold',y=.985)
 fig.text(.035,.94,'373 classroom rows →320CIDs →243 linked CID rows; A59/B62 drugs; common23/253pairs.',fontsize=8)
 fig.text(.035,.905,'A. Drug → ChEMBL target → UniProt protein → Reactome pathway (identifier joins).',fontsize=9,weight='bold')
 fig.text(.035,.407,'B. Separate gene–term records: all sources → clinical/drug annotations excluded.',fontsize=9,weight='bold')
 ax=fig.add_axes([.15,.155,.82,.232]);ax.axis('off');order=['OUD','Anxiety','Insomnia','Sedation','Respiratory depression'];genes=['GABRA1','GABRB3','GABRG2','OPRM1'];lookup={(r['gene'],r['item']):r for r in rows}
 labels=['OUD\nEFO_0010702','Anxiety disorder\nMONDO_0005618','Insomnia\nMONDO_0013600','Sedation\nEFO_0009868','Respiratory depression\nEFO_0009842']
 t=ax.table(cellText=[[lookup[g,i]['display'] for i in order] for g in genes],rowLabels=genes,colLabels=labels,loc='center',cellLoc='center',rowLoc='center',bbox=[0,0,1,1]);t.auto_set_font_size(False);t.set_fontsize(8)
 for (ri,ci),cell in t.get_celld().items():
  cell.set_edgecolor('#bcc7cf');cell.set_linewidth(.6);cell.set_height(.30 if ri==0 else .16)
  if ri==0:cell.set_facecolor('#dde6ee');cell.set_fontsize(7.3)
  elif ci==-1:cell.set_facecolor('#f0f3f6');cell.set_text_props(weight='bold')
  else:cell.set_facecolor('#e3eee8' if lookup[genes[ri-1],order[ci]]['filtered_codes']!='0' else '#f7eadc' if lookup[genes[ri-1],order[ci]]['all_codes']!='0' else '#f5f5f5')
 from matplotlib.patches import Rectangle
 ax.add_patch(Rectangle((.8,0),.2,1,fill=False,edgecolor='#8b5d28',linewidth=.95,transform=ax.transAxes,clip_on=False,zorder=10))
 fig.text(.035,.108,'C: drug-related clinical indication/warning; removed. W: GWAS. E: EVA-coded. L: literature text mining.',fontsize=7.5)
 fig.text(.035,.073,'0: queried/no record at that stage. Terms outside these5 were not queried. Snapshot:2026-11-22.',fontsize=7.5)
 fig.text(.035,.038,'Complex components are not independent assays; annotation types do not establish clinical causality.',fontsize=7.5)
 fig.savefig(out/'Figure1_identifier_connections.png',dpi=300,metadata={'Software':'r11 matplotlib'});plt.close(fig)

def plot(out,targets,cats,coords,center,comp):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.spines.top':False,'axes.spines.right':False})
 fig=plt.figure(figsize=(7,7.5));fig.suptitle('Figure 2. Target counts, shared targets and cohort position',x=.035,ha='left',y=.99,fontsize=11.5,weight='bold')
 fig.text(.035,.95,'A  Unique ChEMBL target IDs per drug',fontsize=10,weight='bold')
 ax=fig.add_axes([.19,.805,.75,.105]);col={'A':'#276b91','B':'#c06b27'}
 for y,name in [(1,'Diazepam'),(0,'Methadone')]:
  vals={r['definition']:r['unique_ChEMBL_target_IDs'] for r in targets if r['drug']==name};a,b=vals['A'],vals['B'];ax.plot([a,b],[y,y],c='#a9afb5',lw=2,zorder=1)
  for k,m in [('A','o'),('B','s')]:ax.scatter(vals[k],y,marker=m,s=48 if k=='A' else 23,c=col[k],zorder=3)
  if a==b:ax.text(a+.45,y,'A = B = 1',va='center',fontsize=9)
  else:
   for k in ['A','B']:ax.annotate(f'{k} = {vals[k]}',(vals[k],y),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9,color=col[k])
 ax.set(yticks=[0,1],yticklabels=['Methadone','Diazepam'],xlim=(0,14),ylim=(-.55,1.75),xticks=[0,1,5,10,13],xlabel='Unique target IDs (complexes are not split into genes)');ax.grid(axis='x',alpha=.12)
 fig.text(.035,.735,'B  Pair similarity under A and B',fontsize=10,weight='bold')
 ax=fig.add_axes([.12,.305,.83,.39]);ax.plot([0,1],[0,1],'--',c='#a7adb1',lw=.7)
 for r in coords:ax.scatter(float(r['A_jaccard']),float(r['B_jaccard']),s=22+13*math.log1p(int(r['pair_count'])),c='#c9dfe8',edgecolors='#487e98',zorder=3)
 for x in [0,1]:
  rs=sorted([r for r in coords if float(r['A_jaccard'])==x],key=lambda r:float(r['B_jaccard']))
  for i,r in enumerate(rs):
   ax.annotate(r['pair_count'],xy=(x,float(r['B_jaccard'])),xytext=(.10 if x==0 else .90,.01+.99*i/(len(rs)-1)),ha='left' if x==0 else 'right',va='center',fontsize=8,arrowprops={'arrowstyle':'-','color':'#91aebb','lw':.6},bbox={'fc':'white','ec':'none','pad':.5})
 for r in coords:
  if float(r['A_jaccard']) not in [0,1]:ax.text(float(r['A_jaccard'])+.025,float(r['B_jaccard']),r['pair_count'],va='center',fontsize=8)
 ax.scatter(0,0,marker='*',s=170,c='#b33b20',edgecolors='black',lw=.6,zorder=7)
 ax.scatter(float(comp['A_jaccard']),float(comp['B_jaccard']),marker='D',s=85,facecolors='white',edgecolors='#6b327a',lw=1.8,zorder=6)
 ax.annotate('Diazepam + methadone\nJaccard A = B = 0; shared = 0',xy=(0,0),xytext=(.23,.17),fontsize=8.5,color='#942d18',arrowprops={'arrowstyle':'->','color':'#942d18'},bbox={'fc':'white','ec':'#c98f7c','boxstyle':'round,pad=.3'})
 ax.set(xlim=(-.055,1.07),ylim=(-.065,1.075),xlabel='A: approved human mechanism target Jaccard',ylabel='B: human assay target Jaccard');ax.grid(alpha=.13)
 fig.text(.12,.235,'Star: center. Diamond: methadone + diphenoxylate. Numbers count coincident PAIRS.',fontsize=7.9)
 fig.text(.035,.19,'C  Exact-score categories across all 253 unique pairs',fontsize=10,weight='bold')
 ax=fig.add_axes([.07,.04,.88,.12]);left=0;colors=['#dbe9ef','#f5d69b','#a5c7bc']
 for c,color in zip(cats,colors):
  pct=c['percent'];ax.barh(0,pct,left=left,height=1.1,color=color,edgecolor='white')
  if c['category']=='equal_positive':ax.annotate(f"Equal positive\n{c['pairs']} pairs ({pct:.2f}%)",xy=(left+pct/2,-.55),xytext=(left+pct/2,-1.0),ha='center',va='top',fontsize=8,arrowprops={'arrowstyle':'-','lw':.7})
  else:ax.text(left+pct/2,0,('Zero under both A and B' if c['category']=='both_zero' else 'Score changed')+f"\n{c['pairs']} pairs ({pct:.2f}%)",ha='center',va='center',fontsize=8.4)
  if c['category']=='both_zero':ax.text(left+pct/2,1.0,'↓ Center belongs here',ha='center',fontsize=8,color='#942d18')
  left+=pct
 ax.set(xlim=(0,100),ylim=(-1.8,1.5));ax.axis('off')
 fig.savefig(out/'Figure2_screening.png',dpi=300,metadata={'Software':'r13 matplotlib'});plt.close(fig)

def figure3():
 clinical=read(INPUT/'clinical.csv');fig,axs=plt.subplots(1,2,figsize=(7,4.8));fig.subplots_adjust(left=.105,right=.985,bottom=.34,top=.77,wspace=.48)
 fig.suptitle('Figure3. Peak changes in the same eight methadone patients',fontsize=12,weight='bold',y=.97);fig.text(.105,.88,'Added placebo, diazepam 10 mg or diazepam 20 mg; randomized, double-blind crossover',fontsize=9)
 for ax,metric,color,title in zip(axs,['VAS sedation','Reaction time'],['#276b91','#a45432'],['A  Self-rated sedation','B  Simple reaction time']):
  rs=sorted([r for r in clinical if r['measure']==metric],key=lambda r:int(r['diazepam_mg']));means=[float(r['mean']) for r in rs];sd=[float(r['plus_minus_value']) for r in rs]
  ax.errorbar(range(3),means,yerr=sd,fmt='o',mfc='white',ms=6,c=color,capsize=4,lw=1.5);ax.axhline(0,c='#aaa',ls='--',lw=.7);ax.set_xticks(range(3),['Placebo','10 mg','20 mg']);ax.set_xlabel('Added diazepam (or placebo)');ax.set_ylabel('Peak change from predose baseline\n('+rs[0]['unit']+')');ax.set_title(title,loc='left',fontsize=10);ax.set_xlim(-.4,2.4);ax.set_ylim((-8,108) if metric=='VAS sedation' else (-8,86));ax.grid(axis='y',alpha=.15)
  for i,r in enumerate(rs):ax.text(i,means[i]+sd[i]+2.5,r['mean']+' ± '+r['plus_minus_value'],ha='center',fontsize=8.5,color=color)
  if metric=='Reaction time':ax.plot([0,0,2,2],[67,70,70,67],c='#444',lw=.9);ax.text(1,73,'P < 0.05 vs placebo',ha='center',fontsize=8)
 fig.text(.105,.18,'Mean ± SD; these markers are group summaries, not individual participant values.',fontsize=9)
 fig.text(.105,.105,'Sedation cells are unmarked in Table3; an absent mark does not establish no effect.',fontsize=8.5)
 fig.text(.105,.045,'PMID16702892, Table3, p280. Different units; no new tests or synergy estimate.',fontsize=8.5)
 fig.savefig(OUT/'Figure3_human_cotherapy.png',dpi=300,metadata={'Software':'r10 matplotlib'});plt.close(fig)

def figure4():
 os.environ['MPLCONFIGDIR']=str(Q/'.runtime_cache/matplotlib')
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(figsize=(7,1.8));fig.subplots_adjust(left=.32,right=.88,bottom=.33,top=.92)
 for y,r in zip([1,0],pgx):
  ax.hlines(y,r['q1_min'],r['q3_min'],color='#315b78',lw=2.5);ax.plot(r['median_min'],y,'o',color='#ab613d',ms=6)
  ax.text(r['q3_min']+.6,y,f"{r['median_min']} ({r['q1_min']}–{r['q3_min']})",va='center',fontsize=9)
 ax.set(yticks=[1,0],yticklabels=['PM: two variant alleles','EM: *1/*1'],xlabel='Emergence from general anesthesia (min)',xlim=(0,26),ylim=(-.5,1.5),xticks=[0,5,10,15,20,25]);ax.grid(axis='x',alpha=.15)
 fig.savefig(O/'Figure4_CYP2C19_emergence.png',dpi=300);plt.close(fig)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('number',type=int,choices=[1,2,3,4]);a=p.parse_args();OUT.mkdir(parents=True,exist_ok=True)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 if a.number==1:figure(ROOT,read(ROOT/'data/ot_gene_term_summary.csv'))
 elif a.number==2:
  selected=read(OUT/'selected_pair_and_center.csv');targets=read(OUT/'center_target_counts.csv')
  for r in targets:r['unique_ChEMBL_target_IDs']=int(r['unique_ChEMBL_target_IDs'])
  plot(OUT,targets,load(OUT/'screening_category_audit.json')['categories'],read(OUT/'screening_coordinates.csv'),next(r for r in selected if r['role']=='center'),next(r for r in selected if r['role']=='overlap_example'))
 elif a.number==3:
  plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':10,'axes.titlesize':10,'axes.spines.top':False,'axes.spines.right':False});figure3()
 else:
  pgx=read(ROOT/'data/CYP2C19_emergence_verified.csv')
  for r in pgx:
   for k in ['median_min','q1_min','q3_min']:r[k]=int(r[k])
  figure4()
