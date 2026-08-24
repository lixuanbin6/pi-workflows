#!/usr/bin/env python3
"""Query ES logs. Usage: es_query.py <index-pattern> [--from 15m] [--level ERROR] [--merchant ID] [--path kw] [--msg kw] [-n 20]"""
import argparse, json, os, subprocess, sys

p = argparse.ArgumentParser()
p.add_argument("index")
p.add_argument("--from", dest="frm", default="15m")
p.add_argument("--level")
p.add_argument("--merchant")   # message.merchant_id
p.add_argument("--path")       # request_path keyword (nginx)
p.add_argument("--msg")        # message free-text
p.add_argument("-n", type=int, default=20)
a = p.parse_args()

must = [{"range": {"@timestamp": {"gte": f"now-{a.frm}"}}}]
if a.level: must.append({"match": {"message.level": a.level}})
if a.merchant: must.append({"match": {"message.merchant_id": a.merchant}})
if a.path: must.append({"wildcard": {"message.request": f"*{a.path}*"}})
if a.msg: must.append({"query_string": {"query": a.msg, "fields": ["message*"]}})

dsl = {"size": a.n, "sort": [{"@timestamp": "desc"}],
       "query": {"bool": {"must": must}},
       "_source": ["@timestamp", "message.*"]}

# ponytail: 两个入口——nginx 走 es2，spring 走 /es（见 log-routing skill）
base = os.environ['ES_URL']
if 'spring' in a.index: base = base.rstrip('2')  # /es2 → /es
url = f"{base}/{a.index}/_search"
cmd = ["curl", "-s", "-m", "30", "-k", "-H", "Content-Type: application/json", url, "-d", json.dumps(dsl)]
if os.environ.get("ES_USER"): cmd[1:1] = ["-u", f"{os.environ['ES_USER']}:{os.environ.get('ES_PASS','')}"]
r = subprocess.run(cmd, capture_output=True, text=True)
try: hits = json.loads(r.stdout)["hits"]["hits"]
except Exception: sys.exit(f"ES query failed: {r.stdout[:300]}")
for h in hits:
    s = h["_source"]; m = s.get("message", {})
    line = {"ts": s.get("@timestamp","")[:19], "lvl": m.get("level",""), "svc": m.get("service",""),
            "cls": m.get("class",""), "trace": m.get("traceId","")[:16],
            "req": str(m.get("request",""))[:70], "status": m.get("status",""), "rt": m.get("request_time","")}
    print(json.dumps(line, ensure_ascii=False))
    st = m.get("stackTrace") or ""
    if st: print("  " + st.split("\n")[0][:160])
    msg = m.get("message","")
    if isinstance(msg,str) and m.get("level")=="ERROR": print("  " + msg[:160])
print(f"-- {len(hits)} hits", file=sys.stderr)
