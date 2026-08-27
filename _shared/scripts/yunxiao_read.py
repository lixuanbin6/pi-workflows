#!/usr/bin/env python3
"""Read-only Yunxiao lookup for Pi workflows."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import NoReturn
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ORG_ID = os.environ.get("PI_YUNXIAO_ORG", "")
# scopes 完全由 launcher 注入: PI_YUNXIAO_SCOPES="scope名:前缀:spaceId,..."
# e.g. "hlk:HLKCRM-:<id>,after-sales:SHGDFK-:<id>"
def _load_scopes():
    out = {}
    for part in os.environ.get("PI_YUNXIAO_SCOPES", "").split(","):
        part = part.strip()
        if not part:
            continue
        seg = part.split(":")
        if len(seg) == 3:
            name, prefix, sid = seg
            out[name] = {"prefix": prefix, "spaceId": sid}
    return out

SCOPES = _load_scopes()
BASE_URL = os.environ.get("YUNXIAO_ENDPOINT", "https://openapi-rdc.aliyuncs.com/oapi/v1").rstrip("/")
TOKEN = os.environ.get("YUNXIAO_TOKEN", "").strip()
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
PASSWORD_RE = re.compile(r"((?:账号密码|密码|password)\s*[:：=]\s*)[^\s,，;；<]+", re.I)
SECRET_KEY_RE = re.compile(r"(api[_-]?key|access[_-]?key|secret|token|password)\s*([:=])\s*([^,\s}]+)", re.I)


def fail(message: str) -> "NoReturn":
    print(json.dumps({"ok": False, "error": message}, ensure_ascii=False), file=sys.stderr)
    raise SystemExit(2)


def redact(value: object) -> object:
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if re.search(r"(?i)(password|passwd|token|secret|api[_-]?key|access[_-]?key)", str(key)):
                result[key] = "<REDACTED>"
            else:
                result[key] = redact(item)
        return result
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        value = PHONE_RE.sub("<PHONE_REDACTED>", value)
        value = PASSWORD_RE.sub(r"\1<REDACTED>", value)
        return SECRET_KEY_RE.sub(r"\1\2<REDACTED>", value)
    return value


def request(method: str, path: str, body: object | None = None) -> object:
    if not TOKEN:
        fail("YUNXIAO_TOKEN is not configured; start Pi through /Users/lixb/.local/bin/pi")
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode()
    headers = {"Accept": "application/json", "x-yunxiao-token": TOKEN}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = Request(urljoin(f"{BASE_URL}/", path.lstrip("/")), data=data, headers=headers, method=method)
    raw = ""
    try:
        with urlopen(req, timeout=45) as response:
            raw = response.read().decode(errors="replace")
    except HTTPError as error:
        detail = error.read().decode(errors="replace")[:500]
        fail(f"Yunxiao HTTP {error.code}: {detail}")
    except URLError as error:
        fail(f"Yunxiao network error: {error.reason}")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        fail("Yunxiao returned non-JSON response")


def space_names(scope: str, query: str) -> list[str]:
    if scope != "auto":
        return [scope]
    upper = query.upper()
    hit = [n for n, c in SCOPES.items() if c["prefix"] and upper.startswith(c["prefix"].upper())]
    return hit or list(SCOPES.keys())


def condition(query: str) -> str:
    is_serial = bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*-\d+", query.strip()))
    field = "serialNumber" if is_serial else "subject"
    return json.dumps(
        {
            "conditionGroups": [
                [
                    {
                        "className": "string",
                        "fieldIdentifier": field,
                        "format": "input",
                        "operator": "CONTAINS",
                        "toValue": None,
                        "value": [query],
                    }
                ]
            ]
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )


def search(query: str, scope: str, category: str, details: bool) -> object:
    result = []
    for name in space_names(scope, query):
        payload = {
            "category": category,
            "spaceId": SPACES[name],
            "spaceType": "Project",
            "conditions": condition(query),
            "orderBy": "gmtCreate",
            "sort": "desc",
            "page": 1,
            "perPage": 20,
        }
        items = request("POST", f"/projex/organizations/{ORG_ID}/workitems:search", payload)
        if not isinstance(items, list):
            continue
        for item in items:
            if details and isinstance(item, dict) and item.get("id"):
                item = request("GET", f"/projex/organizations/{ORG_ID}/workitems/{item['id']}")
            result.append({"scope": name, "item": redact(item)})
    return {"ok": True, "query": query, "matches": result}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    get_parser = sub.add_parser("get")
    get_parser.add_argument("work_item_id")
    search_parser = sub.add_parser("search")
    search_parser.add_argument("query")
    search_parser.add_argument("--scope", choices=["auto", *SPACES], default="auto")
    search_parser.add_argument("--category", default="Req")
    search_parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.command == "get":
        value = request("GET", f"/projex/organizations/{ORG_ID}/workitems/{args.work_item_id}")
    else:
        value = search(args.query, args.scope, args.category, args.details)
    print(json.dumps(redact(value), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
