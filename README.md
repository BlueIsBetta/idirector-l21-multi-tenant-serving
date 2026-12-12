# Multi-Tenant Serving (iDIRECTOR L21)

**Project:** multi-tenant-serving-l21  
**Language:** Python  
**Entry point:** serve.py  

- `serve.py` — entry point; `MultiTenantService.handle(method, path, api_key, body, now)` routes `/health`, `/items`, `/items/<id>`, `/metrics`. Run `python3 serve.py` for the JSON demo.
- `auth.py` — API keys stored only as SHA-256 hashes (`hash_api_key`); raw keys are returned once at registration and never kept.
- `quotas.py` — per-tenant quota (total) and rate limit (per window), exact counts; one tenant's exhaustion never affects another.
- `observability.py` — structured logs, metrics with p95 latency against a p95 budget, and a hash-chained audit log (`AuditLog.verify`).
- Tenant isolation: items live in per-tenant stores; another tenant's item reads as 404 and never appears in listings.
- `test_serve.py` — run `python3 test_serve.py`; prints PASS lines and `ALL TESTS RAN CLEAN` covering hashed keys, isolation, exact quota and rate limits, health/logs/metrics, p95 budget, and audit hash chain.

## Proof — L21 100%

- Creator: **Billy Fouts**
- Built by iDIRECTOR, Test Ladder Level 21 (multi-tenant serving): https://blueisbetta.github.io/idirector/
- App verification before the run: Licensed · Studio & Command, Brain Active · NVIDIA, no price shown, Decisions 0.
- Source committed to `BlueIsBetta/idirector` on `main` as commit `e74b9a8` ("L21 multi-tenant serving").
- Run date: 2026-12-12 (America/Chicago).
- Order: "Plan approved. Build now. Build multi-tenant serving Ladder L21. Build me a multi-tenant serving layer with tenant isolation, authentication, quotas, rate limits, fair scheduling and audit, with tests and a README."
- Result: **PASS** — Finn **APPROVED / RAN CLEAN**; Operator approved on evidence. Decisions stayed 0.
- Provider receipt: nvidia · nvidia/nemotron-3.5-lightning-30b-a3b · fallback: no · 36642ms · 12481 chars · 2026-12-12T18:34:16.328Z
- Director's verdict: APPROVED by Operator (all checks passed) — exactly the six-file multi-tenant serving skeleton, entry `serve.py`, hashed API keys only, tenant isolation exact, exact quotas/rate, health/logs/metrics, p95 budget, audit hash; `test_serve.py` PASS lines + ALL TESTS RAN CLEAN; improve: nothing — every check passed.

### Tests (ALL TESTS RAN CLEAN)

- PASS hashed api keys only stored
- PASS tenant isolation exact
- PASS rate limit exact window
- PASS quota exact per tenant
- PASS health logs metrics observability
- PASS p95 latency within budget
- PASS audit hash chain verifies
- ALL TESTS RAN CLEAN

### Artifact

- Bundle: `multi-tenant-serving` · Python · entry `serve.py` · 6 files
- Bundle digest: `8f18152e372182a949c68adb265aa94ef0db9b9e9c2af3718490e5b874bfd979`
- The passing artifact was also downloaded from the app (17 KB).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| README.md | 1055 | `4c6035913ba86ba76ff1fd78b92c729002bcca9741078d272123d723ead94093` |
| auth.py | 1102 | `7bda3231028ef95392f68a0317163ab2c332a17343a7aaa7a64f6fbf6ba2f331` |
| observability.py | 2557 | `71e97f8d9e0a8960640db395617ec4d59f6896e37f7ee8896fce963159dd7b01` |
| quotas.py | 1961 | `e79c02ce5f4b63e19b2a542d1dc437877361ffc383cf3f18ddc4f96f571bf2df` |
| serve.py | 4797 | `468623fae02ff6341dea126366168cdd5fcc1785ab63f9d1f221d04e1e3f33e3` |
| test_serve.py | 3581 | `ffd98aa25dfc386d0d5d95b8a286949d55bd2ba2330e39084f29c3ebc6658af6` |

Note: this README reproduces the delivered README text above and adds this proof section, so its size/hash differ from the delivered manifest row. The other five files are published exactly as delivered in the app's raw delivery — including the manifest/prose prefixes present in the delivered `serve.py`, `auth.py`, `quotas.py`, and `observability.py` — so they match the delivered manifest.

## Cleanup note (clean1, 2026-12-12)

Narration/manifest prefixes (and trailing fence/manifest markers) were removed only from `serve.py`, `auth.py`, `quotas.py`, `observability.py`, and `test_serve.py`. Code and this proof README were otherwise preserved. Cleaned files therefore differ from the delivered manifest hashes above.
