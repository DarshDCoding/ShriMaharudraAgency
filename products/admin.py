from django.contrib import admin

from products.models import Product, HSN, Company, Type, Image

# Register your models here.
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'packing','type', 'hsn', 'gst')

@admin.register(HSN)
class HSNAdmin(admin.ModelAdmin):
    list_display = ('number', 'get_gst')

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')

@admin.register(Type)
class TypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')

@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'is_primary', 'created_at')