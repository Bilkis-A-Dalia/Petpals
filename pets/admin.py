from django.contrib import admin
from .models import Pet

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'pet_type', 'age', 'available', 'posted_by', 'created_at')
    list_filter = ('pet_type', 'available')
    search_fields = ('name', 'description')
