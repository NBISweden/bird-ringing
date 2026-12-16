from rest_framework import viewsets, filters
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from licensing.rest.utils import DjangoProtectedModelPermissions, DynamicOrderingFilter
from .common import RingSeriesSerializer
from ring_management.models import RingSeries


class RingSeriesViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [DjangoProtectedModelPermissions]

    filter_backends = [filters.SearchFilter, DynamicOrderingFilter]
    search_fields = ["prefix"]

    allowed_ordering = DynamicOrderingFilter.include_reverse(
        ["prefix", "number_of_digits"]
    )
    default_ordering = ["prefix", "number_of_digits"]
    ordering_tiebreaker = ["pk"]

    queryset = RingSeries.objects.select_related("color")
    serializer_class = RingSeriesSerializer