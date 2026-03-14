from django.db import models


def default_allowed_extensions():
    return ["mp4", "mov", "jpg", "png", "webp"]


def default_allowed_resolutions():
    return ["1920x1080", "1080x1920"]


class AppConfig(models.Model):
    """Singleton — enforce via save() override."""
    slot_size_minutes = models.IntegerField(default=30)
    image_creative_duration_seconds = models.IntegerField(default=5)
    creative_max_duration_seconds = models.IntegerField(default=60)
    creative_allowed_extensions = models.JSONField(default=default_allowed_extensions)
    creative_max_file_size_mb = models.IntegerField(default=50)
    creative_allowed_resolutions = models.JSONField(default=default_allowed_resolutions)
    device_offline_threshold_hours = models.IntegerField(default=5)
    heartbeat_interval_minutes = models.IntegerField(default=10)
    application_timezone = models.CharField(max_length=64, default='Asia/Kolkata')
    default_filler_creative = models.ForeignKey(
        'content.FillerCreative',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='app_configs'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'App Configuration'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deletion of singleton

    @classmethod
    def get_config(cls):
        """Return the singleton instance, creating it with defaults if needed."""
        config, _ = cls.objects.get_or_create(pk=1)
        return config


class AuditLog(models.Model):
    class ActionType(models.TextChoices):
        CREATIVE_SUBMITTED = 'creative_submitted'
        REVIEWED_APPROVED = 'reviewed_approved'
        REVIEWED_REJECTED = 'reviewed_rejected'
        ADMIN_APPROVED = 'admin_approved'
        ADMIN_REJECTED = 'admin_rejected'
        SCHEDULE_CREATED = 'schedule_created'
        SCHEDULE_MODIFIED = 'schedule_modified'
        CREDIT_BOOKED = 'credit_booked'
        CREDIT_DEDUCTED = 'credit_deducted'
        DEVICE_REGISTERED = 'device_registered'
        CONFIG_CHANGED = 'config_changed'

    actor = models.ForeignKey(
        'accounts.User', null=True, on_delete=models.SET_NULL, related_name='audit_logs'
    )
    action_type = models.CharField(max_length=64, choices=ActionType.choices)
    target_object_type = models.CharField(max_length=64)
    target_object_id = models.CharField(max_length=64)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-timestamp']


class Notification(models.Model):
    """
    In-app notifications as defined in PRD §12.
    Email notifications are fire-and-forget via Django's mail backend;
    in-app ones are stored here and polled/marked read by the frontend.
    """
    class NotificationType(models.TextChoices):
        CREATIVE_REVIEWER_REJECTED = 'creative_reviewer_rejected'
        CREATIVE_MASTER_APPROVED = 'creative_master_approved'
        CREATIVE_MASTER_REJECTED = 'creative_master_rejected'
        CREDIT_LOW = 'credit_low'                         # balance < 10% of tier allocation
        SCHEDULE_SAVED = 'schedule_saved'
        SCHEDULE_OVERLAP = 'schedule_overlap'

    recipient = models.ForeignKey(
        'accounts.User', on_delete=models.CASCADE, related_name='notifications'
    )
    notification_type = models.CharField(max_length=64, choices=NotificationType.choices)
    target_object_type = models.CharField(max_length=64, blank=True)  # e.g. 'Creative'
    target_object_id = models.CharField(max_length=64, blank=True)
    message = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']