from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse
from ratelimit.decorators import ratelimit

# Anonymous users → 5/min, block if exceeded
@ratelimit(key='ip', rate='5/m', block=True)
def sensitive_view(request):
    return HttpResponse("Sensitive action allowed")

# Authenticated users → 10/min
@ratelimit(key='user', rate='10/m', block=True)
def sensitive_authenticated_view(request):
    return HttpResponse("Sensitive authenticated action allowed")
