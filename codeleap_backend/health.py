# codeleap_backend/health.py
from django.http import JsonResponse
from django.utils import timezone
import os

def healthz(request):
    return JsonResponse({
        "status": "ok",
        "time": timezone.now().isoformat(),
        "app": "codeleap-backend",
        "env": os.getenv("ENV", "prod" if not os.getenv("DEBUG") else "dev"),
    })
