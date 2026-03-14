from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Role, ClientTier, Client, User, CreditLedger


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name',)


@admin.register(ClientTier)
class ClientTierAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'monthly_price',
        'included_credits',
        'max_stored_creatives',
        'credit_rollover_allowed',
        'max_rollover_credits',
    )
    list_filter = ('credit_rollover_allowed',)
    search_fields = ('name',)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'tier',
        'credit_balance',
        'booked_credits',
        'available_credits',
        'is_active',
        'created_at',
    )
    list_filter = ('tier', 'is_active', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('available_credits',)

    def available_credits(self, obj):
        return obj.available_credits
    available_credits.short_description = 'Available Credits'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username',
        'email',
        'client',
        'role',
        'is_staff',
        'is_active',
        'created_at',
    )
    list_filter = ('is_staff', 'is_active', 'role', 'client')
    search_fields = ('username', 'email', 'client__name')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Client & Role', {'fields': ('client', 'role')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Client & Role', {'fields': ('client', 'role')}),
    )


@admin.register(CreditLedger)
class CreditLedgerAdmin(admin.ModelAdmin):
    list_display = (
        'client',
        'amount',
        'entry_type',
        'reference_id',
        'created_at',
    )
    list_filter = ('entry_type', 'created_at', 'client')
    search_fields = ('client__name', 'reference_id')
    readonly_fields = ('client', 'amount', 'entry_type', 'reference_id', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
