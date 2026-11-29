"""Bounded upstream allowlist; no network during Django execution."""
import os
import sys
from pathlib import Path
import json

def audit(event,args):
    if event.startswith('socket.') or event in ('subprocess.Popen','os.system','os.exec'):
        raise RuntimeError('checkout runtime network and subprocess denied')

def run():
    if not __debug__:
        raise SystemExit('optimization not supported')
    devices=[l.split(':')[0].strip() for l in Path('/proc/net/dev').read_text().splitlines()[2:]]
    v4=[l for l in Path('/proc/net/route').read_text().splitlines() if l and not l.startswith('Iface')]
    v6=[l for l in Path('/proc/net/ipv6_route').read_text().splitlines() if l and l.split()[-1]!='lo']
    cap=int(next(l.split()[1] for l in Path('/proc/self/status').read_text().splitlines() if l.startswith('CapEff:')),16)
    if os.getuid()==0 or cap or devices!=['lo'] or v4 or v6:
        raise SystemExit('execution must have isolated network, ordinary UID and no effective capabilities')
    import ssl
    import socket
    sys.addaudithook(audit)
    try:
        socket.socket()
    except RuntimeError as exc:
        if str(exc)!='checkout runtime network and subprocess denied': raise
    else:
        raise SystemExit('network audit self-test failed')
    print('BOUNDARY '+json.dumps({'interface':devices,'routes_out':0,'effective_caps':cap,'ordinary_uid':True,
                                   'socket_selftest_denied':True}),flush=True)
    # PyPI Haystack 3.2.dev0 eagerly imports this removed Django module.
    # These stdlib aliases are only for the unrelated Whoosh import, not checkout.
    import datetime
    import types
    compatibility=types.ModuleType('django.utils.datetime_safe')
    compatibility.date,compatibility.datetime=datetime.date,datetime.datetime
    sys.modules[compatibility.__name__]=compatibility
    # Even the inert local mail backend constructs a Message-ID; avoid a DNS lookup.
    from django.core.mail.utils import DNS_NAME
    DNS_NAME._fqdn='fixture.invalid'
    import pytest
    raise SystemExit(pytest.main(['--sqlite','--deprecation=none','-o','addopts=','-p','no:cacheprovider','-p','pytest_django.plugin','-q','-s',
          'tests/functional/checkout/test_customer_checkout.py::TestPaymentDetailsPreviewView::test_allows_order_to_be_placed',
          'tests/functional/checkout/test_guest_checkout.py::TestPaymentDetailsPreviewView::test_placing_order_saves_guest_email_with_order',
          'tests/functional/checkout/test_owned_checkout.py::TestOwnedCheckout::test_native_customer_checkout_sql_rows']))

if __name__=='__main__': run()
