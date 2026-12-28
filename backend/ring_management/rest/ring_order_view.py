from django.db.models import Prefetch, Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from licensing.rest.utils import DjangoProtectedModelPermissions, DynamicOrderingFilter, StandardResultsSetPagination
from .common import RingOrderSerializer, RingSequenceSerializer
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

    @action(detail=False, methods=["post"])
    def validate_sequence(self, request):
        """
        Checks one sequence the same way as when an order is created,
        including overlaps with sequences already in the database, without
        saving anything. This lets the pre-order form show errors when a
        sequence is added, not only when the order is created. Overlaps
        between the sequences of a pre-order are checked by the form.
        """
        serializer = RingSequenceSerializer(
            data=request.data, context=self.get_serializer_context()
        )
        serializer.is_valid(raise_exception=True)
        return Response({})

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