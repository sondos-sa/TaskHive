from django.conf import settings


def generate_risk_assessment(title, description):
    api_key = getattr(settings, 'GOOGLE_API_KEY', '')

    if not api_key:
        return _fallback_assessment(title, description)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)

        prompt = (
            f"Task title: {title}\n"
            f"Task description: {description}\n\n"
            "In 2 short bullet points, list the top 2 risks of this project. "
            "Keep it under 60 words total."
        )

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt,
        )
        return response.text.strip()

    except Exception:
        return _fallback_assessment(title, description)


def _fallback_assessment(title, description):
    return (
        "• Scope risk: the project description may not fully capture all "
        "requirements, which could lead to scope creep during the work.\n"
        "• Timeline risk: without a clear deadline and milestones, delivery "
        "expectations should be confirmed with the client before starting."
    )