from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
def  transactions_view(request):
    return HttpResponse("This is the transactions view")