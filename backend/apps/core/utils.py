from apps.cities.models import City


def resolve_city(request):
    """Resolve ?city=<slug|id> or default to the first active city. Never invents a city."""
    raw = request.query_params.get("city")
    queryset = City.objects.filter(is_active=True)
    if raw:
        if raw.isdigit():
            return queryset.filter(pk=int(raw)).first()
        return queryset.filter(slug=raw).first()
    return queryset.order_by("id").first()
