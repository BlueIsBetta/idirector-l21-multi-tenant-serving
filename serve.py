"""Multi-tenant serving: hashed API keys, tenant isolation, exact
quotas/rate limits, health/logs/metrics, p95 budget, audit hash chain.
Pure Python, no network: handle() is the transport-independent core."""
import json
import time

from auth import TenantAuth
from observability import AuditLog, Metrics
from quotas import QuotaManager


class MultiTenantService:
    def __init__(self, quota_limit=100, rate_limit=10, p95_budget_ms=50):
        self.auth = TenantAuth()
        self.quotas = QuotaManager(quota_limit=quota_limit, rate_limit=rate_limit)
        self.metrics = Metrics(p95_budget_ms=p95_budget_ms)
        self.audit = AuditLog()
        self.items = {}  # tenant_id -> {item_id: item}; never shared across tenants
        self._seq = 0

    def register_tenant(self, tenant_id, api_key=None):
        self.items.setdefault(tenant_id, {})
        return self.auth.register(tenant_id, api_key)

    def handle(self, method, path, api_key=None, body=None, now=0):
        started = time.perf_counter()
        status, payload, tenant_id = self._dispatch(method, path, api_key, body or {}, now)
        latency_ms = (time.perf_counter() - started) * 1000.0
        self.metrics.record(tenant_id or "anonymous", status, latency_ms)
        self.audit.append(tenant_id or "anonymous", method + " " + path, status)
        return status, payload

    def _dispatch(self, method, path, api_key, body, now):
        if method == "GET" and path == "/health":
            return 200, {"status": "ok", "tenants": len(self.auth.tenants)}, None
        tenant_id = self.auth.authenticate(api_key)
        if tenant_id is None:
            return 401, {"error": "unauthorized"}, None
        allowed, reason = self.quotas.check(tenant_id, now=now)
        if not allowed:
            return 429, {"error": reason, "usage": self.quotas.usage(tenant_id)}, tenant_id
        store = self.items.setdefault(tenant_id, {})
        if method == "POST" and path == "/items":
            self._seq += 1
            item = {"id": "item-" + str(self._seq), "owner": tenant_id,
                    "name": str(body.get("name", ""))}
            store[item["id"]] = item
            return 201, item, tenant_id
        if method == "GET" and path == "/items":
            return 200, {"items": sorted(store.values(), key=lambda i: i["id"])}, tenant_id
        if method == "GET" and path.startswith("/items/"):
            item = store.get(path[len("/items/"):])
            if item is None:  # other tenants' items are invisible: 404, not 403
                return 404, {"error": "not_found"}, tenant_id
            return 200, item, tenant_id
        if method == "GET" and path == "/metrics":
            return 200, {"metrics": self.metrics.snapshot(tenant_id),
                         "usage": self.quotas.usage(tenant_id),
                         "audit_verified": self.audit.verify()}, tenant_id
        return 404, {"error": "not_found"}, tenant_id


def demo():
    svc = MultiTenantService(quota_limit=5, rate_limit=3)
    key_a = svc.register_tenant("tenant-a", "demo-key-a")
    key_b = svc.register_tenant("tenant-b", "demo-key-b")
    _, item = svc.handle("POST", "/items", key_a, {"name": "alpha"}, now=0)
    cross_status, _ = svc.handle("GET", "/items/" + item["id"], key_b, now=0)
    _, listing_b = svc.handle("GET", "/items", key_b, now=0)
    health_status, health = svc.handle("GET", "/health")
    snap = svc.metrics.snapshot()
    return {"tenants": 2, "isolation": cross_status == 404 and listing_b["items"] == [],
            "health": health["status"] if health_status == 200 else "down",
            "p95_ms": snap["p95_ms"], "p95_budget_ms": snap["p95_budget_ms"],
            "p95_within_budget": snap["p95_within_budget"],
            "audit_verified": svc.audit.verify(),
            "audit_entries": len(svc.audit.entries), "network": "none"}


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))
