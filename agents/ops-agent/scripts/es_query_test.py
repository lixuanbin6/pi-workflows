#!/usr/bin/env python3
"""测试环境日志查询（develop.meiguanjia.net Kibana bsearch）。
Usage: es_query_test.py [--from 15m] [--level ERROR] [--service SVC] [--msg kw] [--trace ID] [-n 20]
索引固定 .ds-logs-spring-apps-*（60 个服务靠 message.service 区分，字段结构与生产同构）。
凭据：KIBANA_USER/KIBANA_PASS 环境变量（默认 elastic/123456，见 server_test.py 同源）。
"""
import argparse, json, os, re, sys, urllib.request, urllib.error, ssl

BASE = os.environ.get("KIBANA_BASE", "https://develop.meiguanjia.net/kibana")
USER = os.environ.get("KIBANA_USER", "elastic")
PASS = os.environ.get("KIBANA_PASS", "123456")
APP_INDEX = ".ds-logs-spring-apps-*"

p = argparse.ArgumentParser()
p.add_argument("--from", dest="frm", default="15m")
p.add_argument("--level")
p.add_argument("--service")   # message.service.keyword
p.add_argument("--msg")       # message free-text
p.add_argument("--trace")     # message.traceId
p.add_argument("-n", type=int, default=20)
a = p.parse_args()

must = [{"range": {"@timestamp": {"gte": f"now-{a.frm}"}}}]
if a.level: must.append({"match": {"message.level": a.level}})
if a.service: must.append({"match": {"message.service.keyword": a.service}})
if a.msg: must.append({"query_string": {"query": a.msg, "fields": ["message*"]}})
if a.trace: must.append({"match": {"message.traceId": a.trace}})
dsl = {"size": a.n, "sort": [{"@timestamp": "desc"}],
       "query": {"bool": {"must": must}},
       "_source": ["@timestamp", "message.*"]}

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
SID = None

def req(path, body=None, sid=None):
    h = {"Content-Type": "application/json", "kbn-xsrf": "true", "elastic-api-version": "1"}
    if sid: h["Cookie"] = f"sid={sid}"
    r = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None, headers=h)
    return urllib.request.urlopen(r, timeout=30, context=CTX)

def login():
    body = {"providerType": "basic", "providerName": "basic", "currentURL": "/kibana/",
            "params": {"username": USER, "password": PASS}}
    with req("/internal/security/login", body) as r:
        sc = r.headers.get("Set-Cookie", "")
    m = re.search(r"sid=([^;]+)", sc)
    if not m: sys.exit("Kibana login failed: no sid cookie")
    return m.group(1)

def bsearch(body):
    global SID
    for attempt in (0, 1):  # sid 过期重登一次
        if not SID: SID = login()
        try:
            with req("/internal/bsearch", body, SID) as r:
                res = json.loads(r.read())["result"]  # 单 batch 返回 {id, result}
        except urllib.error.HTTPError as e:
            if e.code in (401, 403) and attempt == 0: SID = None; continue
            raise
        if res.get("isPartial"): sys.exit("async search 30s 未完成，缩小时间范围。async_id=" + str(res.get("id")))
        return res.get("rawResponse", {})
    sys.exit("bsearch failed after re-login")

data = bsearch({"batch": [{"request": {"params": {"index": APP_INDEX, "wait_for_completion_timeout": "30s", "body": dsl}}}]})
hits = data.get("hits", {}).get("hits", [])
for h in hits:
    m = h["_source"].get("message", {})
    line = {"ts": h["_source"].get("@timestamp", "")[:19], "lvl": m.get("level", ""), "svc": m.get("service", ""),
            "cls": m.get("class", ""), "trace": str(m.get("traceId", ""))[:16]}
    print(json.dumps(line, ensure_ascii=False))
    st = m.get("stackTrace") or ""
    if st: print("  " + st.split("\n")[0][:160])
    msg = m.get("message", "")
    if isinstance(msg, str) and m.get("level") == "ERROR": print("  " + msg[:160])
print(f"-- {len(hits)} hits", file=sys.stderr)
