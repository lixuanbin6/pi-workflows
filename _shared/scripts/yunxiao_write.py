#!/usr/bin/env python3
"""Create an HLK Yunxiao task tree only when --apply is explicit."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import NoReturn
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ORG_ID = os.environ.get("PI_YUNXIAO_ORG", "")
SPACE_ID = os.environ.get("PI_YUNXIAO_SPACE", "")
TASK_TYPE_ID = os.environ.get("PI_YUNXIAO_TASK_TYPE", "")
TASK_KIND_FIELD = "e9fba0c0f74301ff43352b1ce5"
MEDIUM_PRIORITY = "0153d2b926b781207ce1ffb0b8"
BASE_URL = os.environ.get("YUNXIAO_ENDPOINT", "https://openapi-rdc.aliyuncs.com/oapi/v1").rstrip("/")
TOKEN = os.environ.get("YUNXIAO_TOKEN", "").strip()
def fail(message: str, *, code: int = 2) -> NoReturn:
    print(json.dumps({"ok": False, "error": message}, ensure_ascii=False), file=sys.stderr)
    raise SystemExit(code)


def api(method: str, path: str, body: object | None = None) -> object:
    if not TOKEN:
        fail("YUNXIAO_TOKEN is not configured; run through /Users/lixb/.local/bin/pi")
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode()
    headers = {"Accept": "application/json", "x-yunxiao-token": TOKEN}
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = Request(urljoin(f"{BASE_URL}/", path.lstrip("/")), data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=45) as response:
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


def search_subject(subject: str) -> list[dict[str, object]]:
    condition = json.dumps(
        {"conditionGroups": [[{
            "className": "string",
            "fieldIdentifier": "subject",
            "format": "input",
            "operator": "CONTAINS",
            "toValue": None,
            "value": [subject],
        }]]},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    result = api("POST", f"/projex/organizations/{ORG_ID}/workitems:search", {
        "category": "Task",
        "spaceId": SPACE_ID,
        "spaceType": "Project",
        "conditions": condition,
        "orderBy": "gmtCreate",
        "sort": "desc",
        "page": 1,
        "perPage": 20,
    })
    if not isinstance(result, list):
        return []
    return [item for item in result if isinstance(item, dict)]


def validate_plan(plan: object) -> dict[str, object]:
    if not isinstance(plan, dict):
        fail("plan must be a JSON object")
    parent = plan.get("parent")
    children = plan.get("children")
    for name, value in (("parent", parent), ("children", children)):
        if name == "parent" and not isinstance(value, dict):
            fail("plan.parent must be an object")
        if name == "children" and (not isinstance(value, list) or not value):
            fail("plan.children must be a non-empty array")
    assert isinstance(parent, dict)
    assert isinstance(children, list)
    required_parent = {"subject", "assignedTo", "description"}
    if not required_parent.issubset(parent):
        fail(f"plan.parent requires: {', '.join(sorted(required_parent - parent.keys()))}")
    for index, child in enumerate(children):
        if not isinstance(child, dict) or not {"subject", "assignedTo", "description"}.issubset(child):
            fail(f"plan.children[{index}] requires subject, assignedTo, description")
    return plan


def task_payload(item: dict[str, object], parent_id: str | None = None) -> dict[str, object]:
    custom = dict(item.get("customFieldValues") or {})
    custom.setdefault(TASK_KIND_FIELD, item.get("taskType", "开发任务"))
    custom.setdefault("priority", item.get("priority", MEDIUM_PRIORITY))
    payload: dict[str, object] = {
        "assignedTo": item["assignedTo"],
        "spaceId": SPACE_ID,
        "subject": item["subject"],
        "workitemTypeId": TASK_TYPE_ID,
        "customFieldValues": custom,
        "description": item["description"],
        "formatType": "MARKDOWN",
    }
    if parent_id:
        payload["parentId"] = parent_id
    if item.get("sprint"):
        payload["sprint"] = item["sprint"]
    return payload


def relation_exists(work_item_id: str, target_id: str) -> bool:
    result = api("GET", f"/projex/organizations/{ORG_ID}/workitems/{work_item_id}/relationRecords?relationType=ASSOCIATED")
    if not isinstance(result, list):
        return False
    return any(isinstance(item, dict) and item.get("workitemId") == target_id for item in result)


def create_tree(plan: dict[str, object]) -> dict[str, object]:
    parent = plan["parent"]
    children = plan["children"]
    assert isinstance(parent, dict) and isinstance(children, list)
    candidates: list[dict[str, object]] = []
    for item in [parent, *children]:
        assert isinstance(item, dict)
        candidates.extend(search_subject(str(item["subject"])))
    if candidates:
        return {
            "ok": False,
            "error": "DUPLICATE_CANDIDATE",
            "message": "Existing Task title candidates found; no work item was created.",
            "candidates": [
                {"id": item.get("id"), "serialNumber": item.get("serialNumber"), "subject": item.get("subject"), "status": item.get("status")}
                for item in candidates
            ],
        }

    requirement_id = plan.get("requirementId")
    created_parent = api("POST", f"/projex/organizations/{ORG_ID}/workitems", task_payload(parent))
    if not isinstance(created_parent, dict) or not created_parent.get("id"):
        fail("Yunxiao parent task response did not contain an id")
    parent_id = str(created_parent["id"])
    created_children = []
    for child in children:
        assert isinstance(child, dict)
        created = api("POST", f"/projex/organizations/{ORG_ID}/workitems", task_payload(child, parent_id))
        if not isinstance(created, dict) or not created.get("id"):
            fail(f"Child creation failed after parent {parent_id} was created")
        created_children.append(created)

    linked = False
    if isinstance(requirement_id, str) and requirement_id:
        if not relation_exists(requirement_id, parent_id):
            api("POST", f"/projex/organizations/{ORG_ID}/workitems/{requirement_id}/relationRecords", {
                "relationType": "ASSOCIATED",
                "workitemId": parent_id,
            })
        linked = True
    return {
        "ok": True,
        "parent": {"id": created_parent.get("id"), "serialNumber": created_parent.get("serialNumber"), "subject": created_parent.get("subject")},
        "children": [{"id": item.get("id"), "serialNumber": item.get("serialNumber"), "subject": item.get("subject")} for item in created_children],
        "requirementLinked": linked,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="perform Yunxiao writes; without it only validate the plan")
    parser.add_argument("--plan", required=True, help="JSON plan file")
    args = parser.parse_args()
    try:
        with open(args.plan, encoding="utf-8") as stream:
            plan = validate_plan(json.load(stream))
    except OSError as error:
        fail(f"cannot read plan: {error}")
    except json.JSONDecodeError as error:
        fail(f"invalid plan JSON: {error}")
    if not args.apply:
        print(json.dumps({"ok": True, "validated": True, "applyRequired": True}, ensure_ascii=False))
        return
    print(json.dumps(create_tree(plan), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
