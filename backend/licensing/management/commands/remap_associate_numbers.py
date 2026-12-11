from django.core.management.base import BaseCommand
from licensing.models import LicenseRelation
from django.db import transaction
from django.conf import settings
from django.db.models.functions import Length
import csv
import logging


logger = logging.getLogger(__name__)


DEFAULT_NUMBER_FORMAT = "{value:04d}"


def transform_digits(associate_number: str, number_format: str = DEFAULT_NUMBER_FORMAT):
    value = int(associate_number)
    return number_format.format(value=value)


def map_prefixed_associate(associate_number: str, prefix: str = "R", number_format: str = DEFAULT_NUMBER_FORMAT):
    if associate_number.startswith(prefix):
        return transform_digits(associate_number[1:], number_format)
    else:
        raise ValueError(f"Associate number {associate_number} does not include the prefix {prefix}.")


def map_associate_number(associate_number: str, value_map: dict):
    try:
        value = value_map[associate_number]
        return value
    except KeyError as e:
        raise ValueError(f"No matching value for {associate_number}") from e


class Command(BaseCommand):
    help = "Remap associate numbers"

    def add_arguments(self, parser):
        parser.add_argument(
            "--number_format",
            type=str,
            default=None
        )
        parser.add_argument(
            "--associate_number_map",
            type=str,
            default=None
        )
        parser.add_argument(
            "--prefixes", type=str
        )

    def handle(self, *args, **options):
        associate_number_map_path = options.get("associate_number_map")
        associate_number_map = (
            self.load_map(associate_number_map_path)
            if associate_number_map_path
            else None
        )
        number_format = (
            options.get("number_format")
            if options.get("number_format")
            else DEFAULT_NUMBER_FORMAT
        )
        prefix_list = [
            prefix.strip()
            for prefix in (options["prefixes"].split(",") if options.get("prefixes") else [])
            if prefix.strip()
        ]
        mappers = self.get_mappers(
            number_format,
            associate_number_map,
            prefix_list
        )
        with transaction.atomic():
            for relation in LicenseRelation.objects.all():
                associate_number = None

                for mapper in mappers:
                    try:
                        associate_number = mapper(relation.associate_number)
                    except ValueError:
                        pass

                if associate_number is not None:
                    if associate_number != relation.associate_number:
                        logger.warning(f"Change: {relation.associate_number} -> {associate_number}")
                        relation.associate_number = associate_number
                        relation.save()

    def get_mappers(self, number_format: str, associate_number_map: dict | None, prefixes: list[str]):
        return (
            *((lambda an: map_associate_number(an, associate_number_map),) if associate_number_map else tuple()),
            lambda an: transform_digits(an, number_format),
            *(
                lambda an: map_prefixed_associate(an, prefix, number_format)
                for prefix in prefixes
            )
        )

    def load_map(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return {
                row["source"]: row["target"]
                for row in reader
            }