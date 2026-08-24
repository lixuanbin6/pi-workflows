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
if a.path: must.append({"wildcard": {"request_path": f"*{a.path}*"}})
if a.msg: must.append({"query_string": {"query": a.msg, "fields": ["message*"]}})

dsl = {"size": a.n, "sort": [{"@timestamp": "desc"}],
       "query": {"bool": {"must": must}},
       "_source": ["@timestamp", "message.level", "message.merchant_id", "request_path", "status", "message.thread", "message.logger", "message.stack_trace"]}

url = f"{os.environ['ES_URL']}/{a.index}/_search"
r = subprocess.run(["curl", "-s", "-m", "30", "-u", f"{os.environ['ES_USER']}:{os.environ['ES_PASS']}",
                    "-H", "Content-Type: application/json", url, "-d", json.dumps(dsl)],
                   capture_output=True, text=True)
try: hits = json.loads(r.stdout)["hits"]["hits"]
except Exception: sys.exit(f"ES query failed: {r.stdout[:300]}")
for h in hits:
    s = h["_source"]; m = s.get("message", {})
    line = {"ts": s.get("@timestamp","")[:19], "lvl": m.get("level",""), "mid": m.get("merchant_id",""),
            "path": s.get("request_path","")[:60], "status": s.get("status",""), "logger": m.get("logger","")[:80]}
    print(json.dumps(line, ensure_ascii=False))
    st = m.get("stack_trace") or ""
    if st: print("  " + st.split("\n")[0][:160])
print(f"-- {len(hits)} hits", file=sys.stderr)
