import os
import google.generativeai as genai

# WARNING: Hardcoding API keys is a security risk and should be avoided in production.
# For demonstration purposes, the API key is embedded directly as requested.
# In a real application, always use environment variables or a secure key management system.
# os.environ["GOOGLE_API_KEY"] = "AIzaSyCXU5uQjNIVZGRnx_On6-8tSTNRFqSsTfw" # User provided key

api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    api_key = "AIzaSyCXU5uQjNIVZGRnx_On6-8tSTNRFqSsTfw" # Fallback to hardcoded key
    print("Using hardcoded API key. Please set GOOGLE_API_KEY environment variable for production.")

genai.configure(api_key=api_key)

print("Available models:")
for m in genai.list_models():
    if "generateContent" in m.supported_generation_methods:
        print(f"- {m.name}")
