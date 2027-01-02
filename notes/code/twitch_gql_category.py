import json,sys,urllib.request
def q(query):
    r=urllib.request.Request("https://gql.twitch.tv/gql",data=json.dumps({"query":query}).encode(),headers={"Client-ID":"kimne78kx3ncx6brgo4mv6wki5h1ko","Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=30))
game=sys.argv[1];period=sys.argv[2] if len(sys.argv)>2 else "ALL_TIME"
cur=None;out=[]
for page in range(int(sys.argv[3]) if len(sys.argv)>3 else 3):
    a=f',after:"{cur}"' if cur else ''
    d=q('{game(name:"%s"){clips(criteria:{period:%s},first:100%s){edges{cursor node{slug title viewCount durationSeconds createdAt broadcaster{login}}} pageInfo{hasNextPage}}}}'%(game,period,a))
    if 'errors' in d: print(d['errors'],file=sys.stderr);break
    e=d['data']['game']['clips']['edges']
    for x in e:
        n=x['node'];print(f"{n['viewCount']}|{n['durationSeconds']}|{n['createdAt'][:10]}|{n['broadcaster']['login'] if n['broadcaster'] else '?'}|{n['title']}|https://www.twitch.tv/{n['broadcaster']['login'] if n['broadcaster'] else 'x'}/clip/{n['slug']}")
    if not e or not d['data']['game']['clips']['pageInfo']['hasNextPage']:break
    cur=e[-1]['cursor']
