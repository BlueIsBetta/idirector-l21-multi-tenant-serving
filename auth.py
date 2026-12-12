**PROJECT: ladder-l21-multi-tenant**  
**LANGUAGE: python**  
**ENTRYPOINT: auth.py**  

**FILES:**  
- auth.py  

---  

"""Tenant API-key auth: only SHA-256 hashes of keys are stored."""  
import hashlib  
import hmac  
import secrets  


def hash_api_key(api_key):
    return hashlib.sha256(str(api_key).encode("utf-8")).hexdigest()


class TenantAuth:
    """Maps hashed API keys to tenant ids; raw keys are never stored."""

    def __init__(self):
        self.key_hashes = {}  # sha256(api_key) -> tenant_id
        self.tenants = set()

    def register(self, tenant_id, api_key=None):
        key = api_key or ("sk-" + secrets.token_hex(16))
        self.key_hashes[hash_api_key(key)] = tenant_id
        self.tenants.add(tenant_id)
        return key  # returned once to the caller; only its hash is kept

    def authenticate(self, api_key):
        if not api_key:
            return None
        digest = hash_api_key(api_key)
        for stored, tenant_id in self.key_hashes.items():
            if hmac.compare_digest(stored, digest):
                return tenant_id
        return None
