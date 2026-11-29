import urllib.request, urllib.parse, xml.etree.ElementTree as ET, json, datetime, email.utils, re
from pathlib import Path
now=datetime.datetime.now(datetime.timezone.utc)
queries=['Baltimore Orioles baseball','Baltimore Orioles trades free agency','Baltimore Orioles prospects','Baltimore Orioles site:masnsports.com','Baltimore Orioles site:mlb.com','Baltimore Orioles site:camdenchat.com','Baltimore Orioles site:mlbtraderumors.com']
items={}; errors=[]
for q in queries:
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:7d','hl':'en-US','gl':'US','ceid':'US:en'})
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=25) as r: root=ET.fromstring(r.read())
  for x in root.findall('./channel/item'):
   title=x.findtext('title',''); source=x.findtext('source','Unknown'); link=x.findtext('link','')
   if title.endswith(' - '+source): title=title[:-len(source)-3]
   if not link.startswith('https://') or not title: continue
   try: date=email.utils.parsedate_to_datetime(x.findtext('pubDate')).isoformat()
   except Exception: date=None
   key=re.sub(r'[^a-z0-9]','',title.lower())
   items[key]={'title':title,'source':source,'url':link,'date':date}
 except Exception as e: errors.append(q+': '+str(e))
p=Path('news.json')
if p.exists():
 try:
  for x in json.loads(p.read_text())['items']:
   if x.get('date') and datetime.datetime.fromisoformat(x['date'])>now-datetime.timedelta(days=7):
    items.setdefault(re.sub(r'[^a-z0-9]','',x['title'].lower()),x)
 except Exception: pass
if len(errors)==len(queries): raise SystemExit('All feeds failed; preserving existing data')
p.write_text(json.dumps({'updated':now.isoformat(),'items':sorted(items.values(),key=lambda x:x['date'] or '',reverse=True)[:150],'errors':errors},ensure_ascii=False))
