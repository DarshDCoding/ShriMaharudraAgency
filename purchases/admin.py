from django.contrib import admin
from .models import Creditor, PurchaseInvoice, PurchasePayment, BatchItem

# Register your models here.
@admin.register(Creditor)
class CreditorAdmin(admin.ModelAdmin):
    list_display = ('type', 'name', 'station', 'balance', 'bill_count', 'due_bills', 'contact_person', 'phoneNumber', 'mobileNumber')

@admin.register(PurchaseInvoice)
class PurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display = ('purchase_code','date','creditor','amount', 'supplier_total', 'difference', 'balance' , 'due_in', 'due', 'is_paid' )

@admin.register(PurchasePayment)
class PurchasePaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice','status', 'date', 'method', 'amount', 'notes', 'created_at' )

@admin.register(BatchItem)
class BatchItemAdmin(admin.ModelAdmin):
    list_display = ('PurchaseInvoice',"creditor",'product', 'batch',  'quantity', 'free_quantity','scheme', 'purchase_amount', 'scheme_percent', 'discount_percent','cost','amount', 'gst', 'final_rate', 'margin', 'selling_amount_A', 'selling_amount_B', 'selling_amount_C',  )