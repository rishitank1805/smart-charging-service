from uuid import UUID

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response

from .client import authorize_site_access
from .models import Session
from .serializers import ChargingSessionSerializer


@api_view(["GET", "POST"])
@permission_classes([])
def list_or_create_charging_sessions(request: Request, site: UUID) -> Response:
    authorize_site_access(request, site, write=request.method == "POST")
    if request.method == "GET":
        records = Session.objects.filter(site=site).order_by("timestamp", "id")
        return Response(ChargingSessionSerializer(records, many=True).data)
    if not isinstance(request.data, dict):
        raise ValidationError("Object required")
    serializer = ChargingSessionSerializer(data={**request.data, "site": str(site)})
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)
