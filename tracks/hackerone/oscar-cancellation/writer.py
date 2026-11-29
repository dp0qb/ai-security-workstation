"""Native Oscar cancellation stages, with no original checkout regression replay."""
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


def main(root,phase):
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
    settings.OSCAR_INITIAL_ORDER_STATUS="Placed"
    settings.OSCAR_ORDER_STATUS_PIPELINE={"Placed":("Cancelled",),"Cancelled":()}
    settings.OSCAR_INITIAL_LINE_STATUS="Reserved"
    settings.OSCAR_LINE_STATUS_PIPELINE={"Reserved":("Cancelled",),"Cancelled":()}
    settings.OSCAR_ORDER_STATUS_CASCADE={"Cancelled":"Cancelled"}
    django.setup()
    from django.core.management import call_command
    from django.contrib.auth import get_user_model
    from django.contrib.auth.models import Permission
    from django.db import connection
    from django.urls import reverse
    from django_webtest import WebTestMixin
    from oscar.core.loading import get_model,get_class
    from oscar.test import factories

    meta={'writer_pid':os.getpid(),'network':{'interfaces':devices,'routes_out':0,'uid_nonroot':True,
                                            'effective_caps':cap,'socket_selftest_denied':True}}
    User=get_user_model()
    Order=get_model('order','Order')
    if phase=='seed':
        call_command('migrate',verbosity=0,interactive=False)
        staff=User.objects.create_user(username='owned-staff',email='staff@fixture.invalid',password=None)
        staff.is_staff=True
        staff.save()
        perms=Permission.objects.filter(content_type__app_label='order',codename__in=('view_order','change_order'))
        require(perms.count()==2,'missing dashboard permissions')
        staff.user_permissions.set(perms)
        kind=factories.ProductClassFactory(requires_shipping=False,track_stock=True)
        product=factories.ProductFactory(product_class=kind,stockrecords=[])
        factories.StockRecordFactory(product=product,num_in_stock=10,num_allocated=0,price=Decimal('12.00'))
        for no,q in [('owned-cancel',2),('owned-control',3)]:
            basket=factories.create_basket(empty=True)
            basket.add_product(product,quantity=q)
            factories.create_order(number=no,basket=basket)
    else:
        staff=User.objects.get(username='owned-staff')
        require(staff.is_staff and not staff.is_superuser and staff.has_perms(('order.view_order','order.change_order')),
                'authorized staff fixture missing')
        order=Order.objects.get(number='owned-cancel')
        meta['fixture_permissions']=['is_staff','order.view_order','order.change_order']
        if phase=='status':
            test_client=WebTestMixin()
            test_client._patch_settings()
            test_client.renew_app()
            url=reverse('dashboard:order-detail',kwargs={'number':order.number})
            page=test_client.app.get(url,user=staff)
            form=page.forms['order_status_form']
            form['new_status']='Cancelled'
            result=form.submit()
            require(page.status_code==200 and result.status_code==302,'unexpected status form response')
            meta.update(status_form_get=page.status_code,status_form_submit=result.status_code)
        else:
            require(order.status=='Cancelled' and order.lines.get().num_allocated==2,
                    'release requires observed committed cancelled order with allocations')
            EventHandler=get_class('order.processing','EventHandler')
            EventHandler(user=staff).cancel_stock_allocations(order)
            meta['stock_release']='native EventHandler.cancel_stock_allocations'
    require(connection.get_autocommit() and not connection.in_atomic_block,'open transaction')
    connection.close()
    with (root/f'{phase}-writer.json').open('x') as handle:
        json.dump(meta,handle)
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ('seed','status','release'):
        raise SystemExit('invalid invocation')
    main(Path(sys.argv[1]).resolve(),sys.argv[2])
