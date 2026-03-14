from django.db import models


class Creative(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending'
        APPROVED = 'approved'   # reviewer approved, pending master
        LIVE = 'live'
        REJECTED = 'rejected'

    class MediaType(models.TextChoices):
        IMAGE = 'image'
        VIDEO = 'video'

    client = models.ForeignKey('accounts.Client', on_delete=models.CASCADE, related_name='creatives')
    name = models.CharField(max_length=256)
    media_type = models.CharField(max_length=8, choices=MediaType.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    current_live_version = models.OneToOneField(
        'CreativeVersion', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='live_for_creative'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class CreativeVersion(models.Model):
    """
    Each upload = one version. Resumable uploads: store the S3 multipart
    upload ID here until the upload is complete, then finalize.
    """
    class Status(models.TextChoices):
        UPLOADING = 'uploading'     # multipart upload in progress
        PENDING = 'pending'         # upload complete, awaiting review
        APPROVED = 'approved'       # reviewer approved
        LIVE = 'live'
        REJECTED = 'rejected'

    creative = models.ForeignKey(Creative, on_delete=models.CASCADE, related_name='versions')
    s3_key = models.CharField(max_length=1024, blank=True)
    s3_upload_id = models.CharField(max_length=256, blank=True)  # multipart upload ID
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    file_size_bytes = models.BigIntegerField(null=True, blank=True)
    resolution = models.CharField(max_length=16, blank=True)  # '1920x1080'
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.UPLOADING)
    reviewer = models.ForeignKey(
        'accounts.User', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='reviewed_versions'
    )
    reviewer_at = models.DateTimeField(null=True, blank=True)
    admin_approver = models.ForeignKey(
        'accounts.User', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='master_approved_versions'
    )
    admin_approver_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class DataStream(models.Model):
    class StreamType(models.TextChoices):
        RSS = 'rss'
        API = 'api'
        SYSTEM = 'system'
        CLIENT_TIME = 'client_time'

    name = models.CharField(max_length=128)
    stream_type = models.CharField(max_length=16, choices=StreamType.choices)
    source_url = models.URLField(blank=True)
    system_function = models.CharField(max_length=64, blank=True)
    poll_interval_seconds = models.PositiveIntegerField(default=300)
    read_only = models.BooleanField(default=True)
    last_value = models.TextField(blank=True)
    last_fetched_at = models.DateTimeField(null=True, blank=True)
    celery_task_id = models.CharField(max_length=256, blank=True)  # Beat periodic task ID
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class FillerCreative(models.Model):
    name = models.CharField(max_length=256)
    media_type = models.CharField(max_length=8)
    s3_key = models.CharField(max_length=1024, blank=True)
    data_stream = models.ForeignKey(
        DataStream, null=True, blank=True, on_delete=models.SET_NULL
    )
    duration_seconds = models.PositiveIntegerField()
    uploaded_by = models.ForeignKey('accounts.User', null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)