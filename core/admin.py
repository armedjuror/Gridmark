from django.contrib import admin

from .models import AppConfig, AuditLog, Notification


@admin.register(AppConfig)
class AppConfigAdmin(admin.ModelAdmin):
    list_display = (
        'pk',
        'slot_size_minutes',
        'heartbeat_interval_minutes',
        'device_offline_threshold_hours',
        'application_timezone',
        'updated_at',
    )

    def has_add_permission(self, request):
        # Only allow one instance (singleton)
        return not AppConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        'timestamp',
        'actor',
        'action_type',
        'target_object_type',
        'target_object_id',
        'ip_address',
    )
    list_filter = ('action_type', 'target_object_type', 'timestamp')
    search_fields = ('actor__username', 'target_object_id', 'notes')
    readonly_fields = (
        'actor',
        'action_type',
        'target_object_type',
        'target_object_id',
        'timestamp',
        'ip_address',
        'notes',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'recipient',
        'notification_type',
        'is_read',
        'created_at',
        'target_object_type',
        'target_object_id',
    )
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'message', 'target_object_id')
