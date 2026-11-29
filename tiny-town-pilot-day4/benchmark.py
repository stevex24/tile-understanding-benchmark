import argparse, csv, json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent

def rows(path):
    with path.open(newline='') as f: return list(csv.DictReader(f))

def load():
    t=rows(ROOT/'tiny-town-pilot-day2/ground_truth.csv')
    q=json.loads((ROOT/'tiny-town-pilot-day3/questions.json').read_text())
    a=rows(ROOT/'tiny-town-pilot-day3/answer_key.csv')
    labels={r['tile_id']:r['label'] for r in t}
    answers={r['id']:r['answer'] for r in a}
    assert len(t)==len(labels)==30 and len(q)==len(a)==len(answers)==20
    assert {r['id'] for r in q}==set(answers)
    assert all(answers[r['id']] in r['options'] for r in q)
    return labels,q,answers

def score(pred, truth, questions, answers):
    if set(pred)!= {'tiles','relationships'}: raise ValueError('Expected tiles and relationships objects')
    t,r=pred['tiles'],pred['relationships']
    if set(t)!=set(truth) or set(r)!=set(answers): raise ValueError('Missing or extra IDs; correct response format before scoring')
    if not set(t.values())<=set(truth.values()) or not set(r.values())<=set('ABCD'): raise ValueError('Invalid label or option')
    per={}
    for c in sorted(set(truth.values())):
        tp=sum(t[k]==truth[k]==c for k in truth)
        fp=sum(t[k]==c and truth[k]!=c for k in truth)
        fn=sum(t[k]!=c and truth[k]==c for k in truth)
        p=tp/(tp+fp) if tp+fp else 0
        rec=tp/(tp+fn) if tp+fn else 0
        per[c]={'precision':p,'recall':rec,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0,'tp':tp,'fp':fp,'fn':fn}
    acc=sum(t[k]==truth[k] for k in truth)/len(truth)
    cats={}
    for c in sorted({x['category'] for x in questions}):
        ids=[x['id'] for x in questions if x['category']==c]
        cats[c]=sum(r[k]==answers[k] for k in ids)/len(ids)
    return {'classification_accuracy':acc,'micro_f1':acc,'macro_f1':sum(x['f1'] for x in per.values())/len(per),'per_class':per,'relationship_accuracy':sum(r[k]==answers[k] for k in answers)/len(answers),'relationship_by_category':cats}

def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['prepare','test','score']); p.add_argument('response',nargs='?'); args=p.parse_args()
    truth,q,a=load()
    if args.mode=='prepare':
        prompt='Classify each tile in the attached numbered atlas and answer the relationship questions. Use only these labels: grass (including flowers), dirt (including grass/dirt transitions), stone_path (including surrounding grass), vegetation (including tree components), roof (including gables), wall (without doors), door (including surrounding wall). Return only JSON with two objects named tiles and relationships. Assign exactly one label to each tile ID and one option letter A-D to each question ID. Use the attached visual material. Do not omit any ID.\nTile IDs: '+', '.join(truth)+'\nQuestions:\n'+json.dumps(q,indent=2)+'\nExample response structure (placeholders, not answers): {"tiles":{"K0000":"label"},"relationships":{"Q01":"letter"}}\n'
        (HERE/'prompt.txt').write_text(prompt); print('Wrote prompt.txt')
    elif args.mode=='test':
        perfect={'tiles':dict(truth),'relationships':dict(a)}
        s=score(perfect,truth,q,a); assert s['macro_f1']==s['relationship_accuracy']==1
        wrong={'tiles':{k:next(c for c in sorted(set(truth.values())) if c!=v) for k,v in truth.items()},'relationships':{k:next(c for c in 'ABCD' if c!=v) for k,v in a.items()}}
        s=score(wrong,truth,q,a); assert s['macro_f1']==s['relationship_accuracy']==0
        partial={'tiles':dict(truth),'relationships':dict(a)}; k=next(iter(truth)); partial['tiles'][k]='roof'; k=next(iter(a)); partial['relationships'][k]=next(c for c in 'ABCD' if c!=a[k]); s=score(partial,truth,q,a); assert s['classification_accuracy']==29/30 and s['relationship_accuracy']==19/20
        try: score({'tiles':{},'relationships':{}},truth,q,a)
        except ValueError: pass
        else: raise AssertionError('Missing IDs accepted')
        print('PASS: perfect, all wrong, one error per task, missing IDs rejected')
    else:
        if not args.response: p.error('score requires response JSON path')
        print(json.dumps(score(json.loads(Path(args.response).read_text()),truth,q,a),indent=2))
if __name__=='__main__': main()
