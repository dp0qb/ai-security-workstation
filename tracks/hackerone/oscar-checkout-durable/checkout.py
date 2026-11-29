"""One native Oscar checkout using a file database, no test wrapper/teardown."""
import datetime
import json
import os
from pathlib import Path
import socket
import sys
import types
from decimal import Decimal


def require(ok,message):
    if not ok:
        raise RuntimeError(message)


def audit(event,args):
    if event.startswith('socket.') or event in ('subprocess.Popen','os.exec','os.system','os.posix_spawn'):
        raise RuntimeError('checkout runtime network and subprocess denied')


def main(root):
    devices=[l.split(':')[0].strip() for l in Path('/proc/net/dev').read_text().splitlines()[2:]]
    v4=[l for l in Path('/proc/net/route').read_text().splitlines() if l and not l.startswith('Iface')]
    v6=[l for l in Path('/proc/net/ipv6_route').read_text().splitlines() if l and l.split()[-1]!='lo']
    cap=int(next(l.split()[1] for l in Path('/proc/self/status').read_text().splitlines() if l.startswith('CapEff:')),16)
    require(os.getuid()!=0 and cap==0 and devices==['lo'] and not v4 and not v6,'network guard failed')
    # Import these prior to the socket guard; this does not create a socket.
    import ssl
    sys.addaudithook(audit)
    try:
        socket.socket()
    except RuntimeError as e:
        require(str(e)=='checkout runtime network and subprocess denied','unexpected socket guard error')
    else:
        raise RuntimeError('socket guard self-test failed')
    compat=types.ModuleType('django.utils.datetime_safe')
    compat.date,compat.datetime=datetime.date,datetime.datetime
    sys.modules[compat.__name__]=compat # Old unrelated Whoosh optional backend.
    os.environ.update(DJANGO_SETTINGS_MODULE='tests.settings',DATABASE_ENGINE='django.db.backends.sqlite3',
                      DATABASE_NAME=str(root/'owned.sqlite3'))
    import django
    from django.core.mail.utils import DNS_NAME
    from django.conf import settings
    DNS_NAME._fqdn='fixture.invalid'
    settings.EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'
    settings.ALLOWED_HOSTS=['testserver','test'] # only the in-process WSGI host
    django.setup()
    from django.core.management import call_command
    from django.contrib.auth import get_user_model
    from django.db import connection,transaction
    from django.urls import reverse
    from django_webtest import WebTestMixin
    from django.db.models.signals import post_save
    from oscar.core.loading import get_model
    from oscar.test import factories
    from tests.functional.checkout import CheckoutMixin

    call_command('migrate',verbosity=0,interactive=False)
    require(connection.get_autocommit() and not connection.in_atomic_block,'outer test transaction active')
    connection.ensure_connection()
    user=get_user_model().objects.create_user(username='owned-fixture',email='fixture@fixture.invalid',password=None)
    product=factories.ProductFactory(stockrecords=[])
    stock=factories.StockRecordFactory(num_in_stock=10,num_allocated=0,price=Decimal('12.00'),product=product)

    class Owned(CheckoutMixin,WebTestMixin):
        def get(self,url,**kwargs):
            kwargs.setdefault('user',self.user)
            return self.app.get(url,**kwargs)
    owned=Owned()
    owned.user=user
    owned._patch_settings()
    owned.renew_app()
    callbacks=[]
    Order=get_model('order','Order')
    def after_save(sender,instance,created,**kwargs):
        if created:
            require(connection.in_atomic_block,'native order creation was not atomic')
            transaction.on_commit(lambda:callbacks.append(instance.pk))
    post_save.connect(after_save,sender=Order,weak=False)
    Basket=get_model('basket','Basket')
    owned.add_product_to_basket(product)
    basket=Basket.objects.get(owner=user)
    require((basket.status,Order.objects.count(),stock.num_allocated)==('Open',0,0),'preflight inventory mismatch')
    owned.enter_shipping_address()
    page=owned.place_order()
    order=Order.objects.get()
    require(page.status_code==200 and callbacks==[order.pk],'checkout commit callback not observed')
    require(connection.get_autocommit() and not connection.in_atomic_block,'checkout left an open transaction')
    connection.close()
    with (root/'writer-receipt.json').open('x') as handle:
        json.dump({'writer_pid':os.getpid(),'http_status':page.status_code,'autocommit_no_outer_txn':True,
                   'commit_callback_count':len(callbacks),'order_pk':order.pk,'basket_pk':basket.pk,
                   'stock_pk':stock.pk,'network_guard':{'ordinary_uid':True,'effective_caps':cap,
                       'outbound_routes':0,'socket_selftest_denied':True}},handle)
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2: raise SystemExit('invalid invocation')
    main(Path(sys.argv[1]).resolve())
