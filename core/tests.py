from django.test import TestCase

from core.models import AppConfig


class AppConfigSingletonTests(TestCase):
    """Tests for AppConfig singleton enforcement."""

    def test_get_config_creates_singleton_if_not_exists(self):
        """get_config() should create a singleton with defaults if none exists."""
        self.assertEqual(AppConfig.objects.count(), 0)
        config = AppConfig.get_config()
        self.assertEqual(AppConfig.objects.count(), 1)
        self.assertEqual(config.pk, 1)

    def test_get_config_returns_existing_singleton(self):
        """get_config() should return the existing singleton."""
        AppConfig.objects.create(pk=1, slot_size_minutes=45)
        config = AppConfig.get_config()
        self.assertEqual(config.slot_size_minutes, 45)
        self.assertEqual(AppConfig.objects.count(), 1)

    def test_save_enforces_pk_1(self):
        """Saving any AppConfig should always use pk=1."""
        config = AppConfig(slot_size_minutes=60)
        config.save()
        self.assertEqual(config.pk, 1)

        # Updating the existing config should still work
        config.slot_size_minutes = 90
        config.save()
        self.assertEqual(config.pk, 1)
        self.assertEqual(AppConfig.objects.count(), 1)
        self.assertEqual(AppConfig.objects.get(pk=1).slot_size_minutes, 90)

    def test_multiple_creates_use_same_pk(self):
        """Multiple get_config calls should return the same singleton."""
        config1 = AppConfig.get_config()
        config1.slot_size_minutes = 45
        config1.save()

        config2 = AppConfig.get_config()
        self.assertEqual(config1.pk, config2.pk)
        self.assertEqual(config2.slot_size_minutes, 45)

    def test_delete_is_prevented(self):
        """delete() should be a no-op for the singleton."""
        config = AppConfig.get_config()
        config.delete()
        self.assertEqual(AppConfig.objects.count(), 1)

    def test_default_values(self):
        """Singleton should have correct default values."""
        config = AppConfig.get_config()
        self.assertEqual(config.slot_size_minutes, 30)
        self.assertEqual(config.image_creative_duration_seconds, 5)
        self.assertEqual(config.creative_max_duration_seconds, 60)
        self.assertEqual(config.creative_allowed_extensions, ["mp4", "mov", "jpg", "png", "webp"])
        self.assertEqual(config.creative_max_file_size_mb, 50)
        self.assertEqual(config.creative_allowed_resolutions, ["1920x1080", "1080x1920"])
        self.assertEqual(config.device_offline_threshold_hours, 5)
        self.assertEqual(config.heartbeat_interval_minutes, 10)
        self.assertEqual(config.application_timezone, 'Asia/Kolkata')
        self.assertIsNone(config.default_filler_creative)
