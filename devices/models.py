from django.db import models


class DeviceTagType(models.Model):
    name = models.CharField(max_length=64, unique=True)
    allowed_values = models.JSONField(default=list)
    is_mandatory = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class DeviceTagValue(models.Model):
    """
    Represents one allowed (tag_type, value) pair.
    Devices hold a M2M to this table — one row per tag assignment.
    """
    tag_type = models.ForeignKey(
        DeviceTagType, on_delete=models.CASCADE, related_name='values'
    )
    value = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('tag_type', 'value')

    def __str__(self):
        return f"{self.tag_type.name}: {self.value}"


class DeviceGroup(models.Model):
    name = models.CharField(max_length=128)
    parent = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.CASCADE, related_name='children'
    )
    # Level 1 = top of hierarchy; higher = deeper. Devices are level 0 (leaf).
    level = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['level', 'name']

    def __str__(self):
        return self.name


class Device(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending'    # Registered, awaiting admin pairing
        ONLINE = 'online'      # Heartbeat within HEARTBEAT_INTERVAL_MINUTES × 2
        WARNING = 'warning'    # Heartbeat between that threshold and DEVICE_OFFLINE_THRESHOLD_HOURS
        OFFLINE = 'offline'    # No heartbeat for longer than DEVICE_OFFLINE_THRESHOLD_HOURS

    name = models.CharField(max_length=128)
    group = models.ForeignKey(
        DeviceGroup, null=True, blank=True, on_delete=models.SET_NULL, related_name='devices'
    )
    client = models.ForeignKey(
        'accounts.Client', on_delete=models.CASCADE, related_name='devices'
    )

    # ── Identity & Auth ──────────────────────────────────────────────────────
    fingerprint = models.CharField(max_length=256, blank=True)   # Android ID / hardware ID
    auth_token = models.CharField(max_length=256, unique=True, blank=True)

    # ── Pairing flow (registration phase only) ───────────────────────────────
    pairing_code = models.CharField(max_length=16, blank=True)
    pairing_expires_at = models.DateTimeField(null=True, blank=True)

    # ── Health & status ──────────────────────────────────────────────────────
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    last_heartbeat_at = models.DateTimeField(null=True, blank=True)
    battery_level = models.PositiveSmallIntegerField(null=True, blank=True)
    storage_available_mb = models.PositiveIntegerField(null=True, blank=True)
    app_version = models.CharField(max_length=32, blank=True)
    tags = models.ManyToManyField(DeviceTagValue, blank=True, related_name='devices')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name