"""Isolation preflight for an inert policy regression on Dot Linux."""
from pathlib import Path
import os

def isolation():
    iface = [v.split(":")[0].strip() for v in Path("/proc/net/dev").read_text().splitlines()[2:]]
    ipv4 = Path("/proc/net/route").read_text().splitlines()[1:]
    outward_ipv6 = [r for r in Path("/proc/net/ipv6_route").read_text().splitlines() if r.split()[-1] != "lo"]
    cap = int(next(r.split()[1] for r in Path("/proc/self/status").read_text().splitlines() if r.startswith("CapEff:")),16)
    result = {"ordinary_uid":os.getuid()!=0, "effective_capabilities":cap,
              "interfaces":iface,"external_routes":len(ipv4)+len(outward_ipv6)}
    if not result["ordinary_uid"] or cap or iface != ["lo"] or result["external_routes"]:
        raise RuntimeError("Workspace is not the existing loopback-only, ordinary-UID Linux runtime")
    return result
