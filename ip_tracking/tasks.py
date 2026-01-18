from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import RequestLog, SuspiciousIP

@shared_task
def detect_suspicious_ips():
    one_hour_ago = timezone.now() - timedelta(hours=1)
    logs = RequestLog.objects.filter(timestamp__gte=one_hour_ago)

    # Count requests per IP
    ip_counts = {}
    for log in logs:
        ip_counts[log.ip_address] = ip_counts.get(log.ip_address, 0) + 1

    # Check for suspicious paths
    sensitive_paths = ['/admin', '/login']

    for log in logs:
        ip = log.ip_address
        if ip_counts[ip] > 100 or log.path in sensitive_paths:
            SuspiciousIP.objects.get_or_create(
                ip_address=ip,
                defaults={'reason': f"High requests or sensitive path: {log.path}"}
            )
