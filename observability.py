**MANIFEST**
Project: multi-tenant-serving-ladder-l21
Language: Python
Entry point: observability.py

**File: observability.py**
```python
"""Structured logs, metrics with p95 latency, hash-chained audit log."""
import hashlib
import json
import math


class Metrics:
    def __init__(self, p95_budget_ms=50):
        self.p95_budget_ms = p95_budget_ms
        self.latencies_ms = []
        self.counts = {}  # (tenant, status) -> count

    def record(self, tenant_id, status, latency_ms):
        self.latencies_ms.append(float(latency_ms))
        key = (tenant_id, status)
        self.counts[key] = self.counts.get(key, 0) + 1

    def p95_ms(self):
        if not self.latencies_ms:
            return 0.0
        ordered = sorted(self.latencies_ms)
        idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
        return ordered[idx]

    def snapshot(self, tenant_id=None):
        counts = {str(k): v for k, v in sorted(self.counts.items())
                  if tenant_id is None or k[0] == tenant_id}
        return {"requests": sum(counts.values()), "counts": counts,
                "p95_ms": round(self.p95_ms(), 3),
                "p95_budget_ms": self.p95_budget_ms,
                "p95_within_budget": self.p95_ms() <= self.p95_budget_ms}


class AuditLog:
    """Append-only audit entries chained by SHA-256 of the previous hash."""

    def __init__(self):
        self.entries = []
        self.logs = []

    def append(self, tenant_id, action, status):
        prev = self.entries[-1]["hash"] if self.entries else "GENESIS"
        body = {"seq": len(self.entries), "tenant": tenant_id,
                "action": action, "status": status, "prev": prev}
        digest = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
        entry = dict(body, hash=digest)
        self.entries.append(entry)
        self.logs.append({"level": "info", "tenant": tenant_id,
                          "action": action, "status": status, "seq": body["seq"]})
        return entry

    def verify(self):
        prev = "GENESIS"
        for i, entry in enumerate(self.entries):
            body = {k: entry[k] for k in ("seq", "tenant", "action", "status", "prev")}
            if entry["seq"] != i or entry["prev"] != prev:
                return False
            digest = hashlib.sha256(
                json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
            if digest != entry["hash"]:
                return False
            prev = entry["hash"]
        return True
```
**END MANIFEST**
