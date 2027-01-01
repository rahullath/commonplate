"""Boot check: start the app (`uvicorn app.main:app --port 8000`), then run this.

    python tests/smoke.py

Set TEST_PORT and ADMIN_TOKEN if you changed them.
"""
import os
import sys
from datetime import datetime, timedelta, timezone

import httpx

PORT = os.environ.get("TEST_PORT", "8000")
BASE = f"http://127.0.0.1:{PORT}"
TOKEN = os.environ.get("ADMIN_TOKEN", "change-me")

PAGES = ["/", "/menu", "/about", "/how-to-order", "/delivery", "/privacy-policy",
         "/refund-cancellation-policy", "/updates", "/category", "/track", "/admin", "/kitchen"]


def check(name, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {name}  {detail}")
    if not cond:
        sys.exit(1)


def main():
    print("smoke test")
    with httpx.Client(base_url=BASE, timeout=10) as c:
        for path in PAGES:
            r = c.get(path)
            check(f"GET {path}", r.status_code == 200, r.status_code)

        data = c.get("/api/menu").json()
        ids = [it["id"] for g in data["groups"] for it in g["items"]]
        check("menu has items", len(ids) > 0, len(ids))

        r = c.get(f"/menu/{ids[0]}")
        check("item page renders", r.status_code == 200, r.status_code)

        r = c.post("/api/admin/availability", json={"available_ids": ids, "unavailable_ids": []})
        check("admin without token rejected", r.status_code == 401, r.status_code)
        r = c.post("/api/admin/availability", json={"available_ids": ids[1:], "unavailable_ids": ids[:1]},
                   headers={"X-Admin-Token": TOKEN})
        check("admin with token accepted", r.status_code == 200, r.status_code)
        flags = {it["id"]: it["available"] for g in c.get("/api/menu").json()["groups"] for it in g["items"]}
        check("availability reflected", not flags[ids[0]])
        c.post("/api/admin/availability", json={"available_ids": ids, "unavailable_ids": []},
               headers={"X-Admin-Token": TOKEN})

        # an order for tomorrow's lunch, so the time of day doesn't matter
        ist = timezone(timedelta(hours=5, minutes=30))
        lunch = (datetime.now(ist) + timedelta(days=1)).replace(hour=13, minute=0, second=0, microsecond=0)
        dish = max((it for g in data["groups"] for it in g["items"]), key=lambda it: it["price"])
        r = c.post("/api/orders", json={
            "name": "Test", "phone": "9876543210", "order_type": "delivery", "km": 2,
            "address": "10 Market Road", "payment_method": "cod", "scheduled_at": lunch.isoformat(),
            "items": [{"item_id": dish["id"], "qty": 5}]})
        check("order created", r.status_code == 200, r.text[:200])
        oid, ref = r.json()["order_id"], r.json()["tracking_token"]
        check("order opens by token", c.get(f"/api/orders/{ref}").json()["status"] == "new")
        check("order list needs admin token", c.get("/api/orders").status_code == 401)
        r = c.get("/api/orders", headers={"X-Admin-Token": TOKEN})
        check("order list has the order", any(o["id"] == oid for o in r.json()["orders"]))

        # customer details need the order's own token, a signed link or the admin token
        new_addr = {"address": "12 Market Road, Old Town"}
        check("order number is not enough", c.get(f"/api/orders/{oid}").status_code == 404)
        check("order number can't change the address", c.post(f"/api/orders/{oid}/address", json=new_addr).status_code == 404)
        check("order number can't follow the rider", c.get(f"/api/orders/{oid}/track").status_code == 404)
        r = c.get(f"/track/{oid}")
        check("order number goes to the track page", r.status_code == 302 and r.headers["location"] == "/track")
        check("token opens the track page", c.get(f"/track/{ref}").status_code == 200)
        check("token can change the address", c.post(f"/api/orders/{ref}/address", json=new_addr).status_code == 200)
        known, unknown = c.get("/api/customer/9876543210"), c.get("/api/customer/9000000000")
        check("phone number alone reveals nothing", known.json() == unknown.json() and not known.json()["exists"])
        check("made-up link token reveals nothing",
              not c.get("/api/customer/9876543210", params={"wa": "919876543210.1.0123456789abcdef"}).json()["exists"])
        check("no order lookup by phone", c.post("/api/orders/lookup", json={"phone": "9876543210"}).status_code in (404, 405))
        check("QR scans need admin token", c.get("/api/admin/qr-scans").status_code == 401)
        check("QR scans open with it", c.get("/api/admin/qr-scans", headers={"X-Admin-Token": TOKEN}).status_code == 200)
        check("unsigned rider update refused", c.post("/webhook/borzo", json={"event_type": "none"}).status_code == 403)
        check("store status without token refused", c.get("/webhook/petpooja/store-status").status_code == 403)
    print("all passed")


if __name__ == "__main__":
    main()
