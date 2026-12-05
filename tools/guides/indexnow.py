#!/usr/bin/env python3
"""Tells IndexNow (Bing, Yandex, Seznam, Naver...) that these URLs are new or changed.
Run: python3 tools/guides/indexnow.py https://squish.vitacazap.com/guides/x/ [...]"""
import json, sys, urllib.request
KEY = 'bdb3743ed31d43259fc7795fde70a5d7'
urls = sys.argv[1:] or sys.exit('give URLs')
body = json.dumps({'host': 'squish.vitacazap.com', 'key': KEY, 'keyLocation': f'https://squish.vitacazap.com/{KEY}.txt', 'urlList': urls}).encode()
for ep in ('https://api.indexnow.org/indexnow', 'https://www.bing.com/indexnow'):
    req = urllib.request.Request(ep, data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
    try: print(ep, urllib.request.urlopen(req, timeout=30).status)
    except urllib.error.HTTPError as e: print(ep, e.code, e.read()[:200])
    except Exception as e: print(ep, 'failed', e)
