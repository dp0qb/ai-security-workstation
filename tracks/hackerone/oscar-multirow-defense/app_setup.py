"""Minimal app registry loading real Oscar models, without webshop views or network."""
import os

from oscar.core.application import OscarConfig


class Catalogue(OscarConfig):
    name="oscar.apps.catalogue"


class Partner(OscarConfig):
    name="oscar.apps.partner"


class Address(OscarConfig):
    name="oscar.apps.address"


def open_models(db):
    import django
    from django.conf import settings
    from oscar import defaults
    oscar = {k:getattr(defaults,k) for k in dir(defaults) if k.startswith('OSCAR_')}
    settings.configure(**(oscar | dict(SECRET_KEY='owned-test-only-no-credential',USE_TZ=True,USE_I18N=False,
       INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes',
                       'app_setup.Address','app_setup.Catalogue','app_setup.Partner'],
       DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','NAME':'postgres','HOST':'127.0.0.1','PORT':int(db),'PASSWORD':os.environ['LAB_PG_PASSWORD']}},
       DEFAULT_AUTO_FIELD='django.db.models.AutoField',OSCAR_DEFAULT_CURRENCY='USD',
       OSCAR_SLUG_FUNCTION='oscar.core.utils.default_slugifier',LOGGING_CONFIG=None)))
    django.setup()
    from oscar.apps.catalogue.models import Product,ProductClass
    from oscar.apps.partner.models import Partner,StockRecord
    return Product,ProductClass,Partner,StockRecord


def initialise(db):
    from django.apps import apps
    from django.db import connection
    Product,ProductClass,Partner,StockRecord=open_models(db)
    with connection.schema_editor() as schema:
        for model in apps.get_models():
            schema.create_model(model)
    kind=ProductClass.objects.create(name='Fictional catalogue class',slug='fictional',track_stock=True)
    product=Product.objects.create(title='Fictional ordinary item',slug='ordinary-item',product_class=kind)
    partner=Partner.objects.create(name='Fictional fulfilment partner',code='fictional')
    stock=StockRecord.objects.create(product=product,partner=partner,partner_sku='synthetic-sku',
                                      price_currency='USD',num_in_stock=12,num_allocated=0)
    second=Product.objects.create(title='Fictional second item',slug='second-item',product_class=kind)
    StockRecord.objects.create(product=second,partner=partner,partner_sku='synthetic-second',price_currency='USD',num_in_stock=12,num_allocated=0)
    with connection.cursor() as cursor:
        cursor.execute("CREATE TABLE lab_receipt (job TEXT PRIMARY KEY, quantity INTEGER NOT NULL, stock_id INTEGER NOT NULL)")
    connection.close()
    return stock.pk
