import json,sys,urllib.request
def q(query):
    r=urllib.request.Request("https://gql.twitch.tv/gql",data=json.dumps({"query":query}).encode(),headers={"Client-ID":"kimne78kx3ncx6brgo4mv6wki5h1ko","Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=30))
for login in sys.argv[2:]:
    d=q('{user(login:"%s"){clips(criteria:{period:%s},first:100){edges{node{slug title viewCount durationSeconds createdAt}}}}}'%(login,sys.argv[1]))
    try:
        for x in d['data']['user']['clips']['edges']:
            n=x['node'];print(f"{n['viewCount']}|{n['durationSeconds']}|{n['createdAt'][:10]}|{login}|{n['title']}|{n['slug']}")
    except Exception as e: print(login,d,file=sys.stderr)
