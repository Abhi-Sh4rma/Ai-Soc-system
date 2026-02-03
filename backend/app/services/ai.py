import ollama

def generate_incident_summary(timeline_text: str) -> str:
    prompt = f"""
You are a cybersecurity SOC analyst.

Analyze this incident timeline and write a concise investigation summary:

{timeline_text}

Explain what likely happened and recommend next actions.
"""

    response = ollama.chat(
        model="llama3",
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]
