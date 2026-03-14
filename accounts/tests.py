from decimal import Decimal

from django.test import TestCase

from accounts.models import Role, ClientTier, Client, User


class ClientCreditFieldsTests(TestCase):
    """Tests for Client credit fields defaulting to 0."""

    def setUp(self):
        self.tier = ClientTier.objects.create(
            name='Basic',
            monthly_price=Decimal('99.99'),
            included_credits=100,
            max_stored_creatives=10,
        )

    def test_credit_balance_defaults_to_zero(self):
        """credit_balance should default to 0."""
        client = Client.objects.create(name='Test Client', tier=self.tier)
        self.assertEqual(client.credit_balance, 0)

    def test_booked_credits_defaults_to_zero(self):
        """booked_credits should default to 0."""
        client = Client.objects.create(name='Test Client', tier=self.tier)
        self.assertEqual(client.booked_credits, 0)

    def test_available_credits_property(self):
        """available_credits should be credit_balance - booked_credits."""
        client = Client.objects.create(
            name='Test Client',
            tier=self.tier,
            credit_balance=100,
            booked_credits=30,
        )
        self.assertEqual(client.available_credits, 70)

    def test_available_credits_with_defaults(self):
        """available_credits should be 0 when both fields are at default."""
        client = Client.objects.create(name='Test Client', tier=self.tier)
        self.assertEqual(client.available_credits, 0)

    def test_is_active_defaults_to_true(self):
        """is_active should default to True."""
        client = Client.objects.create(name='Test Client', tier=self.tier)
        self.assertTrue(client.is_active)


class UserClientRelationshipTests(TestCase):
    """Tests for User-Client relationship scoping."""

    def setUp(self):
        self.tier = ClientTier.objects.create(
            name='Basic',
            monthly_price=Decimal('99.99'),
            included_credits=100,
            max_stored_creatives=10,
        )
        self.client1 = Client.objects.create(name='Client A', tier=self.tier)
        self.client2 = Client.objects.create(name='Client B', tier=self.tier)
        self.role = Role.objects.create(name='Admin', permissions={'can_edit': True})

    def test_user_can_belong_to_client(self):
        """A user can be associated with a client."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            client=self.client1,
        )
        self.assertEqual(user.client, self.client1)
        self.assertIn(user, self.client1.users.all())

    def test_user_client_is_nullable(self):
        """A user can exist without a client (e.g., admin users)."""
        user = User.objects.create_user(
            username='adminuser',
            password='testpass123',
        )
        self.assertIsNone(user.client)

    def test_users_scoped_to_client(self):
        """Users should be properly scoped to their respective clients."""
        user1 = User.objects.create_user(
            username='user1',
            password='testpass123',
            client=self.client1,
        )
        user2 = User.objects.create_user(
            username='user2',
            password='testpass123',
            client=self.client1,
        )
        user3 = User.objects.create_user(
            username='user3',
            password='testpass123',
            client=self.client2,
        )

        client1_users = self.client1.users.all()
        client2_users = self.client2.users.all()

        self.assertEqual(client1_users.count(), 2)
        self.assertIn(user1, client1_users)
        self.assertIn(user2, client1_users)
        self.assertNotIn(user3, client1_users)

        self.assertEqual(client2_users.count(), 1)
        self.assertIn(user3, client2_users)

    def test_user_can_have_role(self):
        """A user can have an associated role."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role=self.role,
        )
        self.assertEqual(user.role, self.role)
        self.assertIn(user, self.role.users.all())

    def test_user_role_is_nullable(self):
        """A user can exist without a role."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )
        self.assertIsNone(user.role)

    def test_deleting_client_cascades_to_users(self):
        """Deleting a client should cascade delete its users."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            client=self.client1,
        )
        user_id = user.id
        self.client1.delete()
        self.assertFalse(User.objects.filter(id=user_id).exists())

    def test_deleting_role_sets_user_role_to_null(self):
        """Deleting a role should set user.role to null (SET_NULL)."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role=self.role,
        )
        self.role.delete()
        user.refresh_from_db()
        self.assertIsNone(user.role)
