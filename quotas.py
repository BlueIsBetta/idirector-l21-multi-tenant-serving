quota_exceeded
        if count >= self.rate_limit:
            self.windows[tenant_id] = [start, count]
            return False, "rate_limited"
        self.windows[tenant_id] = [start, count + 1]
        self.used[tenant_id] = self.used.get(tenant_id, 0) + 1
        return True, "ok"

    def usage(self, tenant_id):
        return {"tenant": tenant_id, "used": self.used.get(tenant_id, 0),
                "quota_limit": self.quota_limit, "rate_limit": self.rate_limit}
===
PROJECT: ladder-l21-multitenant
LANGUAGE: python
ENTRY_POINT: quotas:QuotaManager
FILES:
  quotas.py
  api.py
  auth.py
  scheduler.py
  audit.log
===
"""Per-tenant quota (total) and rate limit (per window), exact counts."""


class QuotaManager:
    def __init__(self, quota_limit=100, rate_limit=10, window_seconds=60):
        self.quota_limit = quota_limit
        self.rate_limit = rate_limit
        self.window_seconds = window_seconds
        self.used = {}    # tenant_id -> total admitted requests
        self.windows = {}  # tenant_id -> [window_start, admitted_in_window]

    def check(self, tenant_id, now=0):
        """Return (allowed, reason). Admits exactly quota_limit total and
        exactly rate_limit per window per tenant; other tenants unaffected."""
        if self.used.get(tenant_id, 0) >= self.quota_limit:
            return False, "quota_exceeded"
        start, count = self.windows.get(tenant_id, [now, 0])
        if now - start >= self.window_seconds:
            start, count = now, 0
        if count >= self.rate_limit:
            self.windows[tenant_id] = [start, count]
            return False, "rate_limited"
        self.windows[tenant_id] = [start, count + 1]
        self.used[tenant_id] = self.used.get(tenant_id, 0) + 1
        return True, "ok"

    def usage(self, tenant_id):
        return {"tenant": tenant_id, "used": self.used.get(tenant_id, 0),
                "quota_limit": self.quota_limit, "rate_limit": self.rate_limit}
