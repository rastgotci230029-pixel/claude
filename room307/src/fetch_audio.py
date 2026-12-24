import json,sys,subprocess,re
d=json.load(open(sys.argv[1])); names=dict(zip(d['session_ids'],sys.argv[2:])); link={g['generation_id']:g.get('fallback_download_url') for g in d['generation_links']}
try: W=json.load(open('audio/words.json'))
except Exception: W={}
for m in d['media']:
    sid=m['url'].split('/content_generation/')[1].split('/')[0]; n=names[sid]
    r=subprocess.run(['curl','-sS','-f','-o',f'audio/raw/{n}.mp3',link[m['generation_id']]]); L=[]
    for w in m.get('words',[]):
        t=w['text']
        if t.startswith('['):
            if t!='[laughs]' or not L or L[-1]['w'] : L.append(dict(tag=t,a=w['start'],w=[]))
            if t=='[laughs]': L[-1]['w'].append(['هاها',w['start'],w['end']])
        else: L[-1]['w'].append([re.sub(r'[^\w]','',t),w['start'],w['end']])
    for i,l in enumerate(L): l['b']=L[i+1]['a']-.02 if i+1<len(L) else m['duration_secs']; l['b']=min(l['b'],l['w'][-1][2]+.18)
    if L: W[n]=L
    print(n,r.returncode,m['duration_secs'],[(round(l['a'],2),round(l['b'],2),l['w'][-1][0]) for l in L])
json.dump(W,open('audio/words.json','w'),ensure_ascii=False)
