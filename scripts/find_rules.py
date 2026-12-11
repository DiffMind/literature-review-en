#!/usr/bin/env python3
"""Retrieve conditional writing decisions and a bounded set of source records."""
import argparse,json,pathlib,re,sys
REF=pathlib.Path(__file__).resolve().parents[1]/'references'
def read(n):return json.loads((REF/n).read_text('utf-8'))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--query',default='');p.add_argument('--scope',choices=['article','section','paragraph']);p.add_argument('--family',choices=['embedded','contextual','narrative','conceptual','tutorial','qualitative','mapping','meta','ipd','network','umbrella','case','hybrid']);p.add_argument('--limit',type=int,default=3)
 m=p.add_mutually_exclusive_group();m.add_argument('--rule');m.add_argument('--case','--paper',dest='case');m.add_argument('--evidence');m.add_argument('--counter');m.add_argument('--stats',action='store_true');m.add_argument('--list',action='store_true');m.add_argument('--screen',choices=['all','review_primary','review_hybrid_or_evidence_reanalysis','adjacent_not_counted_as_review','excluded_nonreview']);a=p.parse_args()
 if not 1<=a.limit<=8:p.error('--limit must be 1 to 8')
 rules=read('rules.json')
 def compact(r):
  d=dict(r);d['case_link_count_not_frequency']=len(d['evidence_cases']);d['evidence_cases']=d['evidence_cases'][:a.limit];d['complete_link_record']='references/rules.json';return d
 if a.stats:out=read('stats.json')
 elif a.list:out=[{k:r[k]for k in ['id','title','writing_decision','scopes']}for r in rules]
 elif a.rule:
  full=next((r for r in rules if r['id']==a.rule.upper()),None);out=compact(full)if full else None
  if out:
   wanted={x['paper_id']for x in out['evidence_cases']}
   out['case_previews']=[{k:c[k]for k in ['paper_id','title','writing_branch','primary_semantic_synthesis','conditions_and_counterobservations','inspected_annotation_units']}for c in read('cases.json')if c['paper_id']in wanted]
 elif a.case:out=next((c for c in read('cases.json')if c['paper_id']==a.case),None)
 elif a.evidence:out=read('evidence.json')['units'].get(a.evidence)
 elif a.counter:out=next((c for c in read('countercases.json')if c['id']==a.counter.upper()),None)
 elif a.screen:
  s=read('screening.json');rows=[r for r in s['papers']if a.screen=='all'or r['decision']==a.screen];terms=[t.casefold()for t in a.query.split()if t]
  if terms:rows=[r for r in rows if any(t in json.dumps(r,ensure_ascii=False).casefold()for t in terms)]
  out={'counts':s['counts'],'matched':len(rows),'returned':min(len(rows),a.limit),'papers':rows[:a.limit],'complete_ledger':'references/screening.json','note':'These are whole-article genre strata. A nonreview article may still contain literature-review functions; see --case.'}
 else:
  terms=[t.casefold()for t in a.query.split()if t];scored=[]
  for r in rules:
   if a.scope and a.scope not in r['scopes']:continue
   if a.family and not any(c['branch']==a.family for c in r['evidence_cases']):continue
   body=json.dumps({k:r[k]for k in ['id','title','applies_when','writing_decision','writing_actions','variation_or_countercondition']},ensure_ascii=False).casefold();score=sum(body.count(t)for t in terms)
   if terms and not score:continue
   scored.append((score,r))
  scored.sort(key=lambda x:-x[0]);out={'query':a.query,'family':a.family,'matched':len(scored),'returned':min(a.limit,len(scored)),'rules':[compact(r)for _,r in scored[:a.limit]],'note':'Case links describe applicability or qualification, not frequencies or validation votes. Query output is bounded; complete records remain in references.'}
 if out is None:print(json.dumps({'error':'ID not found; no substitute was invented.'},ensure_ascii=False));return 2
 print(json.dumps(out,ensure_ascii=False,indent=2));return 0
if __name__=='__main__':
 if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
 raise SystemExit(main())
