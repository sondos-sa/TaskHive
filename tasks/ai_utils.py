from django.conf import settings


def generate_risk_assessment(title, description):
    api_key = getattr(settings, 'GOOGLE_API_KEY', '')

    if not api_key:
        return "AI risk assessment unavailable (no API key configured)."

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')

        prompt = (
            f"Task title: {title}\n"
            f"Task description: {description}\n\n"
            "In 2 short bullet points, list the top 2 risks of this project. "
            "Keep it under 60 words total."
        )

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as exc:
        return f"AI risk assessment could not be generated ({exc})."