from vercel.headers import set_headers


class VercelHeadersMiddleware:
    """
    Middleware to set Vercel headers for request processing.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Set headers for Vercel SDK
        set_headers(dict(request.headers))
        response = self.get_response(request)
        return response
