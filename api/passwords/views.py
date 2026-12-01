import json
import logging
import re
import sqlite3
from http.client import HTTPException
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .rate_limit import seconds_until_allowed


logger = logging.getLogger(__name__)
MAX_RESPONSE_SIZE = 256 * 1024


@never_cache
@require_POST
def password_range(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Envie um JSON válido."}, status=400)

    if (
        not isinstance(data, dict)
        or set(data) != {"prefix"}
        or not isinstance(data["prefix"], str)
        or not re.fullmatch(r"[0-9a-fA-F]{5}", data["prefix"])
    ):
        return JsonResponse({"error": "Informe somente um prefixo hexadecimal de 5 caracteres."}, status=400)

    try:
        retry_after = seconds_until_allowed()
    except sqlite3.Error:
        logger.error("Não foi possível aplicar o limite de consultas de senhas vazadas.")
        return JsonResponse({"error": "Não foi possível verificar o limite de consultas. Tente novamente."}, status=503)

    if retry_after:
        response = JsonResponse(
            {"error": "Limite global atingido. Aguarde um instante e tente novamente."},
            status=429,
        )
        response["Retry-After"] = str(retry_after)
        return response

    upstream = Request(
        f"https://api.pwnedpasswords.com/range/{data['prefix'].upper()}",
        headers={"Add-Padding": "true", "User-Agent": "HMAC-API-Simulator"},
    )
    try:
        with urlopen(upstream, timeout=8) as response:
            content = response.read(MAX_RESPONSE_SIZE + 1)
        if not content or len(content) > MAX_RESPONSE_SIZE:
            logger.warning("Resposta inválida do serviço de senhas vazadas.")
            return JsonResponse({"error": "Resposta inválida do serviço de senhas vazadas."}, status=502)
        hashes = content.decode("ascii")
    except (URLError, OSError, HTTPException, UnicodeDecodeError):
        logger.warning("Não foi possível consultar o serviço de senhas vazadas.")
        return JsonResponse({"error": "Não foi possível consultar o serviço de senhas vazadas."}, status=502)

    return JsonResponse({"hashes": hashes})
