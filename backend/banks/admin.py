from django.contrib import admin
from .models import Bank

@admin.register(Bank)
class BankAdmin(admin.ModelAdmin):
    list_display = ('name', 'bin', 'license_number', 'status')
    list_filter = ('status',)
    search_fields = ('name', 'bin')