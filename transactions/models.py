from django.contrib.gis.geos.prototypes.errcheck import free
from django.db import models
from products.models import Product
import math, decimal


# Create your models here.

class Invoice (models.Model):
    number = models.IntegerField()
    total_quantity = models.IntegerField(blank=True, null=True)
    number_of_products = models.IntegerField(blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.number}"

class Batch (models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    batch = models.CharField(max_length=100)
    Expiry_date = models.DateField()
    Manufacture_date = models.DateField(null=True)
    Mrp = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.batch

class LineItem (models.Model):
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    free_quantity = models.PositiveIntegerField()

    scheme_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    purchase_amount = models.DecimalField(max_digits=10, decimal_places=2)

    selling_amount_A = models.DecimalField(max_digits=10, decimal_places=2)
    selling_amount_B = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    selling_amount_C = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def unit_scheme (self):
        quantity = self.quantity
        free_quantity = self.free_quantity
        if free_quantity > 0:
            gcd = math.gcd (quantity, free_quantity)
            unit_quantity = quantity//gcd
            unit_free_quantity = free_quantity // gcd
            scheme_percent_multiplier  = decimal.Decimal(unit_free_quantity)/decimal.Decimal(unit_free_quantity+unit_quantity)
            scheme_percent = scheme_percent_multiplier*decimal.Decimal(100)
            return {"unit_scheme":f"{unit_quantity}+{unit_free_quantity}", "unit_quantity": unit_quantity, "free_quantity": unit_free_quantity, 'scheme_percent':scheme_percent, 'scheme_percentage_multiplier':scheme_percent_multiplier}
        return {"unit_scheme":"", "unit_quantity":quantity, "free_quantity": 0, 'scheme_percent':0, 'scheme_percentage_multiplier':0}

    def cost (self):
        purchase_amount = self.purchase_amount
        after_scheme_quantity = purchase_amount - (purchase_amount*self.unit_scheme()["scheme_percentage_multiplier"])
        after_scheme_percentage = after_scheme_quantity - (after_scheme_quantity*(self.scheme_percent/100))
        after_discount = after_scheme_percentage - (after_scheme_percentage*(self.discount_percent/100))
        final_cost = after_discount-(after_discount*(self.batch.product.gst/100))
        return final_cost

    def final_rate (self):
        return self.selling_amount_A + self.batch.product.gst/100

    def margin (self):
        selling = self.selling_amount_A
        cost = self.cost()
        final_margin = ((selling/cost)-1)*100
        return final_margin

    def scheme(self):
        return self.unit_scheme()["unit_scheme"]

    def __str__(self):
        return f"{self.invoice}_{self.batch}_{self.batch.product}"