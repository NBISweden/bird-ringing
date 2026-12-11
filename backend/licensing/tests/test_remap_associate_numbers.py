from django.test import TestCase
from licensing import models
from unittest.mock import mock_open, patch
from django.contrib.auth.models import User
from licensing.management.commands.remap_associate_numbers import Command
import os


class TestRemapAssociateNumbers(TestCase):
    def setUp(self):
        self.current_user = User.objects.create(username="importer_user")
        sequence = models.LicenseSequence.objects.create(
            license_number="0001",
            created_by=self.current_user,
            updated_by=self.current_user,
            status=models.LicenseStatusChoices.ACTIVE,
        )
        self.license = models.License.objects.create(
            created_by=self.current_user,
            updated_by=self.current_user,
            version=0,
            sequence=sequence,
            location="A place",
            description="A description",
            report_status=models.ReportStatusChoices.YES,
            starts_at="2025-01-01",
            ends_at="2026-01-01",
        )
        self.actors = [
            models.Actor.objects.create(
                created_by=self.current_user,
                updated_by=self.current_user,
                type=models.ActorTypeChoices.PERSON,
                birth_date="1990-01-01",
                birth_year="1990",
                full_name=full_name,
                first_name=full_name.split(" ")[0],
                last_name=full_name.split(" ")[1],
                sex=models.SexChoices.UNDISCLOSED,
                email="",
                description="",
            )
            for full_name in [
                "Anders Andersson",
                "Ture Andersson",
                "Anna-Lisa Andersson",
                "Pia Andersson",
                "Petter Andersson",
                "Greta Andersson"
            ]
        ]

    @patch("builtins.open", new_callable=mock_open, read_data="source,target\nR000,0000\nADR1,0001")
    def test_load_map(self, mocked_open):
        cmd = Command()
        result = cmd.load_map("test_file.csv")

        mocked_open.assert_called_once_with("test_file.csv", "r", encoding="utf-8")
        self.assertEqual(
            result,
            {
                "R000": "0000",
                "ADR1": "0001"
            }
        )

    @patch("builtins.open", new_callable=mock_open, read_data="source,target\nR000,0000\nADR1,0001")
    def test_remap_with_map(self, mocked_open):
        initial_associate_numbers = ["R000", "ADR1"]
        for actor, associate_number in zip(self.actors, initial_associate_numbers):
            models.LicenseRelation.objects.create(
                created_by=self.current_user,
                updated_by=self.current_user,
                license=self.license,
                associate_number=associate_number,
                actor=actor,
                role=models.LicenseRoleChoices.ASSOCIATE_RINGER
            )

        current_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }
        self.assertEqual(
            current_associate_numbers,
            set(initial_associate_numbers),
            "Associate numbers are created correctly"
        )

        cmd = Command()
        cmd.handle(associate_number_map="test_file.csv")

        updated_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }
        self.assertEqual(
            updated_associate_numbers,
            {"0000", "0001"},
            "Associate numbers are updated correctly"
        )

    def test_remap_with_number_format(self):
        initial_associate_numbers = ["0000", "0001"]
        for actor, associate_number in zip(self.actors, initial_associate_numbers):
            models.LicenseRelation.objects.create(
                created_by=self.current_user,
                updated_by=self.current_user,
                license=self.license,
                associate_number=associate_number,
                actor=actor,
                role=models.LicenseRoleChoices.ASSOCIATE_RINGER
            )

        current_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }
        self.assertEqual(
            current_associate_numbers,
            set(initial_associate_numbers),
            "Associate numbers are created correctly"
        )

        cmd = Command()
        cmd.handle(number_format="B{value:03d}")

        updated_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }
        self.assertEqual(
            updated_associate_numbers,
            {"B000", "B001"},
            "Associate numbers are updated using the number format"
        )

    
    def test_remap_with_prefixes(self):
        initial_associate_numbers = ["A000", "A001", "B000", "B001", "AB00", "AB01"]
        for actor, associate_number in zip(self.actors, initial_associate_numbers):
            models.LicenseRelation.objects.create(
                created_by=self.current_user,
                updated_by=self.current_user,
                license=self.license,
                associate_number=associate_number,
                actor=actor,
                role=models.LicenseRoleChoices.ASSOCIATE_RINGER
            )
        
        current_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }

        self.assertEqual(
            current_associate_numbers,
            set(initial_associate_numbers),
            "Associate numbers are created correctly"
        )
        
        cmd = Command()
        cmd.handle(prefixes="A")

        updated_associate_numbers = {
            relation.associate_number
            for relation in models.LicenseRelation.objects.all()
        }
        self.assertEqual(
            updated_associate_numbers,
            {"0000", "0001", "B000", "B001", "AB00", "AB01"},
            "Only associate numbers with matching prefixes are updated"
        )