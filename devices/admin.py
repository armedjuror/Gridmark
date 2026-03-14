from django.contrib import admin

from .models import DeviceTagType, DeviceTagValue, DeviceGroup, Device


@admin.register(DeviceTagType)
class DeviceTagTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_mandatory', 'created_at')
    list_filter = ('is_mandatory',)
    search_fields = ('name',)


@admin.register(DeviceTagValue)
class DeviceTagValueAdmin(admin.ModelAdmin):
    list_display = ('tag_type', 'value', 'created_at')
    list_filter = ('tag_type',)
    search_fields = ('value', 'tag_type__name')


@admin.register(DeviceGroup)
class DeviceGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'level', 'created_at')
    list_filter = ('level', 'parent')
    search_fields = ('name',)


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'client',
        'group',
        'status',
        'last_heartbeat_at',
        'app_version',
        'created_at',
    )
    list_filter = ('status', 'client', 'group', 'created_at')
    search_fields = ('name', 'fingerprint', 'client__name')
