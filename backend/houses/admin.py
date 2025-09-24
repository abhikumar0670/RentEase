from django.contrib import admin
from .models import House


@admin.register(House)
class HouseAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'price', 'address', 'bedrooms', 'bathrooms', 'is_available', 'created_at')
    list_filter = ('is_available', 'bedrooms', 'bathrooms', 'created_at')
    search_fields = ('title', 'address', 'description', 'owner__username')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_available',)
    ordering = ('-created_at',)
