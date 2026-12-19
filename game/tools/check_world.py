"""Read-only consistency checks for the bundled world. Run with Python 3."""
from collections import Counter, deque
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'data/world.json').read_text(encoding='utf8'))
def require(ok, message):
    if not ok:
        raise ValueError(message)
def index(name):
    entries = data[name]
    by_id = {r['id']: r for r in entries}
    require(len(by_id) == len(entries), 'duplicate ID in '+name)
    return by_id

villages, routes, people, cases, stories, journeys = [index(name) for name in
    ('VILLAGES','ROUTES','RESIDENTS','CASES','STORIES','JOURNEYS')]
graph = {v:set() for v in villages}
for code,r in routes.items():
    a,b = r['a'],r['b']
    require(a in villages and b in villages and a != b and r['h'] > 0,code)
    require(b not in graph[a], 'duplicated route '+code)
    graph[a].add(b)
    graph[b].add(a)
for v in villages:
    queue, seen = deque([v]), {v}
    while queue:
        for w in graph[queue.popleft()] - seen:
            queue.append(w)
            seen.add(w)
    require(seen == set(villages),'unreachable from '+v)
    for sprite,_ in villages[v]['marks']:
        require((root/'assets/img'/(sprite+'.webp')).is_file(),sprite)
counts = Counter(r['v'] for r in people.values())
for v in villages:
    require(counts[v] == (6 if villages[v]["core"] else 2),'resident count in '+v)
for code,r in cases.items():
    require(r['v'] in villages and r['who'] in people and r['key'] in data['ITEMS'],code)
    require(people[r['who']]['v']==r['v'],'misplaced case owner '+code)
for code,r in stories.items():
    require(r['v'] in villages and r['echo'] in villages,code+' echo')
    require(len(r['opts'])==2 and all(len(o)==2 and all(o) for o in r['opts']),code+' options')
for code,j in journeys.items():
    require(all(s in stories for s in j['need']) and len(j['opts'])==2,code)
for f in ['Rabar_038.ttf','Rabar_043.ttf']:
    require((root/'assets/fonts'/f).is_file(),f)
for f in ['logo','dusk','home_scene','spouts','parchment','grandmother_piroze','traveller_man','traveller_woman']:
    require((root/'assets/img'/(f+'.webp')).is_file(),f)
print('Village pairs reachable',len(graph)*(len(graph)-1))
print('Roads',len(routes),'Residents',len(people),'Cases',len(cases),'Stories',len(stories),'Journeys',len(journeys))
print('World links and references OK')
