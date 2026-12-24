"""Run python3 refresh.py from the profile repository. No third-party dependencies."""
import collections,datetime,html,json,os,random,re,urllib.request
from pathlib import Path
out=Path(__file__).parent/'assets'
def fetch(path):
    if path.startswith('https://github.com/'):
        return urllib.request.urlopen(path,timeout=30)
    headers={'User-Agent':'Noman050-profile'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    return urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+path,headers=headers),timeout=30)
def collect():
    repos=json.load(fetch('users/Noman050/repos?type=owner&per_page=100'))
    if len(repos)>=100: raise ValueError('Add pagination before refreshing')
    counts={}
    for repo in repos:
        if repo['fork']: continue
        result=fetch('repos/Noman050/'+repo['name']+'/commits?author=Noman050&per_page=1')
        last=re.search(r'[?&]page=(\d+)>; rel="last"',result.headers.get('Link',''))
        counts[repo['name']]=int(last[1]) if last else len(json.load(result))
    cal=fetch('https://github.com/users/Noman050/contributions').read().decode()
    return repos,counts,cal
mint='#5ff4d1'
blue='#8cbaff'
pink='#efa3ff'
def text(x,y,value,size=15,color='#f4f6ff',weight=500):
    return f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-weight="{weight}" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>'
def card(name,title,content,h=194):
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="360" height="{h}" viewBox="0 0 360 {h}">
    <title>{title}</title><style>@media(prefers-reduced-motion:no-preference){{.bar{{animation:fill 1.4s ease-out both;transform-box:fill-box;transform-origin:left}}@keyframes fill{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}}}</style>
    <rect width="360" height="{h}" rx="15" fill="#101932"/>
    <path d="M22 46H338" stroke="#334265"/>
    {text(21,31,title,16,mint,700)}
    <circle cx="312" cy="25" r="3" fill="{blue}"/><circle cx="324" cy="25" r="3" fill="{pink}"/><circle cx="336" cy="25" r="3" fill="{mint}"/>
    {content}</svg>"""
    (out/(name+'.svg')).write_text(svg,encoding='utf8')
def draw(repos,counts,cal):
    own=[r for r in repos if not r['fork']]
    assert len(own)==len(counts)
    langs=collections.Counter(r['language'] for r in own if r['language'])
    dates=re.findall(r'data-date="([0-9-]+)"[^>]*data-level="(\d)"',cal)
    if len(dates)<360: raise ValueError('Incomplete contribution calendar')
    day=datetime.date.fromisoformat
    end=max(day(d) for d,l in dates)
    active={day(d) for d,l in dates if int(l)}
    def streak(d):
        n=0
        while d in active:
            n+=1
            d-=datetime.timedelta(days=1)
        return n
    total=int(re.search(r'([\d,]+)\s+contributions?\s+in the last year',cal)[1].replace(',',''))
    def rows(labels):
        return ''.join(text(22,76+i*32,k)+text(280,76+i*32,v,17,blue,700) for i,(k,v) in enumerate(labels))
    card('stats','Public GitHub activity',rows([('Repositories',len(repos)),('Stars on original projects',sum(r['stargazers_count'] for r in own)),('Authored commits¹',sum(counts.values())),('Contributions · past year',total)]))
    card('streak','Contribution streaks',rows([('Current streak in days',streak(end)),('Best streak in the past year',max(map(streak,active),default=0)),('Active days in the past year',len(active))])+text(22,173,'Through '+end.isoformat(),14,mint))
    def bars(items):
        return ''.join(text(22,70+i*44,label[:32],14)+text(306,70+i*44,n,15,mint,700)+f'<rect class="bar" x="22" y="{80+i*44}" width="{315*n/max(1,items[0][1]):.2f}" height="6" rx="3" fill="{color}"/>' for i,((label,n),color) in enumerate(zip(items,[mint,blue,pink])))
    card('langs','Top languages · repo count',bars(langs.most_common(3)))
    card('repos','Top repositories · commits¹',bars(sorted(counts.items(),key=lambda p:-p[1])[:3]))
    badges=''
    for i,(k,n,c) in enumerate([('Original repos',len(own),mint),('Languages',len(langs),blue),('Commits¹',sum(counts.values()),pink)]):
        x=68+i*112
        badges+=f'<g transform="translate({x} 94)"><path d="M-21 15L-29 54L0 40L29 54L21 15" fill="{c}" opacity=".36"/><path d="M0 -36L31 -18V18L0 36L-31 18V-18Z" stroke="{c}" stroke-width="2" fill="#142644"/><g text-anchor="middle">{text(0,7,n,21,c,700)}{text(0,76,k,13)}</g></g>'
    card('trophies','Profile trophies · milestones',badges)
    quote=random.choice([('A good interface answers the next','question before anyone has to ask.'),('Every bug worth fixing deserves','a test that remembers it.'),('A useful log tells the next developer','where to start looking.')])
    card('quote','Developer note',text(22,95,'“'+quote[0],17)+text(22,122,quote[1]+'”',17)+text(22,169,'Random pick at refresh',13,blue))
if __name__=='__main__': draw(*collect())
