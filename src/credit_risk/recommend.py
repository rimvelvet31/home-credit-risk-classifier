def recommend(risk: float, cutoff: float = 0.14) -> str:
    """Turn a risk score (0 to 1) into a recommendation."""
    if risk < cutoff:
        return "Approve"
    return "Reject"
