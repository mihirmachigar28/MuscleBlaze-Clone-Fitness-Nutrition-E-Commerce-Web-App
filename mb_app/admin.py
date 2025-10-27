from django.contrib import admin

# Register your models here.
from .models import *

@admin.register(supplements)
class supplementsAdmin(admin.ModelAdmin):
    list_display = ('name','description','image','discount_price','mrp','discount','rate','stock','create_at')

@admin.register(cart)
class cartAdmin(admin.ModelAdmin):
    list_display = ('uid','pid','qty')