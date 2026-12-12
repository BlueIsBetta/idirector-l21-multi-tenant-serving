"""L21 tests: hashed keys, isolation, exact quota/rate, observability,
p95 budget, audit hash chain. Run: python3 test_serve.py"""
from auth import hash_api_key
from observability import Metrics
from serve import MultiTenantService, demo


def main():
    svc = MultiTenantService(quota_limit=4, rate_limit=2)
    key_a = svc.register_tenant("tenant-a", "secret-key-a")
    key_b = svc.register_tenant("tenant-b", "secret-key-b")

    # Only hashes stored; raw keys nowhere in auth state.
    assert hash_api_key("secret-key-a") in svc.auth.key_hashes
    assert "secret-key-a" not in repr(svc.auth.key_hashes)
    assert svc.auth.authenticate("secret-key-a") == "tenant-a"
    assert svc.auth.authenticate("wrong-key") is None
    assert svc.handle("GET", "/items", "wrong-key")[0] == 401
    print("PASS hashed api keys only stored")

    # Isolation: B cannot read or list A's item (404, empty list).
    status, item = svc.handle("POST", "/items", key_a, {"name": "alpha"}, now=0)
    assert status == 201 and item["owner"] == "tenant-a"
    assert svc.handle("GET", "/items/" + item["id"], key_b, now=0)[0] == 404
    assert svc.handle("GET", "/items", key_b, now=0)[1]["items"] == []
    assert svc.handle("GET", "/items/" + item["id"], key_a, now=0)[0] == 200
    print("PASS tenant isolation exact")

    # Rate limit exact: 2 admitted in window, 3rd is 429; next window admits.
    rate = MultiTenantService(quota_limit=100, rate_limit=2)
    rk = rate.register_tenant("tenant-r", "rate-key")
    codes = [rate.handle("GET", "/items", rk, now=0)[0] for _ in range(3)]
    assert codes == [200, 200, 429], codes
    assert rate.handle("GET", "/items", rk, now=61)[0] == 200
    print("PASS rate limit exact window")

    # Quota exact: 4 admitted total, 5th is 429 quota; other tenant unaffected.
    quota = MultiTenantService(quota_limit=4, rate_limit=100)
    qk = quota.register_tenant("tenant-q", "quota-key")
    ok = quota.register_tenant("tenant-o", "other-key")
    codes = [quota.handle("GET", "/items", qk, now=0)[0] for _ in range(5)]
    assert codes == [200, 200, 200, 200, 429], codes
    status, payload = quota.handle("GET", "/items", qk, now=0)
    assert status == 429 and payload["error"] == "quota_exceeded"
    assert quota.handle("GET", "/items", ok, now=0)[0] == 200
    print("PASS quota exact per tenant")

    # Health, structured logs, tenant-scoped metrics.
    status, health = svc.handle("GET", "/health")
    assert status == 200 and health["status"] == "ok" and health["tenants"] == 2
    assert svc.audit.logs and all("tenant" in log and "status" in log
                                  for log in svc.audit.logs)
    status, payload = svc.handle("GET", "/metrics", key_a, now=61)
    assert status == 200 and payload["usage"]["tenant"] == "tenant-a"
    assert payload["metrics"]["requests"] >= 1
    print("PASS health logs metrics observability")

    # p95 exact math and within budget.
    m = Metrics(p95_budget_ms=50)
    for value in list(range(1, 20)) + [40]:
        m.record("tenant-a", 200, value)
    assert m.p95_ms() == 19 and m.snapshot()["p95_within_budget"]
    result = demo()
    assert result["p95_within_budget"] and result["p95_ms"] <= result["p95_budget_ms"]
    print("PASS p95 latency within budget")

    # Audit hash chain verifies; tampering is detected.
    assert svc.audit.verify() and result["audit_verified"]
    svc.audit.entries[0]["status"] = 999
    assert not svc.audit.verify()
    print("PASS audit hash chain verifies")
    print("ALL TESTS RAN CLEAN")


if __name__ == "__main__":
    main()
===
