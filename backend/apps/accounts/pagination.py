"""Standard pagination classes for the Day 0 API contract."""
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Default page-number pagination (page_size=20, max_page_size=50)."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 50
