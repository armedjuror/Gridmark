from django.contrib import admin

from .models import Adloop, AdloopEntry, AdloopAssignment, PlayReport


@admin.register(Adloop)
class AdloopAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'client',
        'orientation',
        'assigned_group',
        'total_duration_seconds',
        'created_at',
    )
    list_filter = ('orientation', 'client', 'assigned_group')
    search_fields = ('name', 'client__name')


@admin.register(AdloopEntry)
class AdloopEntryAdmin(admin.ModelAdmin):
    list_display = ('adloop', 'position', 'creative', 'filler', 'duration_seconds')
    list_filter = ('adloop',)
    search_fields = ('adloop__name', 'creative__name', 'filler__name')


@admin.register(AdloopAssignment)
class AdloopAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        'adloop',
        'device_group',
        'week_day',
        'specific_date',
        'iterations',
        'booked_credits',
        'created_at',
    )
    list_filter = ('device_group', 'week_day', 'specific_date')
    search_fields = ('adloop__name', 'device_group__name')


@admin.register(PlayReport)
class PlayReportAdmin(admin.ModelAdmin):
    list_display = (
        'device',
        'creative',
        'adloop',
        'played_at',
        'play_duration_seconds',
        'reported_at',
    )
    list_filter = ('device', 'adloop', 'played_at')
    search_fields = ('device__name', 'creative__name')
    readonly_fields = (
        'report_uuid',
        'device',
        'creative',
        'adloop',
        'assignment',
        'played_at',
        'play_duration_seconds',
        'reported_at',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
