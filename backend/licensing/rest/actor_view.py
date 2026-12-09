import logging
from rest_framework import serializers, viewsets, filters
from django.db import models, transaction
from django.db.models.functions import Coalesce, NullIf, Trim
from django.contrib.postgres.aggregates import StringAgg
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.parsers import MultiPartParser
from licensing.models import (
    Actor,
    ActorDocument,
    ActorTypeChoices,
    SexChoices,
    LanguageChoices,
    LicenseRoleChoices,
    LicenseRelation,
    LicenseCommunication,
)
from .utils import ( 
    NameBasedChoiceField, 
    ValueListMixin, 
    DjangoProtectedModelPermissions, 
    DynamicOrderingFilter, 
    IdSelectionFilter, 
    StandardResultsSetPagination,
    detect_content_type,
)

from django.shortcuts import get_object_or_404
from django.http import FileResponse
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import serializers, status
from io import BytesIO

logger = logging.getLogger(__name__)


class ActorLicenseRelationSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(
        choices=LicenseRoleChoices, source="get_role_display"
    )
    version = serializers.IntegerField(source="license.version", read_only=True)
    starts_at = serializers.DateField(source="license.starts_at", read_only=True)
    ends_at = serializers.DateField(source="license.ends_at", read_only=True)
    communication_status = serializers.SerializerMethodField(read_only=True)
    communication_type = serializers.SerializerMethodField(read_only=True)


    class Meta:
        model = LicenseRelation
        fields = ["license_id", "role", "license_number", "associate_number", "version", "starts_at", "ends_at", "communication_status", "communication_type"]

    def get_communication_status(self, obj):  
        license_communication = LicenseCommunication.objects.filter(license=obj.license, actor=obj.actor).first()
        if license_communication:
            return license_communication.get_status_display()
        return None
    
    def get_communication_type(self, obj):
        license_communication = LicenseCommunication.objects.filter(license=obj.license, actor=obj.actor).first()
        if license_communication:
            return license_communication.get_type_display()
        return None

class ActorDocumentSerializer(serializers.ModelSerializer):
    actor = serializers.CharField(source="actor.full_name", read_only=True)
    actor_id = serializers.IntegerField(source="actor.id", read_only=True)

    class Meta:
        model = ActorDocument
        fields=["id", "actor", "actor_id", "reference"]

class ActorSerializer(serializers.ModelSerializer):
    type = NameBasedChoiceField(choices=ActorTypeChoices)
    sex = NameBasedChoiceField(choices=SexChoices)
    language = NameBasedChoiceField(choices=LanguageChoices, required=False)
    license_relations = ActorLicenseRelationSerializer(
        many=True, read_only=True
    )
    actor_documents = ActorDocumentSerializer(many=True, read_only=True)
    created_by = serializers.HiddenField(default=serializers.CurrentUserDefault())
    updated_by = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Actor
        fields = [
            "id",
            "full_name",
            "first_name",
            "last_name",
            "type",
            "sex",
            "birth_date",
            "birth_year",
            "language",
            "phone_number1",
            "phone_number2",
            "email",
            "alternative_email",
            "address",
            "co_address",
            "postal_code",
            "city",
            "country",
            "description",
            "actor_documents",
            "license_relations",
            "updated_at",
            "created_by",
            "updated_by",
        ]


class ActorDetailSerializer(ActorSerializer):
    previous_license_relations = ActorLicenseRelationSerializer(
        many=True, read_only=True
    )

    class Meta:
        model = Actor
        fields = [
            *ActorSerializer.Meta.fields,
            "previous_license_relations",
        ]


class ActorViewSet(viewsets.ModelViewSet, ValueListMixin):
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [DjangoProtectedModelPermissions]

    queryset = Actor.objects.all()
    serializer_class = ActorSerializer
    filter_backends = [filters.SearchFilter, DynamicOrderingFilter, IdSelectionFilter]
    search_fields = [
        "email",
        "alternative_email",
        "full_name",
        "first_name",
        "last_name",
        "city",
        "type_label",
        "license_role_label",
        "license_numbers",
    ]
    pagination_class = StandardResultsSetPagination

    allowed_ordering = DynamicOrderingFilter.include_reverse(
        [
            "full_name",
            "city",
            "country",
            "email",
            "alternative_email",
            "first_name",
            "last_name",
            "type",
            "updated_at",
            "ordering_name",
        ]
    )
    default_ordering = ["full_name", "city", "country"]

    def get_available_value_ids(self):
        return {
            "email": "email",
            "full_name": "full_name",
        }

    def get_queryset(self):
        actor_type_label = models.Case(
            *[
                models.When(type=value, then=models.Value(str(label)))
                for value, label in ActorTypeChoices.choices
            ],
            output_field=models.CharField(),
            default=models.Value(""),
        )

        latest_license_relation = LicenseRelation.objects.filter(
            license__sequence__latest=models.F("license"),
            actor=models.OuterRef("pk"),
        )

        license_role_label = models.Case(
            *[
                models.When(role=value, then=models.Value(str(label)))
                for value, label in LicenseRoleChoices.choices
            ],
            output_field=models.CharField()
        )

        return self.queryset.annotate(
            type_label=actor_type_label,
            ordering_name=Coalesce(
                NullIf(Trim(models.F("last_name")), models.Value("")),
                models.F("full_name"),
            ),
            license_role_label=models.Subquery(
                latest_license_relation.annotate(
                    role_label=license_role_label
                ).values("actor").annotate(
                    roles_string=StringAgg("role_label", delimiter=", ")
                ).values("roles_string")[:1]
            ),
            license_numbers=models.Subquery(
                latest_license_relation.values("actor").annotate(
                    numbers=StringAgg("license__sequence__license_number", delimiter=', ')
                ).values("numbers")[:1]
            ),
        ).all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ActorDetailSerializer
        return super().get_serializer_class()

    @action(
        detail=True,
        methods=["get"],
        url_path=r"document-download/(?P<document_id>[0-9]+)"
    )
    def document_download(self, request, pk=None, document_id=None):
        actor = self.get_object()
        document = get_object_or_404(
            actor.actor_documents.all(),
            pk=document_id,
        )

        if not document.data:
            return Response(
                {"detail": "Document is missing file data."},
                status=status.HTTP_409_CONFLICT,
            )

        file_data = bytes(document.data)
        content_type = detect_content_type(file_data)

        return FileResponse(
            BytesIO(file_data),
            as_attachment=False,
            filename=document.reference or f"document-{document.pk}",
            content_type=content_type,
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="document-upload",
        parser_classes=[MultiPartParser],
    )
    def document_upload(self, request, pk=None):
        actor = self.get_object()

        uploaded_file = request.FILES.get("file")

        if uploaded_file is None:
            return Response(
                {"detail": "No file provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        file_data = uploaded_file.read()

        if detect_content_type(file_data) is None:
            return Response(
                {"detail": "Only PDF, JPEG and PNG files are supported."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            document = ActorDocument.objects.create(
                actor=actor,
                reference=uploaded_file.name,
                data=file_data,
                created_by=request.user,
                updated_by=request.user,
            )

        return Response(
            {
                "id": document.id,
                "actor_id": document.actor_id,
                "reference": document.reference,
            },
            status=status.HTTP_201_CREATED,
        )