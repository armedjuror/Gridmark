from django.contrib import admin

from .models import Creative, CreativeVersion, DataStream, FillerCreative


@admin.register(Creative)
class CreativeAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'media_type', 'status', 'created_at')
    list_filter = ('status', 'media_type', 'client', 'created_at')
    search_fields = ('name', 'client__name')


@admin.register(CreativeVersion)
class CreativeVersionAdmin(admin.ModelAdmin):
    list_display = ('creative', 'status', 'resolution', 'duration_seconds', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('creative__name', 's3_key')


@admin.register(DataStream)
class DataStreamAdmin(admin.ModelAdmin):
    list_display = ('name', 'stream_type', 'poll_interval_seconds', 'last_fetched_at')
    list_filter = ('stream_type', 'read_only')
    search_fields = ('name', 'source_url')


@admin.register(FillerCreative)
class FillerCreativeAdmin(admin.ModelAdmin):
    list_display = ('name', 'media_type', 'duration_seconds', 'uploaded_by', 'created_at')
    list_filter = ('media_type', 'created_at')
    search_fields = ('name',)
