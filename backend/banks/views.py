from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend

from banks.models import Bank
from banks.serializers import BankListSerializer, BankDetailSerializer
from banks.pagination import BankPagination
from rest_framework.permissions import IsAuthenticated


from banks.services.egov_parser import run_bank_parsing


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def parse_banks_view(request):
    try:
        created, updated = run_bank_parsing()
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=500
        )

    return Response({
        "created": created,
        "updated": updated,
    })


class BankListView(generics.ListAPIView):
    queryset = Bank.objects.all().order_by("name")
    serializer_class = BankListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = BankPagination

    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_fields = ("status",)
    search_fields = ("name", "bin")
    ordering_fields = ("name", "bin")


class BankDetailView(generics.RetrieveAPIView):
    queryset = Bank.objects.all()
    serializer_class = BankDetailSerializer
    permission_classes = [IsAuthenticated]