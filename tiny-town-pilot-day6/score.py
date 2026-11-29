import sys,json,importlib.util
from pathlib import Path
p=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('bench',p.parent/'tiny-town-pilot-day4/benchmark.py')
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
t,_,_=m.load()
q=json.loads((p/'questions.json').read_text())
a=json.loads((p/'answer_key.json').read_text())
if sys.argv[1]=='test':
    assert m.score({'tiles':t,'relationships':a},t,q,a)['relationship_accuracy']==1
    print('PASS')
else:
    print(json.dumps(m.score(json.loads(Path(sys.argv[1]).read_text()),t,q,a),indent=2))
