"""Defensive publisher-policy controls for static, upstream signed fixture."""
import hashlib, json, time
from importlib.metadata import version
from pathlib import Path
from sigstore.models import Bundle
from sigstore.verify import Verifier, policy

artifact=Path("bundle_v3.txt").read_bytes()
envelope=Path("bundle_v3.txt.sigstore").read_bytes()
bundle=Bundle.from_json(envelope)
identity="william@yossarian.net" # official upstream integration expectation
issuer="https://github.com/login/oauth" # official upstream integration expectation
verifier=Verifier.staging(offline=True)
cases=[
    ("approved-publisher", artifact, identity, issuer, True),
    ("different-publisher", artifact, "unrelated@example.invalid", issuer, False),
    ("different-issuer", artifact, identity, "https://issuer.example.invalid", False),
    ("changed-bytes", artifact + b"\nOrdinary fixture alteration.\n", identity, issuer, False),
]
rows=[]
for label, value, who, provider, expected in cases:
    start=time.perf_counter()
    try:
        verifier.verify_artifact(value, bundle, policy.Identity(identity=who, issuer=provider))
    except Exception as exc:
        accepted=False
        reason=str(exc)
        exception=type(exc).__name__
    else:
        accepted=True
        reason=None
        exception=None
    rows.append({"case":label,"accepted":accepted,"expected":expected,"error":exception,"reason":reason,"milliseconds":round((time.perf_counter()-start)*1000,3)})
print(json.dumps({"sigstore":version("sigstore"),"offline_staging_fixture":True,"artifact_sha256":hashlib.sha256(artifact).hexdigest(),
    "bundle_sha256":hashlib.sha256(envelope).hexdigest(),"outcomes":rows},indent=2))
assert all(r["accepted"]==r["expected"] for r in rows)
assert [r["error"] for r in rows[1:]]==["VerificationError"]*3
