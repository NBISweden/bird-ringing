from __future__ import annotations
from django.db import models, transaction
from django.db.models import Max, F, Window
from django.db.models.functions import RowNumber, Lower
from django.core.validators import MinLengthValidator
from django.template.defaultfilters import slugify
from django.core.exceptions import ValidationError
import hashlib
from .serializers import json_serialize
from dataclasses import dataclass
from typing import ClassVar, Tuple
import datetime
from django.utils.translation import gettext_lazy as _
from bird_ringing.models import ChangeTracking


@dataclass(frozen=True, order=True)
class MonthDay:
    month: int
    day: int

    DUMMY_YEAR: ClassVar[int] = 2000

    def __post_init__(self):
        self.as_date()

    def as_date(self, year: int | None = None) -> datetime.date:
        return MonthDay.to_dummy_date(self, year)

    def __str__(self):
        return f"{self.month:02d}-{self.day:02d}"
    

    @classmethod
    def from_date(cls, value: datetime.date) -> MonthDay:
        return cls(value.month, value.day)
    
    @staticmethod
    def to_dummy_date(
        date_or_month_day: datetime.date | MonthDay,
        year: int | None = None
    ):
        value = date_or_month_day
        year = MonthDay.DUMMY_YEAR if year is None else year
        try:
            return datetime.date(year, value.month, value.day)
        except ValueError:
            # Handle leap year by assuming 
            if value.month == 2 and value.day == 29:
                return datetime.date(year, value.month, 28)
            else:
                raise

    @staticmethod
    def get_period(
        full_period: Tuple[datetime.date, datetime.date],
        local_period: Tuple[MonthDay, MonthDay]
    ) -> Tuple[datetime.date, datetime.date]:
        (local_starts_at, local_ends_at) = local_period
        starts_at = MonthDay.get_starts_at(full_period, local_starts_at)
        ends_at = MonthDay.get_ends_at(full_period, starts_at, local_ends_at)
        return (starts_at, ends_at)

    @staticmethod
    def get_starts_at(
        full_period: Tuple[datetime.date, datetime.date],
        local_starts_at: MonthDay
    ) -> datetime.date:
        """
        Calculates the start of the local period using the assumption that the 
        length of the local period is less than or equal to one year. The period is
        assumed to begin before or within the range of the full_period.
        """

        (full_starts_at, full_ends_at) = full_period

        if local_starts_at is None:
            return full_starts_at

        early_start = local_starts_at.as_date(full_starts_at.year)
        late_start = local_starts_at.as_date(full_ends_at.year)
        if early_start >= full_starts_at and early_start <= full_ends_at:
            return early_start
        elif late_start >= full_starts_at and late_start <= full_ends_at:
            return late_start
        return early_start

    @staticmethod
    def get_ends_at(
        full_period: Tuple[datetime.date, datetime.date],
        starts_at: datetime.date,
        local_ends_at: MonthDay
    ) -> datetime.date:
        """
        Calculates the end of the local period using the assumption that the
        length of the local period is less than or equal to one year. The period is
        assumed to end after or within the range of the full_period.
        """

        (full_starts_at, full_ends_at) = full_period
        if local_ends_at is None:
            return full_ends_at

        early_end = local_ends_at.as_date(starts_at.year)

        if early_end <= starts_at or early_end <= full_starts_at:
            return local_ends_at.as_date(starts_at.year + 1)
        else:
            return early_end


class MonthDayField(models.DateField):
    description = "A month and a date intended to target any year."

    def to_python(self, value):
        if value is None or isinstance(value, MonthDay):
            return value

        value = super().to_python(value)
        if value is None:
            return value
        return MonthDay.from_date(value)

    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        if isinstance(value, datetime.date):
            return MonthDay.from_date(value)
        value = super().to_python(value)
        return MonthDay.from_date(value)

    def get_prep_value(self, value):
        if value is None:
            return None
        if isinstance(value, MonthDay):
            return value.as_date()
        else:
            value = super().get_prep_value(value)
            return MonthDay.to_dummy_date(value)

    def value_to_string(self, obj):
        value = self.value_from_object(obj)
        if value is None:
            return ""
        return str(value)


class ActorTypeChoices(models.IntegerChoices):
    PERSON = (0, _("person"))
    STATION = (1, _("station"))


class SexChoices(models.IntegerChoices):
    MALE = (1, _("male"))
    FEMALE = (2, _("female"))
    UNDISCLOSED = (3, _("undisclosed"))
    NOT_APPLICABLE = (4, _("n/a"))


class LanguageChoices(models.IntegerChoices):
    UNKNOWN = (0,  _("Unknown"))
    SV      = (1,  _("Swedish"))
    EN      = (2,  _("English"))
    SQ      = (3,  _("Albanian"))
    AR      = (4,  _("Arabic"))
    AZ      = (5,  _("Azerbaijani"))
    EU      = (6,  _("Basque"))
    BE      = (7,  _("Belarusian"))
    BS      = (8,  _("Bosnian"))
    BG      = (9,  _("Bulgarian"))
    CA      = (10, _("Catalan"))
    HR      = (11, _("Croatian"))
    CS      = (12, _("Czech"))
    DA      = (13, _("Danish"))
    NL      = (14, _("Dutch"))
    ET      = (15, _("Estonian"))
    FI      = (16, _("Finnish"))
    FR      = (17, _("French"))
    KA      = (18, _("Georgian"))
    DE      = (19, _("German"))
    EL      = (20, _("Greek"))
    HE      = (21, _("Hebrew"))
    HU      = (22, _("Hungarian"))
    IS      = (23, _("Icelandic"))
    IT      = (24, _("Italian"))
    KK      = (25, _("Kazakh"))
    LV      = (26, _("Latvian"))
    LT      = (27, _("Lithuanian"))
    MK      = (28, _("Macedonian"))
    MT      = (29, _("Maltese"))
    CNR     = (30, _("Montenegrin"))
    NO      = (31, _("Norwegian"))
    PL      = (32, _("Polish"))
    PT      = (33, _("Portuguese"))
    RO      = (34, _("Romanian"))
    RU      = (35, _("Russian"))
    SR      = (36, _("Serbian"))
    SK      = (37, _("Slovak"))
    SL      = (38, _("Slovenian"))
    ES      = (39, _("Spanish"))
    TR      = (40, _("Turkish"))
    UK      = (41, _("Ukrainian"))



class ReportStatusChoices(models.IntegerChoices):
    YES = (1, _("yes"))
    NO = (2, _("no"))
    INCOMPLETE = (3, _("incomplete"))


class ReportTypeChoices(models.IntegerChoices):
    FINAL = (1, _("final"))
    PARTIAL = (2, _("partial"))


class LicenseRoleChoices(models.IntegerChoices):
    RINGER = (1, _("ringer"))
    ASSOCIATE_RINGER = (2, _("associate ringer"))
    AFFILIATE = (3, _("affiliate"))
    COMMUNICATION = (4, _("communication"))


class LicenseStatusChoices(models.IntegerChoices):
    ACTIVE = (1, _("active"))
    PAUSED = (2, _("paused"))
    TERMINATED = (3, _("terminated"))


class DocumentTypeChoices(models.IntegerChoices):
    DOCUMENT = (1, _("document"))
    LICENSE = (2, _("license"))
    PERMIT = (3, _("permit"))


class CommunicationTypeChoices(models.IntegerChoices):
    LICENSE_DELIVERY = (1, _("license-delivery"))    
    LICENSE_UPDATE = (2, _("license-update"))
    RINGER_NOTIFICATION = (3, _("ringer-notification"))


class CommunicationStatusChoices(models.IntegerChoices):
    SENT = (1, _("sent"))
    RECEIVED = (2, _("received"))
    BOUNCED = (3, _("bounced"))
    FAILED = (4, _("failed"))


class Actor(ChangeTracking):
    """
    An Actor contains information needed to identify and communicate with an
    organization or individual related to any number of licenses.
    """

    full_name = models.CharField(max_length=2048)
    first_name = models.CharField(max_length=1024, blank=True, default="")
    last_name = models.CharField(max_length=1024, blank=True, default="")
    type = models.PositiveIntegerField(choices=ActorTypeChoices)
    sex = models.PositiveIntegerField(choices=SexChoices)
    birth_date = models.DateField(blank=True, null=True)
    birth_year = models.PositiveIntegerField(blank=True, null=True)
    language = models.PositiveIntegerField(
        choices=LanguageChoices, default=LanguageChoices.UNKNOWN
    )

    phone_number1 = models.CharField(max_length=128, blank=True, default="")
    phone_number2 = models.CharField(max_length=128, blank=True, default="")

    email = models.EmailField(max_length=2048, blank=True, default="")
    alternative_email = models.EmailField(max_length=2048, blank=True, default="")

    address = models.CharField(max_length=512, blank=True, default="")
    co_address = models.CharField(max_length=512, blank=True, default="")
    postal_code = models.CharField(max_length=64, blank=True, default="")
    city = models.CharField(max_length=256, blank=True, default="")
    country = models.CharField(max_length=256, blank=True, default="")

    description = models.TextField(blank=True, default="")

    @property
    def license_relations(self):
        return LicenseRelation.objects.filter(actor=self, license__sequence__latest=F("license"))
    
    def previous_license_relations(self):
        return LicenseRelation.objects.filter(actor=self).exclude(license__sequence__latest=F("license")).annotate(
            row_number=Window(
                expression=RowNumber(),
                partition_by=[F("license__starts_at__year"), F("license__sequence")],
                order_by=F("license__version").asc()
            )
        ).filter(row_number=1)

    def __str__(self):
        return self.full_name

class ActorDocument(ChangeTracking):
    """
    An Actor Document describes and references documents related to an
    actor. This can be documents from other issuers.
    """
    actor = models.ForeignKey(
        "Actor",
        on_delete=models.PROTECT,
        related_name="actor_documents",
    )
    data = models.BinaryField(
        null=True
    )
    reference = models.CharField(max_length=2048, blank=True, default="")

    fingerprint = models.CharField(max_length=64, blank=True, default="", db_index=True)

class LicenseSequence(ChangeTracking):
    """
    A LicenseSequence is the main element that groups a number of license
    instances together. It carries the global license number (formerly
    known as MNR, the name still used in the source data files) and the
    current status of the license sequence so that one can see which
    state it is currently in.
    """

    license_number = models.CharField(
        max_length=4, validators=[MinLengthValidator(limit_value=4)], unique=True
    )
    status = models.PositiveIntegerField(choices=LicenseStatusChoices)
    latest = models.ForeignKey("License", null=True, on_delete=models.SET_NULL, related_name='+')

    def commit(self, current, post_commit=None):
        with transaction.atomic():
            if current is None:
                raise ValueError("No current license")

            current = License.objects.get(pk=current.pk)
            previous = self.latest
            if previous is None or not previous.is_equal(current):
                last_version = License.objects.filter(sequence__license_number=self.license_number).aggregate(
                    last_version=Max("version", default=0)
                )["last_version"]
                self.latest = current.copy_to_new_version(last_version + 1)
                self.save()
            
                if callable(post_commit):
                    post_commit(self.latest, previous)
                
            return self.latest

    @property
    def current(self):
        return License.objects.filter(sequence=self, version=0).first()

    def __str__(self):
        return self.license_number


class LicenseDocument(ChangeTracking):
    """
    A License Document describes and references documents related to a
    license. This can be general documents or system generated license files.

    A license document should generally not be updated but references may be
    as long as they belong to the active license instance.
    """

    license_sequence = models.ForeignKey(
        LicenseSequence, null=True, on_delete=models.PROTECT, related_name='+'
    )
    is_permanent = models.BooleanField()
    actor = models.ForeignKey(
        Actor, on_delete=models.PROTECT, related_name="documents", null=True
    )
    type = models.PositiveIntegerField(choices=DocumentTypeChoices)
    data = models.BinaryField(
        null=True
    )  # TODO: This might not be the best solution but let's try for now
    reference = models.CharField(max_length=2048, blank=True, default="")

    fingerprint = models.CharField(max_length=64, blank=True, default="", db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["license_sequence", "actor", "type", "fingerprint"],
                condition=models.Q(is_permanent=False), # Only apply unique constraints on generated documents
                name="unique_document_per_license_sequence__actor__type__fingerprint",
            ),
        ]

    def copy(self):
        self.pk = None
        self.save()
        return self

    def __str__(self):
        type_str = DocumentTypeChoices(self.type).label
        return (
            f"doc: ({self.actor}): {self.reference}: {type_str}"
            if self.actor
            else f"doc: {self.reference}: {type_str}"
        )


class License(ChangeTracking):
    """
    A License groups all the information related to activities performed by
    any number of actors.

    Only the currently active license for a given `license_number` may be updated.

    The history of a license is important to keep so that activity can be
    tracked over time. Changes to a current license may overwrite the
    current state but when a new period begins a new license entry should
    be created in order to keep track of what happened during the last period.
    """

    version = (
        models.PositiveIntegerField()
    )
    sequence = models.ForeignKey(
        LicenseSequence, on_delete=models.PROTECT, related_name="instances"
    )
    location = models.TextField(blank=True, default="", null=False)
    description = models.TextField(blank=True, default="", null=False)
    report_status = models.PositiveIntegerField(choices=ReportStatusChoices)
    documents = models.ManyToManyField(LicenseDocument, blank=True)

    starts_at = models.DateField()
    ends_at = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["version", "sequence"], name="version-sequence-unique"
            )
        ]

    @property
    def editable(self):
        return self.version == 0
    
    def save(self, *args, **kwargs):
        if self.pk and not self.editable:
            raise ValueError(f"Only current license is editable {self.id} {self.version}")
        super().save(*args, **kwargs)

    def copy_to_new_version(
        self,
        version: int,
    ):
        base = License.objects.get(pk=self.pk)
        actor_relations = [actor_relation for actor_relation in base.actors.all()]
        documents = [document for document in base.documents.filter(is_permanent=True)]
        permissions = [permission for permission in base.permissions.all()]

        base.pk = None
        base.version = version
        base.save()

        base.documents.set(documents)
        for item in [*actor_relations, *permissions]:
            item.copy_to(license=base)

        return base
    
    def is_equal(self, other):
        return self.dump() == other.dump()

    def dump(self):
        """
        The result of the dump function is intended to be used as a way of 
        comparing versions of licenses. It should contain all relevant information
        that would change the interpretation of a license. LicenseRelations are 
        intentionally ignored when making a comparision since it generally does
        not change the license content.
        """
        return (
            self.dump_state(),
            self.dump_content()
        )
    
    def dump_state(self):
        """
        This data should include anything that is related to the ongoing daily state
        changes expected to be done to a license. Anything included here should not
        be related to the interpretation of the license or permits included in
        the license.
        """
        return (
            self.report_status,
            set((
                relation
                for relation in self.actors.values_list("actor__id", "associate_number", "role")
            )),
        )
    
    def dump_content(self):
        """
        This data should include anything that can change the interpretation of the
        license or permits included.
        """
        return (
            self.location,
            self.description,
            self.starts_at,
            self.ends_at,
            set((
                document
                for document in self.documents.filter(is_permanent=True).values_list("id", flat=True)
            )),
            set((
                permission.dump()
                for permission in self.permissions.all()
            )),
        )

    def __str__(self):
        return f"{self.sequence.license_number}:{self.version}"


class Species(ChangeTracking):
    """
    A Species describes a species that is available for licensed activities.
    """

    class Meta:
        verbose_name_plural = "Species"

    name = models.CharField(max_length=512)
    scientific_name = models.CharField(max_length=512, blank=True, default="")
    scientific_code = models.CharField(max_length=128, blank=True, default="")

    def __str__(self):
        return self.name


class LicenseRelation(ChangeTracking):
    """
    A License Relation describes the connection between an actor and a license.

    Only license relations related to a currently active license may be
    updated.

    When creating a new license for a new period the license relations should
    remain connected to the license of the previous period in order to keep
    a complete record of the actors' history. If the same relations are
    needed for the new period then new relation entries should be created.
    """

    actor = models.ForeignKey(Actor, on_delete=models.PROTECT, related_name="licenses")
    license = models.ForeignKey(
        License, on_delete=models.CASCADE, related_name="actors"
    )
    associate_number = models.CharField(
        max_length=4,
        validators=[MinLengthValidator(limit_value=4)],
        blank=True,
        default="",
    )
    role = models.PositiveIntegerField(choices=LicenseRoleChoices)

    @property
    def license_number(self):
        return self.license.sequence.license_number

    def copy_to(self, license: License):
        base = LicenseRelation.objects.get(pk=self.pk)
        base.pk = None
        base.license = license
        base.save()
        return base
    
    def clean(self):
        associate_number_is_valid = LicenseRelation.validate_associate_number(
            self.associate_number,
            self.license,
            self.actor
        )

        if not associate_number_is_valid:
            raise ValidationError({
                "associate_number": f"The associate number {self.associate_number}, is already taken."
            })

        if self.pk is not None and self.actor_id in LicenseRelation.get_locked_associate_numbers(self.license.sequence):
            previous_number = LicenseRelation.objects.filter(pk=self.pk).values_list("associate_number", flat=True).first()
            if previous_number != self.associate_number:
                raise ValidationError({
                    "associate_number": "The associate number can not be changed after a license card has been created."
                })

        return self.associate_number
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @staticmethod
    def validate_associate_number(associate_number, license, actor):
        associate_number_exists = LicenseRelation.objects.filter(
            license__sequence=license.sequence,
            associate_number=associate_number
        ).exclude(actor=actor).exists()

        return not associate_number_exists

    @staticmethod
    def get_established_associate_numbers(sequence):
        """
        Returns a mapping from actor id to the associate number the actor has
        within a license sequence. The latest committed version takes precedence
        and the current license (version 0) is used last.
        """
        relations = LicenseRelation.objects.filter(license__sequence=sequence)

        established = {}
        for actor_id, associate_number in relations.order_by("-license__version").values_list("actor_id", "associate_number"):
            established.setdefault(actor_id, associate_number)
        return established

    @staticmethod
    def get_locked_associate_numbers(sequence):
        """
        Returns a mapping from actor id to associate number for the actors whose
        number can no longer be changed in a license sequence. A number is locked
        once a license card has been created for the actor, since the number is
        printed on the card.
        """
        actors_with_license_card = set(LicenseDocument.objects.filter(
            license_sequence=sequence,
            type=DocumentTypeChoices.LICENSE,
        ).values_list("actor_id", flat=True))
        return {
            actor_id: associate_number
            for actor_id, associate_number in LicenseRelation.get_established_associate_numbers(sequence).items()
            if actor_id in actors_with_license_card
        }

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["actor", "role", "license"],
                name="unique-actors-for-role-and-license",
            ),
            models.UniqueConstraint(
                fields=["associate_number", "license"], name="unique-associate-number-for-license"
            ),
        ]


class LicenseCommunication(ChangeTracking):
    """
    A License Communication keeps track of communication related to licenses
    made by the system or triggered by users of the system.
    """

    actor = models.ForeignKey(
        Actor, on_delete=models.PROTECT, related_name="communication"
    )
    license = models.ForeignKey(
        License, on_delete=models.CASCADE, related_name="communication"
    )
    type = models.PositiveIntegerField(choices=CommunicationTypeChoices)
    status = models.PositiveIntegerField(choices=CommunicationStatusChoices)
    note = models.CharField(max_length=512, blank=True, default="")

    class Meta:
        ordering = ["-created_at", "-pk"]
    

class LicensePermissionType(ChangeTracking):
    """
    A License Permission Type describes a permission or activity that
    can be granted to a license.
    """

    name = models.CharField(max_length=512)
    description = models.TextField(blank=True, default="")

    def __str__(self):
        return self.name


class LicensePermissionProperty(ChangeTracking):
    """
    A license permission property is a property that can be assigned
    to a license permission in order to further specify the intent.

    The idea is to use this for properties that can be enumerated or
    be treated as boolean properties where an assigned property
    means that the property applies to the current permission.

    A LicensePermissionProperty without a related_type is considered
    a general property and may be assigned to any permission.
    """

    related_type = models.ForeignKey(
        LicensePermissionType, on_delete=models.CASCADE, blank=True, null=True
    )
    name = models.CharField(max_length=512)
    description = models.TextField(blank=True, default="")

    def __str__(self):
        return self.name


class LicensePermission(ChangeTracking):
    """
    A License Permission is a permission or activity assigned to a specific
    license including additional details related to the activity and license.

    Only a license permission related to a currently active license may be
    updated.

    When creating a new license for a new period the license permission should
    remain connected to the license of the previous period in order to keep
    a complete record of the activity history. If the same permission or
    activity is needed for the new period then a new license permission should be
    created.
    """

    type = models.ForeignKey(LicensePermissionType, on_delete=models.PROTECT)
    license = models.ForeignKey(
        License, on_delete=models.CASCADE, related_name="permissions"
    )
    location = models.TextField(blank=True, default="")
    description = models.TextField(blank=True, default="")
    species_list = models.ManyToManyField(Species, blank=True)
    properties = models.ManyToManyField(LicensePermissionProperty, blank=True)

    starts_at = MonthDayField(blank=True, null=True)
    ends_at = MonthDayField(blank=True, null=True)

    @property
    def period(self):
        return MonthDay.get_period(
            (self.license.starts_at, self.license.ends_at),
            (self.starts_at, self.ends_at)
        )

    @period.setter
    def period(self, period: list[datetime.date]):
        self.starts_at = MonthDay.from_date(period[0])
        self.ends_at = MonthDay.from_date(period[1])

    def copy_to(self, license: License):
        base = LicensePermission.objects.get(pk=self.pk)
        properties = list(base.properties.all())
        species_list = list(base.species_list.all())
        base.pk = None
        base.license = license
        base.save()
        base.properties.set(properties)
        base.species_list.set(species_list)
        return base
    
    def dump(self):
        return (
            self.type.id,
            self.location,
            self.description,
            self.starts_at,
            self.ends_at,
            tuple((
                species
                for species in self.species_list.order_by("id").values_list("id", flat=True)
            )),
            tuple((
                prop
                for prop in self.properties.order_by("id").values_list("id", flat=True)
            ))
        )
    
    class Meta:
        ordering = ["pk"]


class PermitDnr(ChangeTracking):
    """
    Stores the DNR (diarienummer) value used for permit rendering.
    Selection logic:
      - choose a row where starts_at <= date <= ends_at and is_active=True
      - if multiple match, pick the most recent (largest starts_at, then created_at)
      - if none match: error (permit must not be created)
    """

    dnr_number = models.CharField(max_length=64)  # keep it generic for now
    starts_at = models.DateField()
    ends_at = models.DateField()
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        constraints = [
            # ensure starts_at itself is unique to avoid ambiguity
            models.UniqueConstraint(
                fields=["starts_at"],
                name="unique_permit_dnr_starts_at",
            ),
        ]
        indexes = [
            models.Index(fields=["is_active", "starts_at", "ends_at"]),
        ]

    def __str__(self):
        return f"{self.dnr_number} ({self.starts_at}-{self.ends_at})"


class LocationPresetGroup(ChangeTracking):
    name = models.CharField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique-name"
            )
        ]

    def __str__(self):
        return self.name

class LocationPreset(ChangeTracking):
    name = models.CharField()
    group = models.ForeignKey(LocationPresetGroup, on_delete=models.PROTECT, related_name="items")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "group",
                name="unique-name-within-group"
            )
        ]

    def __str__(self):
        return self.name


class ImportModelManager(models.Manager):
    def get_updated_or_create_item(self, **kwargs):
        key = self.model.get_key(**kwargs)
        fingerprint = self.get_fingerprint(kwargs)
        item_model = self.get_item_model()
        try:
            item_import = self.get(key=key)
            item = item_import.item
            if item_import.fingerprint != fingerprint:
                for field, value in kwargs.items():
                    setattr(item, field, value)
                item.save()
                item_import.fingerprint = fingerprint
                item_import.save()
            return (item_import, False)

        except self.model.DoesNotExist:
            item = item_model.objects.create(**kwargs)
            item_import = self.create(key=key, item=item, fingerprint=fingerprint)
            return (item_import, True)

    def get_or_create_item(self, **kwargs):
        key = self.model.get_key(**kwargs)
        item_model = self.get_item_model()
        try:
            item_import = self.get(key=key)
            return (item_import, False)

        except self.model.DoesNotExist:
            item = item_model.objects.create(**kwargs)
            item_import = self.create(
                key=key, item=item, fingerprint=self.get_fingerprint(kwargs)
            )
            return (item_import, True)

    def get_fingerprint(self, data):
        fingerprint = hashlib.sha1()
        fingerprint.update(json_serialize(data).encode(encoding="utf8"))
        return fingerprint.hexdigest()

    def get_item_model(self):
        item_field = self.model._meta.get_field("item")
        return item_field.remote_field.model
    
    def get_key(self):
        raise NotImplementedError("ImportModelManager.get_key")


class ImportTracking(models.Model):
    key = models.CharField(max_length=1024, unique=True, blank=False, null=False)
    fingerprint = models.CharField(max_length=40, null=True)
    objects = ImportModelManager()

    class Meta:
        abstract = True

    def __str__(self):
        return self.key


class ActorImport(ImportTracking):
    item = models.ForeignKey(Actor, on_delete=models.CASCADE)

    @staticmethod
    def get_key(**actor):
        birth_date = actor.get("birth_date")
        birth_year = actor.get("birth_year")
        type = actor["type"]
        full_name = actor["full_name"]
        year = birth_year or (birth_date.year if birth_date else None)
        return slugify(f"{type} {full_name} {year}")


class SpeciesImport(ImportTracking):
    item = models.ForeignKey(Species, on_delete=models.CASCADE)

    @staticmethod
    def get_key(**species):
        scientific_code = species["scientific_code"]
        scientific_name = species["scientific_name"]
        return slugify(f"{scientific_code} {scientific_name}")


class LicenseSequenceImport(ImportTracking):
    item = models.ForeignKey(LicenseSequence, on_delete=models.CASCADE)

    @staticmethod
    def get_key(**license):
        license_number = license["license_number"]
        return slugify(license_number)


class LicenseImportModelManager(ImportModelManager):
    def get_or_commit(self, license, context, post_commit=None):
        key = self.model.get_context_key(license, context)
        try:
            item_import = self.get(key=key)
            return (item_import, False)
        
        except self.model.DoesNotExist:
            item = license.sequence.commit(license, post_commit)
            try:
                item_import = self.get(item=item)
                return (item_import, False)
            except self.model.DoesNotExist:
                item_import = self.register(item, key)
                return (item_import, True)

    def register(self, item, key):
        item_import = self.create(
            key=key,
            item=item,
            fingerprint=self.get_fingerprint({
                "license_number": item.sequence.license_number,
                "version": item.version
            })
        )
        return item_import


class LicenseImport(ImportTracking):
    item = models.ForeignKey(License, on_delete=models.CASCADE)
    objects = LicenseImportModelManager()

    @staticmethod
    def get_key(**license_data):
        license_number = license_data["sequence"].license_number
        return slugify(f"{license_number}")
    
    @staticmethod
    def get_context_key(lic, context=None):
        key = LicenseImport.get_key(
            sequence=lic.sequence,
        )
        return f"{key}-{context}"
