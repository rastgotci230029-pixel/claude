# usage: pull.py out.json <session ids>  -> collects finished generations from the local session log
import json,glob,sys
def walk(o):
    if isinstance(o,str):
        if o.startswith('{"generation_links"'): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
ids=sys.argv[2:];got={}
for p in glob.glob('/root/.claude/projects/-home-user-claude*/*.jsonl'):
    for l in open(p):
        if not any(i in l for i in ids): continue
        for s in walk(json.loads(l)):
            try:d=json.loads(s)
            except Exception:continue
            for m in d.get('media',[]): got[m['url'].split('/content_generation/')[1].split('/')[0]]=(m,[g for g in d['generation_links'] if g['generation_id']==m['generation_id']][0])
json.dump(dict(session_ids=ids,media=[got[k][0] for k in ids],generation_links=[got[k][1] for k in ids]),open(sys.argv[1],'w'))
