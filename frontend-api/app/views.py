import re

import httpx
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

client = httpx.Client(timeout=5)


def forward(service, request):
    try:
        upstream = client.request(
            request.method,
            settings.SERVICE_URLS[service] + request.path,
            params=request.META.get("QUERY_STRING", ""),
            content=request.body,
            headers={
                "Content-Type": request.content_type or "application/json",
                "Host": request.get_host(),
            },
        )
    except httpx.RequestError:
        return JsonResponse({"detail": f"{service} service is unavailable"}, status=503)
    if upstream.status_code >= 500:
        return JsonResponse({"detail": f"{service} service returned an error"}, status=502)
    return HttpResponse(
        upstream.content,
        status=upstream.status_code,
        content_type=upstream.headers.get("content-type"),
    )


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


class ProxySchema(AutoSchema):
    def get_operation_id(self):
        return self.method.lower() + "_" + re.sub(r"\W+", "_", self.path).strip("_")


class Proxy(APIView):
    service = None
    schema = ProxySchema()

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def put(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def patch(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, **kwargs):
        return forward(self.service, request)
