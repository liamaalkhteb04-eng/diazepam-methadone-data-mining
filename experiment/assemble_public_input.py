"""Create a clearly labelled public input copy. Does not import an HTTP client or call Solar."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 prompt=(ROOT/'skill/r10/Solar_prompt.txt').read_text(encoding='utf-8');provenance=load(ROOT/'report/generation/provenance.json')
 assert hashlib.sha256((ROOT/'skill/r10/Solar_prompt.txt').read_bytes()).hexdigest()==provenance['actual_system_prompt_sha256']
 obj={'label':'PUBLIC_COPY_NOT_THE_ORIGINAL_HISTORICAL_REQUEST','not_transmitted_to_Solar':True,'original_request_payload_omitted':True,'original_request_SHA256':provenance['historical_original_request_SHA256'],'actual_writing_prompt':prompt,'public_fact_summary':load(ROOT/'data/public_evidence_summaries.json'),'reported_facts':load(ROOT/'data/reported_facts.json'),'stored_aggregate_scope':load(ROOT/'data/aggregate_provenance.json'),'recomputed_screen':load(ROOT/'experiment/r10_outputs/screening_category_audit.json'),'excluded_raw_content':load(ROOT/'data/public_release_scope.json')['excluded']}
 (ROOT/'data/public_input.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Public input copy assembled; API calls=0; original historical payload not reproduced.')
if __name__=='__main__':main()
