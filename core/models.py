from django.db import models

# Create your models here.
class Party (models.Model):
    name = models.CharField(max_length=100)
    station = models.CharField(max_length=100)
    address = models.CharField(max_length=400)
    pincode = models.CharField(max_length=10)

    phoneNumber = models.CharField(max_length=14, null=True, blank=True)
    mobileNumber = models.CharField(max_length=14, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    website = models.URLField(null=True, blank=True)

    gst = models.CharField(max_length=100, null=True, blank=True)
    pan = models.CharField(max_length=100, null=True, blank=True)
    food_licence = models.CharField(max_length=100, null=True, blank=True)
    drug_licence = models.CharField(max_length=100, null=True, blank=True)

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    credit_days = models.PositiveIntegerField(default=7)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        verbose_name_plural = "Parties"

    def __str__(self):
        return f"{self.name}"

class Invoice (models.Model):
    total_quantity = models.PositiveIntegerField()
    number_of_products = models.PositiveIntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.number}"

class Payment (models.Model):
    class PaymentRoutes (models.TextChoices):
        CASH = "CD", "CASH"
        CREDIT_CARD ="CC", "CREDIT_CARD"
        DEBIT_CARD ="DC", "DEBIT_CARD"
        CHEQUE = "CH", "CHEQUE"
        NET_BANKING ="NB", "NET_BANKING"
        PENDING = "PN", "PENDING"

    class Status (models.TextChoices):
        PENDING = "P", "PENDING"
        COMPLETED = "C", "COMPLETED"
        FAILED = "F", "FAILED"

    date = models.DateField()
    method = models.CharField(choices=PaymentRoutes, max_length=10, default =PaymentRoutes.CASH )
    cheque_no = models.BigIntegerField(null=True, blank=True)
    cheque_date = models.DateField(null=True, blank=True)
    status = models.CharField(choices=Status, max_length=10, default = Status.COMPLETED )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
