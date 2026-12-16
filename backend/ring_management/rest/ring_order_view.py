from django.db.models import Prefetch, Q
from rest_framework import viewsets
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from licensing.rest.utils import DjangoProtectedModelPermissions, DynamicOrderingFilter, StandardResultsSetPagination
from .common import RingOrderSerializer
from .ring_sequence_view import ring_sequence_queryset
from ring_management.models import RingOrder


class RingOrderViewSet(viewsets.ModelViewSet):
    """
    Ring orders can only be created and read. Changing the status of their
    sequences is handled separately.
    """
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [DjangoProtectedModelPermissions]
    http_method_names = ["get", "post", "head", "options"]

    queryset = RingOrder.objects.prefetch_related(
        Prefetch("sequences", queryset=ring_sequence_queryset)
    )
    serializer_class = RingOrderSerializer
    filter_backends = [DynamicOrderingFilter]
    pagination_class = StandardResultsSetPagination
    allowed_ordering = DynamicOrderingFilter.include_reverse(["id", "created_at"])
    default_ordering = ["id"]

    MAX_ORDER_ID = 2**31 - 1  # Postgres integer limit

    def get_queryset(self):
        search = self.request.query_params.get("search", "").strip()
        if not search:
            return super().get_queryset()
        order_matches = Q(sequences__specification__name__iexact=search) | Q(
            sequences__series__prefix__iexact=search
        )
        sequence_matches = Q(specification__name__iexact=search) | Q(
            series__prefix__iexact=search
        )
        if search.isdecimal():
            try:
                order_id = int(search)
            except ValueError:
                order_id = None

            if order_id is not None and order_id <= self.MAX_ORDER_ID:
                order_matches |= Q(id=order_id)
                sequence_matches |= Q(order_id=order_id) 
        
        return (
            RingOrder.objects.filter(order_matches)
            .distinct()
            .prefetch_related(
                Prefetch(
                    "sequences",
                    queryset=ring_sequence_queryset.filter(sequence_matches),
                )
            )
        )