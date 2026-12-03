from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
def purchase_list(request):
    return HttpResponse("Purchase List")

def product_form(request):
    return render(request, "Product_form.html")