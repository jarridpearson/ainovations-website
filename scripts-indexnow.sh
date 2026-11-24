#!/bin/sh
# Ping IndexNow with every URL in sitemap.xml. Run after a production deploy.
# Key file must be live at https://ainovations.net/<key>.txt
KEY=b421dc84e88fc165bdae2477ace8b42f
python3 - "$KEY" <<'PY'
import sys,re,json,urllib.request,io
key=sys.argv[1]
urls=re.findall(r'<loc>(.*?)</loc>', io.open('sitemap.xml',encoding='utf-8').read())
payload={"host":"ainovations.net","key":key,
         "keyLocation":f"https://ainovations.net/{key}.txt","urlList":urls}
req=urllib.request.Request("https://api.indexnow.org/indexnow",
    data=json.dumps(payload).encode(),
    headers={"Content-Type":"application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req,timeout=30) as r:
        print("IndexNow:",r.status,"submitted",len(urls),"urls")
except urllib.error.HTTPError as e:
    print("IndexNow HTTP",e.code,e.read().decode()[:200])
PY
