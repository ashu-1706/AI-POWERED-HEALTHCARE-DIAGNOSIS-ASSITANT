from .models import UrgencyResult

def nearby_hospitals(latitude: float | None, longitude: float | None, urgency: UrgencyResult) -> dict:
    """Map-provider-independent response; frontend opens Maps until Places API is configured."""
    query = "emergency hospital near me" if urgency.level in ("high", "emergency") else "hospital near me"
    return {"query": query, "map_url": f"https://www.google.com/maps/search/{query.replace(' ', '+')}", "providers": [], "message": "Configure Google Places API server-side to return live distance, rating and open-now data."}
