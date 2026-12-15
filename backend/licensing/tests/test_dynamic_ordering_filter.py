from types import SimpleNamespace

from django.contrib.auth.models import User
from django.test import RequestFactory, SimpleTestCase

from licensing.rest.utils import DynamicOrderingFilter


class DynamicOrderingFilterTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.view = SimpleNamespace(
            allowed_ordering=DynamicOrderingFilter.include_reverse(
                ["username", "email"]
            ),
            default_ordering=["username"],
            ordering_tiebreaker=["pk"],
        )

    def test_default_ordering_ends_with_tiebreaker(self):
        self.assertEqual(self._order_by(""), ("username", "pk"))

    def test_requested_ordering_ends_with_tiebreaker(self):
        self.assertEqual(
            self._order_by("-email,username"), ("-email", "username", "pk")
        )

    def test_unknown_fields_fall_back_to_default_ordering(self):
        self.assertEqual(self._order_by("password"), ("username", "pk"))

    def test_without_tiebreaker_ordering_is_unchanged(self):
        del self.view.ordering_tiebreaker

        self.assertEqual(self._order_by("-email"), ("-email",))

    def _order_by(self, ordering):
        request = self.factory.get("/", {"ordering": ordering})
        queryset = DynamicOrderingFilter().filter_queryset(
            request, User.objects.all(), self.view
        )
        return queryset.query.order_by
