from openai import OpenAI
from app.core.config import settings
from typing import Dict

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def analyze_email(subject: str, body: str) -> Dict:
    prompt = f"""
    Analyze the following email. Provide three things:
    1. A short summary (max 2 sentences).
    2. A classification/category from this list: [important, spam, work, personal, customer_query].
    3. A suggested professional reply draft.

    Subject: {subject}
    Body:
    {body}

    Respond strictly in this JSON format:
    {{
        "summary": "...",
        "classification": "...",
        "reply_draft": "..."
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant that manages emails."},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" }
        )
        content = response.choices[0].message.content
        import json
        return json.loads(content)
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return {
            "summary": "Could not generate summary due to AI Error.",
            "classification": "personal",
            "reply_draft": "Could not generate reply."
        }
