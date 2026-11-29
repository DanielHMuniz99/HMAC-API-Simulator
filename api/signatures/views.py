import json

from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_GET, require_POST

from .services import generate_jwt


@require_GET
def csrf(request):
    return JsonResponse({"csrfToken": get_token(request)})


@require_POST
def generate(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Body inválido. Envie um JSON."}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({"error": "Body inválido. Envie um objeto JSON."}, status=400)

    jwt = generate_jwt(
        secret=str(data.get("secret", "")),
        api_key=str(data.get("apiKey", "")),
        method=str(data.get("method", "")),
        endpoint=str(data.get("endpoint", "")),
        body=str(data.get("body", "")),
    )
    return JsonResponse({"jwt": jwt})
