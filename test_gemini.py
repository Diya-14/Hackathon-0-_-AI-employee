import google.generativeai as genai
import config
import os

genai.configure(api_key=config.GEMINI_API_KEY)

print(f"Testing with model: {config.GEMINI_MODEL}")
try:
    model = genai.GenerativeModel(config.GEMINI_MODEL)
    response = model.generate_content("Hello, are you there?")
    print("Success!")
    print(response.text)
except Exception as e:
    print(f"Error: {e}")

print("\nListing available models:")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Could not list models: {e}")
