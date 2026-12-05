from django.shortcuts import render
from django.http import HttpResponse

from .forms import CompanyForm, HSNForm, ProductForm, TypeForm

# Create your views here.

def products(request):
    return HttpResponse("This is the products page")

# def product_form(request):
#     return render(request, "Product_form.html")

def product_create(request):
    # UI only for now: renders empty forms. Popup forms use prefixes so their
    # field names/ids ("company-name", "type-name") never clash with the product form.
    context = {
        "form": ProductForm(),
        "company_form": CompanyForm(prefix="company"),
        "type_form": TypeForm(prefix="type"),
        "hsn_form": HSNForm(prefix="hsn"),
    }
    return render(request, "products/product_form.html", context)