from django.http import HttpResponseForbidden
from django.core.cache import cache
from ipgeolocation import IpGeolocation
from .models import RequestLog, BlockedIP

geo = IpGeolocation()

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip_address = request.META.get('REMOTE_ADDR')
        path = request.path

        # 🔒 Blocked IPs
        if BlockedIP.objects.filter(ip_address=ip_address).exists():
            return HttpResponseForbidden("Access denied")

        # 🌍 Geolocation (cached 24h)
        cache_key = f"geo_{ip_address}"
        location = cache.get(cache_key)

        if not location:
            try:
                location = geo.lookup(ip_address)
                cache.set(cache_key, location, 86400)
            except Exception:
                location = {}

        country = location.get('country_name')
        city = location.get('city')

        # 📝 Log request
        RequestLog.objects.create(
            ip_address=ip_address,
            path=path,
            country=country,
            city=city
        )

        response = self.get_response(request)
        return response
