from django.contrib import admin
from .models import AdoptionRequest

@admin.register(AdoptionRequest)
class AdoptionRequestAdmin(admin.ModelAdmin):
    list_display = ('pet', 'requester', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('pet__name', 'requester__username')
