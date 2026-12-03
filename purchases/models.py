import math, decimal, datetime
from django.db import models
from django.db.models import Sum, F, DecimalField
from products.models import Batch
from core.models import Invoice, Party, Payment


# Create your models here.
class Creditor(Party):
    class Type(models.TextChoices):
        E_COMMERCE = "ECom", "E-Commerce"
        MANUFACTURER = "Mfg", "Manufacturer"
        SUPPLIERS = "Supp", "Suppliers"

    type = models.CharField(choices=Type.choices, default=Type.SUPPLIERS)
    contact_person = models.CharField(max_length=100, blank=True)

    def balance (self):
        return sum((invoice.balance for invoice in self.PurchaseInvoice.all()), 0)

    def bill_count (self):
        return self.PurchaseInvoice.all().filter(is_paid=False).count()

    def due_bills (self):
        bills = self.PurchaseInvoice.all().filter(is_paid=False)
        count =0
        for bill in bills:
            if bill.due_in > 0:
                count+=1
        return count
class PurchaseInvoice(models.Model):
    date = models.DateField(default=datetime.date.today)
    purchase_code = models.CharField(max_length=20)
    creditor = models.ForeignKey(Creditor, on_delete=models.CASCADE, related_name='PurchaseInvoice', null=True)
    is_paid = models.BooleanField(default=False)
    supplier_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    @property
    def amount(self):
        return round(sum((item.amount for item in self.BatchItems.all()), decimal.Decimal(0)),0)

    @property
    def difference(self):
        return abs(self.amount - self.supplier_total)

    @property
    def balance(self):
        paid_amount = self.Payments.aggregate(Sum('amount'))['amount__sum'] or 0
        balance_amount = self.amount - paid_amount
        if balance_amount <= 0:
            self.is_paid = True
            self.save()
        else :
            self.is_paid = False
            self.save()
        return round(balance_amount,0)

    @property
    def due (self):
        if self.is_paid:
            return "-"
        return self.date + datetime.timedelta(days=self.creditor.credit_days)

    @property
    def due_in (self):
        if self.is_paid:
            return "-"
        return (self.due - datetime.date.today()).days

    def __str__(self):
        return f"{self.purchase_code}"

class PurchasePayment(Payment):
    invoice = models.ForeignKey(PurchaseInvoice, on_delete=models.SET_NULL, null=True, related_name='Payments')

    def __str__(self):
        return f"{self.invoice} - {self.amount} - {self.method} - {self.cheque_no}"

    @property
    def paymentProcess(self):
        payment = self.invoice.amount - self.amount
        self.invoice.amount = payment
        self.invoice.save()

class BatchItem (models.Model):
    PurchaseInvoice = models.ForeignKey(PurchaseInvoice, on_delete=models.CASCADE, related_name='BatchItems')
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='BatchItems')
    quantity = models.PositiveIntegerField()
    free_quantity = models.PositiveIntegerField(default=0)

    scheme_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    purchase_amount = models.DecimalField(max_digits=10, decimal_places=2)


    selling_amount_A = models.DecimalField(max_digits=10, decimal_places=2)
    selling_amount_B = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    selling_amount_C = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def creditor (self):
        return self.PurchaseInvoice.creditor

    def product (self):
        return self.batch.product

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

    def cost (self, rounded =False  ):
        purchase_amount = self.purchase_amount
        step1 = purchase_amount - (purchase_amount*self.unit_scheme()['scheme_percentage_multiplier'])
        step2 = step1 - (step1 * decimal.Decimal(self.discount_percent/100))
        step3 = step2 - (step2 * decimal.Decimal(self.scheme_percent/100))
        step4 = step3 + (step3 * decimal.Decimal(self.batch.product.hsn.gst/100))
        return round(step4,2) if rounded else step4

    @property
    def amount (self):
        return (
            self.cost() * (self.quantity+self.free_quantity)
        )

    def final_rate (self):
        gst =  decimal.Decimal(self.batch.product.hsn.gst)
        return round(self.selling_amount_A *(1 + gst/100), 2)

    def margin (self):
        selling = self.selling_amount_A
        cost = self.cost()
        return round( ((selling/cost)-1)*100,2)

    def scheme(self):
        return self.unit_scheme()["unit_scheme"]

    def gst(self):
        return self.batch.product.gst

    def __str__(self):
        return f"{self.PurchaseInvoice}_{self.batch}_{self.batch.product}"