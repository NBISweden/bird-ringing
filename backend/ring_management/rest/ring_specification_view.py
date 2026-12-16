from rest_framework import viewsets, filters
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from licensing.rest.utils import DjangoProtectedModelPermissions, DynamicOrderingFilter
from .common import RingSpecificationSerializer
from ring_management.models import RingSpecification


class RingSpecificationViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [DjangoProtectedModelPermissions]

    filter_backends = [filters.SearchFilter, DynamicOrderingFilter]
    search_fields = ["name"]

    allowed_ordering = DynamicOrderingFilter.include_reverse(
        ["name"]
    )
    default_ordering = ["name"]
    ordering_tiebreaker = ["pk"]

    queryset = RingSpecification.objects.select_related(
        "type_code",
        "variant",
        "material"
    )
    serializer_class = RingSpecificationSerializer