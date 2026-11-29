"""Additive owned fixture: native recent upstream functional checkout flow only."""
from decimal import Decimal
import json

from django.db import connection
from oscar.core.loading import get_model
from oscar.test import factories
from oscar.test.testcases import WebTestCase
from tests.functional.checkout import CheckoutMixin

class TestOwnedCheckout(CheckoutMixin, WebTestCase):
    def test_native_customer_checkout_sql_rows(self):
        Order=get_model('order','Order')
        Basket=get_model('basket','Basket')
        Line=get_model('order','Line')
        Source=get_model('payment','Source')
        StockRecord=get_model('partner','StockRecord')
        product=factories.ProductFactory(stockrecords=[])
        stock=factories.StockRecordFactory(num_in_stock=10,num_allocated=0,price=Decimal('12.00'),product=product)
        self.add_product_to_basket(product)
        basket=Basket.objects.get(owner=self.user)
        checkout_before={'basket':basket.status,'line_quantity':basket.lines.get().quantity,
                         'orders':Order.objects.count(),'order_lines':Line.objects.count(),
                         'allocated':StockRecord.objects.get(pk=stock.pk).num_allocated,'payment_sources':Source.objects.count()}
        self.assertEqual(checkout_before,{'basket':'Open','line_quantity':1,'orders':0,'order_lines':0,
                                          'allocated':0,'payment_sources':0})
        self.enter_shipping_address()
        self.assertEqual(Order.objects.count(),0)
        page=self.place_order()
        self.assertEqual(page.status_code,200)
        order=Order.objects.get()
        line=order.lines.get()
        self.assertEqual((order.user_id,order.basket_id,line.product_id,line.stockrecord_id),
                         (self.user.pk,basket.pk,product.pk,stock.pk))
        self.assertIsNotNone(order.shipping_address_id)
        with connection.cursor() as cursor:
            cursor.execute('SELECT status FROM basket_basket WHERE id=%s',[basket.pk])
            basket_status=cursor.fetchone()[0]
            cursor.execute('SELECT num_in_stock, num_allocated FROM partner_stockrecord WHERE id=%s',[stock.pk])
            physical,allocated=cursor.fetchone()
        checkout_after={'basket':basket_status,'line_quantity':line.quantity,'orders':Order.objects.count(),
                        'order_lines':Line.objects.count(),'allocated':allocated,'physical':physical,
                        'payment_sources':Source.objects.count(),'thank_you_status':page.status_code,
                        'item_total':str(line.line_price_incl_tax),'shipping':str(order.shipping_incl_tax),
                        'surcharge':str(order.surcharge_incl_tax),'total':str(order.total_incl_tax),
                        'currency':order.currency}
        self.assertEqual(order.total_incl_tax,line.line_price_incl_tax+order.shipping_incl_tax+order.surcharge_incl_tax)
        self.assertEqual(checkout_after,{'basket':'Submitted','line_quantity':1,'orders':1,'order_lines':1,
                                         'allocated':1,'physical':10,'payment_sources':0,'thank_you_status':200,
                                         'item_total':'12.00','shipping':'0.00','surcharge':'22.00','total':'34.00','currency':'GBP'})
        print('OBSERVED_CHECKOUT '+json.dumps({'before':checkout_before,'after':checkout_after},sort_keys=True))
