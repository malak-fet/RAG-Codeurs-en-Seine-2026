from google import genai

client = genai.Client()
response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Dis bonjour en une phrase."
)
print(response.text)