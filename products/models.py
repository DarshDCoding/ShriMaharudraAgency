from django.db import models

# Create your models here.
class Company(models.Model):
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class HSN(models.Model):
    number = models.IntegerField()
    gst = models.IntegerField()

    def __str__(self):
        return str(self.number)

    def get_gst(self):
        return f"{self.gst}%"

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Type(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Product(models.Model):
    name = models.CharField(max_length=200)
    packing = models.CharField(max_length=50)
    units = models.CharField(max_length=50)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    hsn = models.ForeignKey(HSN,on_delete=models.SET_NULL, null=True)
    type = models.ForeignKey(Type,on_delete=models.SET_NULL, null=True)
    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} {self.packing}"

    @property
    def gst(self):
        return f"{self.hsn.get_gst()}"

class Image(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True)
    image = models.ImageField(upload_to='products_images/')
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)