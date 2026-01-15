"""
Custom middleware for RepoGraph.
"""

from django.core.cache import cache
from django.http import JsonResponse
import time


class RateLimitMiddleware:
    """
    Rate limiting middleware to prevent abuse.
    Limits requests to 10 per minute per IP address.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit = 10  # requests per minute
        self.window = 60  # seconds
    
    def __call__(self, request):
        # Get client IP
        ip = self.get_client_ip(request)
        
        # Create cache key
        cache_key = f"rate_limit:{ip}"
        
        # Get current request count
        request_count = cache.get(cache_key, 0)
        
        if request_count >= self.rate_limit:
            return JsonResponse(
                {
                    'error': 'Rate limit exceeded',
                    'message': f'Maximum {self.rate_limit} requests per minute allowed'
                },
                status=429
            )
        
        # Increment counter
        if request_count == 0:
            cache.set(cache_key, 1, self.window)
        else:
            cache.incr(cache_key)
        
        response = self.get_response(request)
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
