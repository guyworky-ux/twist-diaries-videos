import json,sys,urllib.request
def q(query):
    r=urllib.request.Request("https://gql.twitch.tv/gql",data=json.dumps({"query":query}).encode(),headers={"Client-ID":"kimne78kx3ncx6brgo4mv6wki5h1ko","Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=30))
game,period,lang=sys.argv[1:4]
d=q('{game(name:"%s"){clips(criteria:{period:%s,languages:[%s]},first:100){edges{node{slug title viewCount durationSeconds createdAt broadcaster{login}}}}}}'%(game,period,lang))
if 'errors' in d: print(d['errors'],file=sys.stderr)
for x in d['data']['game']['clips']['edges']:
    n=x['node'];b=n['broadcaster']['login'] if n['broadcaster'] else 'x'
    print(f"{n['viewCount']}|{n['durationSeconds']}|{n['createdAt'][:10]}|{b}|{n['title']}|{n['slug']}")
