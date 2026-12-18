"""Generate GitHub profile analytics from GitHub GraphQL or an explicit offline snapshot."""
from __future__ import annotations
import argparse, collections, datetime as dt, html, json, os, pathlib, urllib.request
from design import THEMES, svg

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'generated'
Q='''query($login:String!,$after:String,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}
    repositories(first:100,after:$after,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
      pageInfo{hasNextPage endCursor} nodes{stargazerCount languages(first:100){edges{size node{name}}}}
    }
  }
}'''


def graphql(query,variables):
    token=os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('Set GH_TOKEN or use --snapshot <file>.')
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':variables}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'profile-analytics'})
    with urllib.request.urlopen(req,timeout=45) as res:
        body=json.load(res)
    if body.get('errors') or not (body.get('data') or {}).get('user'):
        raise RuntimeError(f'GitHub GraphQL did not return a user: {body.get("errors", "unknown error")}')
    return body['data']['user']


def fetch():
    login=os.environ.get('PROFILE_LOGIN','UnnamedRachel')
    now=dt.datetime.now(dt.timezone.utc)
    today=now.date(); first=today-dt.timedelta(days=364)
    first_time=dt.datetime.combine(first,dt.time.min,dt.timezone.utc)
    after=None; repos=stars=0; langs=collections.Counter(); counts={}
    while True:
        user=graphql(Q,{'login':login,'after':after,'from':first_time.isoformat(),'to':now.isoformat()})
        if after is None:
            counts={d['date']:d['contributionCount'] for w in user['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
        r=user['repositories']
        for repo in r['nodes']:
            repos+=1; stars+=repo['stargazerCount']
            for e in repo['languages']['edges']: langs[e['node']['name']]+=e['size']
        if not r['pageInfo']['hasNextPage']: break
        next_cursor=r['pageInfo']['endCursor']
        if not next_cursor or next_cursor==after: raise RuntimeError('Invalid pagination cursor')
        after=next_cursor
    return {'as_of':today.isoformat(),'counts':counts,'repos':repos,'stars':stars,'languages':dict(langs)}


def text(x,y,value,size,color,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(str(value))}</text>'


def rect(x,y,w,h,fill,rx=0,stroke=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>'


def base(w,h,c,title):
    return f'<title>{html.escape(title)}</title>'+rect(1,1,w-2,h-2,c['panel'],13,c['border'])


def calculate(data):
    today=dt.date.fromisoformat(data['as_of']); first=today-dt.timedelta(days=364)
    counts={dt.date.fromisoformat(d):max(0,int(n)) for d,n in data['counts'].items()}
    days=[(first+dt.timedelta(days=i),counts.get(first+dt.timedelta(days=i),0)) for i in range(365)]
    run=best=0
    for _,n in days:
        run=run+1 if n else 0; best=max(run,best)
    end=today if counts.get(today,0) else today-dt.timedelta(days=1)
    current=0
    while end>=first and counts.get(end,0):
        current+=1; end-=dt.timedelta(days=1)
    return days,sum(n for _,n in days),current,best


def overview(c,data,stats,ru=False):
    days,total,current,best=stats; y=66
    b=base(820,170,c,'Profile analytics')
    b+=text(22,31,'Обзор вкладов' if ru else 'Contribution overview',19,c['text'],700)
    b+=text(798,31,'365 дней · UTC' if ru else '365 days · UTC',13,c['muted'],400,'end')
    metrics=[('Вклады',total),('Текущая серия',f'{current} д'),('Лучшая серия',f'{best} д'),('Публ. без форков',data['repos'])] if ru else [('Contributions',total),('Current streak',f'{current} d'),('Longest streak',f'{best} d'),('Public non-forks',data['repos'])]
    for i,(label,n) in enumerate(metrics):
        x=24+199*i
        if i: b+=rect(x-13,55,1,77,c['border'])
        b+=text(x,y+20,n,32,c['accent'],700)+text(x,y+45,label,14,c['text'],600)
    b+=text(24,151,(f'Обновлено {data["as_of"]} UTC · звёзды публичных репозиториев: {data["stars"]}' if ru else f'Updated {data["as_of"]} UTC · {data["stars"]} public repository stars'),12,c['muted'])
    return svg(820,170,b)


def activity(c,data,stats,ru=False):
    recent=stats[0][-30:]; peak=max(n for _,n in recent); scale=max(1,peak)
    b=base(820,207,c,'Daily contribution activity for the last 30 days')
    b+=text(22,31,'Активность · 30 дней' if ru else 'Activity · last 30 days',19,c['text'],700)
    b+=text(797,31,(f'Вкладов: {sum(n for _,n in recent)} · пик: {peak}' if ru else f'{sum(n for _,n in recent)} contributions · peak {peak}'),13,c['muted'],400,'end')
    y_base=161; top=58
    for frac in [0,.5,1]:
        y=y_base-(y_base-top)*frac
        b+=f'<path d="M42 {y:.1f}H797" stroke="{c["border"]}" stroke-dasharray="3 4" fill="none"/>'
    for i,(d,n) in enumerate(recent):
        x=44+i*25.1; h=(y_base-top)*n/scale if n else 0
        b+=rect(round(x,1),round(y_base-max(h,2),1),16,round(max(h,2),1),c['accent'] if n else c['quiet'],3)
    for i in [0,7,14,21,29]:
        d=recent[i][0]; x=44+i*25.1+8
        b+=text(round(x,1),185,d.strftime('%d.%m') if ru else d.strftime('%b %d'),12,c['muted'],400,'middle')
    return svg(820,207,b)


def languages(c,data,ru=False):
    positive={name:int(n) for name,n in data['languages'].items() if int(n)>0}
    total=sum(positive.values()); top=sorted(positive.items(),key=lambda z:(-z[1],z[0]))
    groups=top[:5]+([('Другие' if ru else 'Other',sum(n for _,n in top[5:]))] if len(top)>5 else [])
    h=109+((len(groups)+1)//2)*25 if groups else 116
    b=base(820,h,c,'Language distribution in public non-fork repositories')
    b+=text(22,31,'Языки репозиториев' if ru else 'Repository languages',19,c['text'],700)
    b+=text(798,31,'Байты кода · публичные без форков' if ru else 'Source-code bytes · public non-forks',13,c['muted'],400,'end')
    colors=[c['accent'],c['secondary'],'#AC92D3','#E0A365','#E6819D','#8FA6AC']
    if not groups:
        b+=text(22,78,'Данные о языках пока недоступны.' if ru else 'No public language data is available yet.',15,c['muted'])
    else:
        x=22
        for i,(lang,n) in enumerate(groups):
            w=776*n/total
            b+=rect(round(x,3),48,round(w,3),12,colors[i],0);x+=w
            x_label=23+390*(i%2); y_label=91+25*(i//2)
            b+=rect(x_label,y_label-11,10,10,colors[i],2)
            b+=text(x_label+18,y_label,lang if len(lang)<=31 else lang[:28]+'…',14,c['text'],600)
            b+=text(x_label+340,y_label,f'{n/total:.1%}',14,c['muted'],400,'end')
    return svg(820,h,b)


def render(data):
    stats=calculate(data); OUT.mkdir(exist_ok=True)
    files={}
    for theme,c in THEMES.items():
        for ru in (False,True):
            suffix=('ru-' if ru else '')+theme
            files[f'overview-{suffix}.svg']=overview(c,data,stats,ru)
            files[f'activity-{suffix}.svg']=activity(c,data,stats,ru)
            files[f'languages-{suffix}.svg']=languages(c,data,ru)
    # Render before replacing files so API/render failures never overwrite the existing dashboard.
    for name,contents in files.items():
        tmp=OUT/(name+'.tmp'); tmp.write_text(contents,encoding='utf-8'); tmp.replace(OUT/name)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=pathlib.Path,help='Read verified snapshot JSON instead of GitHub GraphQL.')
    args=parser.parse_args()
    data=json.loads(args.snapshot.read_text(encoding='utf-8')) if args.snapshot else fetch()
    render(data)
    print('Generated twelve bilingual, theme-aware analytics SVGs for', data['as_of'])

if __name__=='__main__':main()
