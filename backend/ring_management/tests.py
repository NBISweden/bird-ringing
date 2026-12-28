from django.core.exceptions import ValidationError
from django.forms.models import inlineformset_factory
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from licensing.tests.utils import create_user
from ring_management.admin import RingSequenceInlineFormSet
from ring_management.models import (
    RingVariant,
    RingMaterial,
    RingTypeCode,
    RingColor,
    RingSpecification,
    RingSeries,
    RingOrder,
    RingSequence,
    RingSequenceStatusChoices,
)
from ring_management.ring_number import format_ring_number


class RingTestData:
    """
    Creates the ring specification and series shared by the tests.
    Values mirror ring-mock-data.
    """

    def create_ring_data(self, user):
        self.tracking = {"created_by": user, "updated_by": user}
        self.specification = self._create_specification(
            "Ring type A", "0.5", "Closed", "Aluminium", 2.0, 0.3, 4.0, 0.05
        )
        self.series_d4 = self._create_series("D", 4, is_euring=True)
        # Prints the same ring numbers as series_d4
        self.series_d4_other = self._create_series("D", 4, is_euring=False)
        self.series_d5 = self._create_series("D", 5, is_euring=True)
        self.order = RingOrder.objects.create(**self.tracking)

    def _create_specification(
        self, name, type_code, variant, material, diameter, thickness, height, weight
    ):
        return RingSpecification.objects.create(
            name=name,
            type_code=RingTypeCode.objects.get_or_create(name=type_code)[0],
            variant=RingVariant.objects.get_or_create(name=variant)[0],
            material=RingMaterial.objects.get_or_create(name=material)[0],
            diameter=diameter,
            thickness=thickness,
            height=height,
            weight=weight,
            **self.tracking,
        )

    def _create_series(self, prefix, number_of_digits, is_euring):
        return RingSeries.objects.create(
            prefix=prefix,
            number_of_digits=number_of_digits,
            is_euring=is_euring,
            has_web_address=False,
            **self.tracking,
        )

    def create_sequence(self, series, start_number, end_number):
        return RingSequence.objects.create(
            order=self.order,
            series=series,
            specification=self.specification,
            start_number=start_number,
            end_number=end_number,
            **self.tracking,
        )


class RingNumberFormatTests(SimpleTestCase):
    def assert_formatted(self, cases):
        for prefix, number_of_digits, number, expected in cases:
            with self.subTest(
                prefix=prefix, number_of_digits=number_of_digits, number=number
            ):
                self.assertEqual(
                    format_ring_number(prefix, number_of_digits, number),
                    expected,
                )

    def test_ring_number_is_padded_with_periods_to_ten_characters(self):
        self.assert_formatted([
            ("D", 4, 50, "D.....0050"),
            ("DD", 4, 1234, "DD....1234"),
            ("KA", 5, 1, "KA...00001"),
            ("ÅB", 4, 12, "ÅB....0012"),
            ("1EG", 5, 12345, "1EG..12345"),
            ("", 8, 1, "..00000001"),
        ])

    def test_padding_is_left_of_rightmost_numbers(self):
        # Examples from the EURING Exchange Code 2020
        self.assert_formatted([
            ("", 5, 12345, ".....12345"),
            ("A", 4, 1234, "A.....1234"),
            ("1A", 4, 2345, "1A....2345"),
            ("23E", 3, 456, "23E....456"),
            ("1AB", 4, 4567, "1AB...4567"),
            ("B1A", 4, 2345, "B1A...2345"),
            ("F234Z", 3, 567, "F234Z..567"),
        ])

    def test_padding_is_left_of_digits_ending_the_prefix(self):
        self.assert_formatted([
            ("AB1", 4, 2345, "AB...12345"),
            ("A1B2", 3, 345, "A1B...2345"),
            ("12", 4, 1, "....120001"),
        ])

    def test_ring_number_filling_ten_characters_is_not_padded(self):
        self.assert_formatted([
            ("DD", 8, 12345678, "DD12345678"),
            ("", 10, 1, "0000000001"),
        ])

    def test_ring_number_longer_than_ten_characters_is_not_padded(self):
        self.assert_formatted([
            ("D", 10, 1, "D0000000001"),
            ("D", 12, 1, "D000000000001"),
        ])


class RingSequenceModelTests(RingTestData, TestCase):
    def setUp(self):
        self.create_ring_data(create_user("user", "pwd"))

    def test_ring_numbers_and_quantity(self):
        sequence = self.create_sequence(self.series_d4, 1, 100)

        self.assertEqual(sequence.first_ring_number, "D.....0001")
        self.assertEqual(sequence.last_ring_number, "D.....0100")
        self.assertEqual(sequence.quantity, 100)
        self.assertEqual(sequence.status, RingSequenceStatusChoices.PRE_ORDER)

    def test_ring_numbers_of_series_without_euring_use_euring_format(self):
        sequence = self.create_sequence(self.series_d4_other, 1, 100)

        self.assertEqual(sequence.first_ring_number, "D.....0001")
        self.assertEqual(sequence.last_ring_number, "D.....0100")

    def test_start_number_can_be_zero(self):
        sequence = self.create_sequence(self.series_d4, 0, 10)

        self.assertEqual(sequence.start_number, 0)

    def test_end_number_must_not_be_lower_than_start_number(self):
        with self.assertRaises(ValidationError) as context:
            self.create_sequence(self.series_d4, 10, 9)

        self.assertIn("end_number", context.exception.message_dict)

    def test_end_number_must_fit_series(self):
        with self.assertRaises(ValidationError) as context:
            self.create_sequence(self.series_d4, 9000, 10000)

        self.assertIn("end_number", context.exception.message_dict)

    def test_end_number_filling_all_digits_is_valid(self):
        sequence = self.create_sequence(self.series_d4, 9000, 9999)

        self.assertEqual(sequence.last_ring_number, "D.....9999")

    def test_overlap_with_existing_sequence_is_rejected(self):
        self.create_sequence(self.series_d4, 1, 100)

        with self.assertRaises(ValidationError) as context:
            self.create_sequence(self.series_d4, 50, 150)

        self.assertIn("start_number", context.exception.message_dict)
        self.assertEqual(RingSequence.objects.count(), 1)

    def test_overlap_with_series_printing_same_numbers_is_rejected(self):
        self.create_sequence(self.series_d4, 1, 100)

        with self.assertRaises(ValidationError):
            self.create_sequence(self.series_d4_other, 100, 100)

    def test_same_prefix_with_different_digits_does_not_overlap(self):
        self.create_sequence(self.series_d4, 1, 100)
        self.create_sequence(self.series_d5, 1, 100)

        self.assertEqual(RingSequence.objects.count(), 2)

    def test_adjacent_sequences_do_not_overlap(self):
        self.create_sequence(self.series_d4, 1, 100)
        self.create_sequence(self.series_d4, 101, 200)

        self.assertEqual(RingSequence.objects.count(), 2)

    def test_sequence_without_order(self):
        sequence = RingSequence.objects.create(
            series=self.series_d4,
            specification=self.specification,
            start_number=1,
            end_number=100,
            **self.tracking,
        )

        self.assertIsNone(sequence.order)
        with self.assertRaises(ValidationError):
            self.create_sequence(self.series_d4, 50, 150)

    def test_editing_sequence_does_not_overlap_itself(self):
        sequence = self.create_sequence(self.series_d4, 1, 100)

        sequence.end_number = 50
        sequence.save()

        sequence.refresh_from_db()
        self.assertEqual(sequence.end_number, 50)


class RingSeriesModelTests(RingTestData, TestCase):
    def setUp(self):
        self.create_ring_data(create_user("user", "pwd"))

    def test_string_shows_formatted_ring_number(self):
        self.assertEqual(str(self.series_d4_other), "D.....0000")
        self.assertEqual(str(self.series_d4), "D.....0000 (EURING)")

    def test_prefix_can_have_at_most_nine_characters(self):
        series = self._create_series("ABCDEFGHJ", 1, is_euring=False)

        self.assertEqual(series.format_ring_number(1), "ABCDEFGHJ1")
        with self.assertRaises(ValidationError) as context:
            self._create_series("ABCDEFGHJK", 1, is_euring=False)

        self.assertIn("prefix", context.exception.message_dict)

    def test_prefix_can_be_empty(self):
        series = self._create_series("", 8, is_euring=True)

        self.assertEqual(series.format_ring_number(1), "..00000001")

    def test_numbering_of_series_with_sequences_cannot_change(self):
        self.create_sequence(self.series_d4, 1, 100)

        for field, value in [("prefix", "E"), ("number_of_digits", 3)]:
            with self.subTest(field=field):
                series = RingSeries.objects.get(pk=self.series_d4.pk)
                setattr(series, field, value)

                with self.assertRaises(ValidationError) as context:
                    series.save()

                self.assertIn(field, context.exception.message_dict)

    def test_other_properties_of_series_with_sequences_can_change(self):
        self.create_sequence(self.series_d4, 1, 100)

        self.series_d4.has_web_address = True
        self.series_d4.save()

        self.series_d4.refresh_from_db()
        self.assertTrue(self.series_d4.has_web_address)

    def test_numbering_of_series_without_sequences_can_change(self):
        self.series_d4.prefix = "E"
        self.series_d4.number_of_digits = 3
        self.series_d4.save()

        self.series_d4.refresh_from_db()
        self.assertEqual(self.series_d4.prefix, "E")


class RingSeriesRestTests(RingTestData, TestCase):
    def setUp(self):
        self.client = APIClient(HTTP_ACCEPT_LANGUAGE="en")
        self.user_with_access = create_user(
            "userwithaccess", "pwd", ["view_ringseries", "add_ringseries"]
        )
        self.create_ring_data(self.user_with_access)
        # Created out of order so that the result does not follow creation order
        self._create_series("KA", 5, is_euring=True)
        self._create_series("DD", 4, is_euring=False)
        self._create_series("ABC", 3, is_euring=False)
        self._create_series("1EG", 5, is_euring=False)
        self._create_series("2D", 3, is_euring=False)
        self.client.login(username="userwithaccess", password="pwd")

    def test_ring_series_sorted_by_prefix_and_number_of_digits(self):
        response = self.client.get("/api/ring_series/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self._prefix_and_digits(response),
            [
                ("1EG", 5),
                ("2D", 3),
                ("ABC", 3),
                ("D", 4),
                ("D", 4),
                ("D", 5),
                ("DD", 4),
                ("KA", 5),
            ],
        )

    def test_ring_series_ordering_parameter(self):
        response = self.client.get(
            "/api/ring_series/", {"ordering": "-number_of_digits,prefix"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self._prefix_and_digits(response),
            [
                ("1EG", 5),
                ("D", 5),
                ("KA", 5),
                ("D", 4),
                ("D", 4),
                ("DD", 4),
                ("2D", 3),
                ("ABC", 3),
            ],
        )

    def test_ring_series_create_with_empty_prefix(self):
        response = self.client.post(
            "/api/ring_series/",
            {
                "prefix": "",
                "number_of_digits": 10,
                "is_euring": True,
                "has_web_address": False,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.json())
        self.assertEqual(RingSeries.objects.get(pk=response.json()["id"]).prefix, "")

    def _prefix_and_digits(self, response):
        return [(s["prefix"], s["number_of_digits"]) for s in response.json()]


class RingSpecificationRestTests(RingTestData, TestCase):
    def setUp(self):
        self.client = APIClient(HTTP_ACCEPT_LANGUAGE="en")
        self.user_with_access = create_user(
            "userwithaccess", "pwd", ["view_ringspecification"]
        )
        self.create_ring_data(self.user_with_access)
        # Created out of order so that the result does not follow creation order
        self._create_specification(
            "Ring type D", "5", "Clip", "Steel", 7.0, 0.7, 8.0, 0.6
        )
        self._create_specification(
            "Ring type B", "1", "Open", "Aluminium", 2.8, 0.4, 5.0, 0.08
        )
        self._create_specification(
            "Ring type E", "9", "Closed", "Titanium", 12.0, 1.0, 12.0, 1.5
        )
        self._create_specification(
            "Ring type C", "2", "Open", "Steel", 4.0, 0.5, 6.0, 0.2
        )
        self.client.login(username="userwithaccess", password="pwd")

    def test_ring_specification_sorted_by_name(self):
        response = self.client.get("/api/ring_specification/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [s["name"] for s in response.json()],
            ["Ring type A", "Ring type B", "Ring type C", "Ring type D", "Ring type E"],
        )

    def test_ring_specification_ordering_parameter(self):
        response = self.client.get("/api/ring_specification/", {"ordering": "-name"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [s["name"] for s in response.json()],
            ["Ring type E", "Ring type D", "Ring type C", "Ring type B", "Ring type A"],
        )


class RingColorRestTests(TestCase):
    def setUp(self):
        self.client = APIClient(HTTP_ACCEPT_LANGUAGE="en")
        self.user_with_access = create_user(
            "userwithaccess", "pwd", ["view_ringcolor"]
        )
        # Created out of order so that the result does not follow creation order
        for name in ["Yellow", "Blueyellow", "Red", "Black", "Blue"]:
            RingColor.objects.create(name=name)
        self.client.login(username="userwithaccess", password="pwd")

    def test_ring_color_sorted_by_name(self):
        response = self.client.get("/api/property/ring_color/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [c["name"] for c in response.json()],
            ["Black", "Blue", "Blueyellow", "Red", "Yellow"],
        )

    def test_ring_color_ordering_parameter(self):
        response = self.client.get("/api/property/ring_color/", {"ordering": "-name"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [c["name"] for c in response.json()],
            ["Yellow", "Red", "Blueyellow", "Blue", "Black"],
        )


class RingSequenceInlineFormSetTests(RingTestData, TestCase):
    FormSet = inlineformset_factory(
        RingOrder,
        RingSequence,
        formset=RingSequenceInlineFormSet,
        fields=["series", "specification", "start_number", "end_number", "status"],
        extra=0,
    )

    def setUp(self):
        self.create_ring_data(create_user("user", "pwd"))

    def test_overlapping_new_sequences_are_rejected(self):
        formset = self._formset([
            {"series": self.series_d4, "start_number": 1, "end_number": 100},
            {"series": self.series_d4_other, "start_number": 50, "end_number": 60},
        ])

        self.assertFalse(formset.is_valid())
        self.assertEqual(len(formset.non_form_errors()), 1)

    def test_separate_new_sequences_are_accepted(self):
        formset = self._formset([
            {"series": self.series_d4, "start_number": 1, "end_number": 100},
            {"series": self.series_d4, "start_number": 101, "end_number": 200},
        ])

        self.assertTrue(formset.is_valid())

    # A row about to be deleted can’t cause an overlap error if both rows are new. This does not cover
    # the more probable case when deleting existing sequence and adding a new one that would overlap with it.
    def test_deleted_sequences_are_ignored(self):
        formset = self._formset([
            {"series": self.series_d4, "start_number": 1, "end_number": 100},
            {"series": self.series_d4, "start_number": 50, "end_number": 60, "DELETE": "on"},
        ])

        self.assertTrue(formset.is_valid())

    def _formset(self, rows):
        prefix = "sequences"
        data = {
            f"{prefix}-TOTAL_FORMS": len(rows),
            f"{prefix}-INITIAL_FORMS": 0,
            f"{prefix}-MIN_NUM_FORMS": 0,
            f"{prefix}-MAX_NUM_FORMS": 1000,
        }
        for i, row in enumerate(rows):
            data.update({
                f"{prefix}-{i}-series": row["series"].pk,
                f"{prefix}-{i}-specification": self.specification.pk,
                f"{prefix}-{i}-start_number": row["start_number"],
                f"{prefix}-{i}-end_number": row["end_number"],
                f"{prefix}-{i}-status": RingSequenceStatusChoices.PRE_ORDER,
            })
            if "DELETE" in row:
                data[f"{prefix}-{i}-DELETE"] = row["DELETE"]

        return self.FormSet(data, instance=self.order, prefix=prefix)


class RingOrderRestTests(RingTestData, TestCase):
    def setUp(self):
        self.client = APIClient(HTTP_ACCEPT_LANGUAGE="en")
        self.user_with_access = create_user(
            "userwithaccess",
            "pwd",
            [
                "view_ringorder",
                "add_ringorder",
                "view_ringsequence",
            ],
        )
        self.user_without_access = create_user("userwithoutaccess", "pwd")
        # Permissions are checked before the HTTP method, so this user is
        # needed to show that a method itself is not allowed
        create_user(
            "userwithallaccess",
            "pwd",
            [
                f"{action}_{model}"
                for action in ["view", "add", "change", "delete"]
                for model in ["ringorder", "ringsequence"]
            ],
        )
        self.create_ring_data(self.user_with_access)

    def test_ring_order_create(self):
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 1, 100),
            self._sequence_payload(self.series_d5, 1, 10000),
        ])

        self.assertEqual(response.status_code, 201, response.json())

        created = response.json()
        self.assertEqual(len(created["sequences"]), 2)

        first, second = created["sequences"]
        self.assertEqual(first["first_ring_number"], "D.....0001")
        self.assertEqual(first["last_ring_number"], "D.....0100")
        self.assertEqual(first["end_number"], 100)
        self.assertEqual(first["quantity"], 100)
        self.assertEqual(first["status"], "pre_order")
        self.assertEqual(second["first_ring_number"], "D....00001")
        self.assertEqual(second["last_ring_number"], "D....10000")

        order = RingOrder.objects.get(pk=created["id"])
        self.assertEqual(order.sequences.count(), 2)
        self.assertEqual(order.created_by, self.user_with_access)
        self.assertEqual(order.sequences.first().created_by, self.user_with_access)

    def test_ring_order_create_with_start_number_zero(self):
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 0, 100),
        ])

        self.assertEqual(response.status_code, 201, response.json())
        (sequence,) = response.json()["sequences"]
        self.assertEqual(sequence["start_number"], 0)
        self.assertEqual(sequence["end_number"], 99)
        self.assertEqual(sequence["first_ring_number"], "D.....0000")
        self.assertEqual(sequence["last_ring_number"], "D.....0099")

    def test_ring_order_create_overlapping_existing_sequence(self):
        self.create_sequence(self.series_d4, 1, 100)
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 50, 10),
        ])

        self.assertEqual(response.status_code, 400)
        self.assertIn("start_number", response.json()["sequences"][0])
        self.assertEqual(RingOrder.objects.count(), 1)

    def test_ring_order_create_overlapping_sequences_in_request(self):
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 1, 100),
            self._sequence_payload(self.series_d4_other, 50, 10),
        ])

        self.assertEqual(response.status_code, 400)
        self.assertIn("start_number", response.json()["sequences"][1])
        self.assertEqual(RingSequence.objects.count(), 0)
        self.assertEqual(RingOrder.objects.count(), 1)

    def test_ring_order_create_exceeding_series_digits(self):
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 9990, 20),
        ])

        self.assertEqual(response.status_code, 400)
        self.assertIn("quantity", response.json()["sequences"][0])

    def test_ring_order_create_failing_when_saving(self):
        series_d20 = self._create_series("X", 20, is_euring=True)
        self._with_access()

        response = self._post_order([
            self._sequence_payload(self.series_d4, 1, 100),
            self._sequence_payload(series_d20, 1, 2 ** 63),
        ])

        self.assertEqual(response.status_code, 400)
        errors = response.json()["sequences"]
        self.assertEqual(errors[0], {})
        self.assertIn("quantity", errors[1])
        self.assertEqual(RingSequence.objects.count(), 0)
        self.assertEqual(RingOrder.objects.count(), 1)

    def test_ring_order_create_with_invalid_numbers(self):
        self._with_access()

        for start_number, quantity, field in [(-1, 10, "start_number"), (1, 0, "quantity")]:
            with self.subTest(start_number=start_number, quantity=quantity):
                response = self._post_order([
                    self._sequence_payload(self.series_d4, start_number, quantity),
                ])

                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.json()["sequences"][0])

    def test_ring_order_create_without_sequences(self):
        self._with_access()

        response = self._post_order([])

        self.assertEqual(response.status_code, 400)
        self.assertIn("sequences", response.json())

    def test_ring_order_without_access(self):
        self._without_access()

        self.assertEqual(self.client.get("/api/ring_order/").status_code, 403)
        self.assertEqual(self.client.get("/api/ring_sequence/").status_code, 403)
        response = self._post_order([
            self._sequence_payload(self.series_d4, 1, 100),
        ])
        self.assertEqual(response.status_code, 403)

    def test_validate_sequence(self):
        self.create_sequence(self.series_d4, 1, 100)
        sequence_count = RingSequence.objects.count()
        self._with_access()

        # Adjacent to the existing sequence, so it does not overlap
        response = self._validate_sequence(
            self._sequence_payload(self.series_d4, 101, 10)
        )

        self.assertEqual(response.status_code, 200, response.json())
        self.assertEqual(RingSequence.objects.count(), sequence_count)
        self.assertEqual(RingOrder.objects.count(), 1)

    def test_validate_sequence_overlapping_existing_sequence(self):
        self.create_sequence(self.series_d4, 1, 100)
        other_specification = self._create_specification(
            "Ring type B", "3", "Open", "Steel", 3.3, 0.7, 7.0, 0.17
        )
        self._with_access()

        # A series with the same prefix and number of digits prints the
        # same ring numbers, and the ring type doesn't matter
        for series, specification in [
            (self.series_d4, self.specification),
            (self.series_d4_other, self.specification),
            (self.series_d4, other_specification),
        ]:
            with self.subTest(series=series, specification=specification):
                payload = self._sequence_payload(series, 50, 10)
                payload["specification_id"] = specification.pk
                response = self._validate_sequence(payload)

                self.assertEqual(response.status_code, 400)
                self.assertIn("start_number", response.json())

    def test_validate_sequence_invalid_numbers(self):
        self._with_access()

        for start_number, quantity, field in [
            (-1, 10, "start_number"),
            (1, 0, "quantity"),
            # The end number does not fit in 4 digits
            (9000, 1001, "quantity"),
        ]:
            with self.subTest(start_number=start_number, quantity=quantity):
                response = self._validate_sequence(
                    self._sequence_payload(self.series_d4, start_number, quantity)
                )

                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.json())

    def test_validate_sequence_without_access(self):
        self._without_access()

        response = self._validate_sequence(
            self._sequence_payload(self.series_d4, 1, 100)
        )

        self.assertEqual(response.status_code, 403)

    def test_ring_order_change_and_delete_not_allowed(self):
        self._with_all_access()
        url = f"/api/ring_order/{self.order.pk}/"

        self.assertEqual(self.client.put(url, {}, format="json").status_code, 405)
        self.assertEqual(self.client.patch(url, {}, format="json").status_code, 405)
        self.assertEqual(self.client.delete(url).status_code, 405)

    def test_ring_sequence_read_only(self):
        sequence = self.create_sequence(self.series_d4, 1, 100)
        self._with_all_access()

        response = self.client.get("/api/ring_sequence/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.json()], [sequence.pk])

        response = self.client.post(
            "/api/ring_sequence/",
            self._sequence_payload(self.series_d4, 200, 10),
            format="json",
        )
        self.assertEqual(response.status_code, 405)

    def test_ring_sequence_without_order(self):
        sequence = RingSequence.objects.create(
            series=self.series_d4,
            specification=self.specification,
            start_number=1,
            end_number=100,
            **self.tracking,
        )
        self._with_access()

        response = self.client.get(f"/api/ring_sequence/{sequence.pk}/")

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()["order_id"])

    def test_ring_series_numbering_change_with_sequences(self):
        self.create_sequence(self.series_d4, 1, 100)
        create_user("userwithseriesaccess", "pwd", ["change_ringseries"])
        self.client.login(username="userwithseriesaccess", password="pwd")
        url = f"/api/ring_series/{self.series_d4.pk}/"

        response = self.client.patch(url, {"number_of_digits": 3}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("number_of_digits", response.json())

        response = self.client.patch(url, {"has_web_address": True}, format="json")
        self.assertEqual(response.status_code, 200)

    def _with_access(self):
        self.client.login(username="userwithaccess", password="pwd")

    def _with_all_access(self):
        self.client.login(username="userwithallaccess", password="pwd")

    def _without_access(self):
        self.client.login(username="userwithoutaccess", password="pwd")

    def _post_order(self, sequences):
        return self.client.post(
            "/api/ring_order/",
            data={"sequences": sequences},
            format="json",
        )

    def _validate_sequence(self, sequence):
        return self.client.post(
            "/api/ring_order/validate_sequence/",
            data=sequence,
            format="json",
        )

    def _sequence_payload(self, series, start_number, quantity):
        return {
            "series_id": series.pk,
            "specification_id": self.specification.pk,
            "start_number": start_number,
            "quantity": quantity,
        }

    def _search_results(self, term):
        response = self.client.get("/api/ring_order/", {"search": term})
        self.assertEqual(response.status_code, 200)
        return response.json()["results"]

    def test_search_matches_whole_ring_type_name_only(self):
        self._with_access()
        self.create_sequence(self.series_d4, 1, 100)

        results = self._search_results(self.specification.name)
        self.assertEqual([order["id"] for order in results], [self.order.pk])

        # A partial name or single letter must not match everything
        self.assertEqual(self._search_results("Ring type"), [])
        self.assertEqual(self._search_results("R"), [])

    def test_search_by_order_number_returns_all_its_sequences(self):
        self._with_access()
        other_specification = RingSpecification.objects.create(
            name="Size 3, steel",
            type_code=RingTypeCode.objects.create(name="3"),
            variant=RingVariant.objects.create(name="oval"),
            material=RingMaterial.objects.create(name="steel"),
            diameter=6.0,
            thickness=0.5,
            weight=0.2,
            height=5.0,
            **self.tracking,
        )
        self.create_sequence(self.series_d4, 1, 100)
        RingSequence.objects.create(
            order=self.order,
            series=self.series_d5,
            specification=other_specification,
            start_number=1,
            end_number=10,
            **self.tracking,
        )

        # Searching by ring type returns only the matching sequence
        results = self._search_results(self.specification.name)
        self.assertEqual(len(results[0]["sequences"]), 1)

        # Searching by order number returns every sequence of that order
        results = self._search_results(str(self.order.pk))
        self.assertEqual([order["id"] for order in results], [self.order.pk])
        self.assertEqual(len(results[0]["sequences"]), 2)

