import os,json,urllib.request,datetime as dt,html,collections,pathlib
OUT=pathlib.Path('generated'); OUT.mkdir(exist_ok=True)
def query(q,variables):
 r=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q,'variables':variables}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-dashboard'})
 with urllib.request.urlopen(r,timeout=45) as f: d=json.load(f)
 if d.get('errors'): raise RuntimeError(d['errors'])
 return d['data']['user']
Q='''query($login:String!,$after:String){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}} repositories(first:100,after:$after,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){pageInfo{hasNextPage endCursor} nodes{stargazerCount languages(first:100){edges{size node{name}}}}}}}'''
def svg(name,w,h,body):
 (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="#0d1117" stroke="#30363d"/><g font-family="Verdana, sans-serif">{body}</g></svg>')
def t(x,y,s,size=13,color='#c9d1d9'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{html.escape(str(s))}</text>'
def render(c,stars,langs):
 cal=c['contributionCalendar']; days=sorted((d['date'],d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays']); today=dt.datetime.now(dt.timezone.utc).date(); days=[(d,n) for d,n in days if dt.date.fromisoformat(d)<=today]; best=run=0; prev=None
 for d,n in days:
  date=dt.date.fromisoformat(d); run=(run+1 if prev and date-prev==dt.timedelta(days=1) else 1) if n else 0; best=max(best,run); prev=date
 current=0; expected=today
 counts=dict(days)
 if not counts.get(str(expected),0): expected-=dt.timedelta(days=1)
 while counts.get(str(expected),0): current+=1; expected-=dt.timedelta(days=1)
 b=t(20,29,'GitHub statistics',18,'#80cda0')
 for i,(label,val) in enumerate([('Public repository stars',stars),('Commits (last year)',c['totalCommitContributions']),('Pull requests (last year)',c['totalPullRequestContributions']),('Issues (last year)',c['totalIssueContributions']),('Contributions (last year)',cal['totalContributions'])]): b+=t(20,57+i*23,label)+t(320,57+i*23,val,13,'#80cda0')
 svg('stats.svg',400,174,b)
 svg('streak.svg',400,174,t(20,29,'Contribution streak',18,'#80cda0')+t(25,85,current,35,'#80cda0')+t(220,85,best,35,'#80cda0')+t(25,110,'Current days')+t(220,110,'Longest days')+t(25,145,'Rolling year · UTC',11))
 total=sum(langs.values()); top=langs.most_common(5); b=t(20,29,'Top languages · public repositories',16,'#80cda0'); x=20; colors=['#80cda0','#569cd6','#c586c0','#dcdcaa','#ce9178']
 for i,(lang,n) in enumerate(top):
  width=360*n/total; b+=f'<rect x="{x}" y="43" width="{width}" height="10" fill="{colors[i]}"/>'; x+=width; b+=t(20,75+i*19,lang)+t(300,75+i*19,f'{n/total:.1%}',12,colors[i])
 if not top:b+=t(20,80,'No public language data yet')
 svg('languages.svg',400,174,b)
 recent=[(str(today-dt.timedelta(days=i)),counts.get(str(today-dt.timedelta(days=i)),0)) for i in reversed(range(30))]; maximum=max(1,max(n for _,n in recent)); b=t(20,28,'Activity · last 30 days',17,'#80cda0'); points=[]
 for i,(d,n) in enumerate(recent):
  x=28+i*25; y=130-80*n/maximum; points.append(f'{x},{y}'); b+=f'<rect x="{x-5}" y="{y}" width="10" height="{130-y}" rx="2" fill="#285b40"/>'
 b+=f'<polyline points="{" ".join(points)}" fill="none" stroke="#80cda0" stroke-width="2"/>'+t(20,151,recent[0][0],10)+t(680,151,recent[-1][0],10)+t(620,28,f'Peak: {maximum if any(n for _,n in recent) else 0}',12)
 svg('activity.svg',780,165,b)
def main():
 after=None; stars=0; langs=collections.Counter()
 while True:
  u=query(Q,{'login':os.environ['PROFILE_LOGIN'],'after':after}); r=u['repositories']
  for repo in r['nodes']:
   stars+=repo['stargazerCount']
   for e in repo['languages']['edges']: langs[e['node']['name']]+=e['size']
  if not r['pageInfo']['hasNextPage']:break
  after=r['pageInfo']['endCursor']
 render(u['contributionsCollection'],stars,langs)
if __name__=='__main__':main()
