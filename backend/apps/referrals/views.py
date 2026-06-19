"""Referral views: organisation directory, services, referral requests, GeoJSON map."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsCaseOfficerOrAbove
from .models import Organisation, ReferralRequest, Service
from .serializers import OrganisationSerializer, ReferralRequestSerializer, ServiceSerializer


class OrganisationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Organisation.objects.filter(is_active=True, is_deleted=False).prefetch_related("services")
    serializer_class = OrganisationSerializer
    permission_classes = [AllowAny]
    filterset_fields = ["org_type", "settlement_zone", "is_24hr"]
    search_fields = ["name", "description", "address"]
    pagination_class = None

    @action(detail=False, methods=["get"], url_path="map")
    def map_geojson(self, request):
        qs = self.get_queryset()
        # optional filters via query params
        org_type = request.query_params.get("org_type")
        is_24hr = request.query_params.get("is_24hr")
        if org_type:
            qs = qs.filter(org_type=org_type)
        if is_24hr is not None:
            qs = qs.filter(is_24hr=is_24hr.lower() == "true")

        features = []
        for org in qs:
            if org.latitude is None or org.longitude is None:
                continue
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [float(org.longitude), float(org.latitude)]},
                "properties": {
                    "id": org.id,
                    "name": org.name,
                    "org_type": org.org_type,
                    "settlement_zone": org.settlement_zone,
                    "phone": org.phone,
                    "is_24hr": org.is_24hr,
                    "services": [s.service_name for s in org.services.all()],
                },
            })

        return Response({"status": "success", "data": {"type": "FeatureCollection", "features": features}})


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.all().select_related("organisation")
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]
    filterset_fields = ["is_free", "organisation__org_type", "organisation__settlement_zone"]
    pagination_class = None


class ReferralRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ReferralRequestSerializer
    permission_classes = [IsAuthenticated, IsCaseOfficerOrAbove]
    filterset_fields = ["status", "organisation", "case"]
    ordering_fields = ["created_at", "responded_at"]

    def get_queryset(self):
        return ReferralRequest.objects.select_related("case", "organisation", "service").all()

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)
