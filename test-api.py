import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Make sure your .env has GEMINI_API_KEY=AIza...
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Pick a Gemini model
model_name = "gemini-2.5-flash"

# Create model object
model = genai.GenerativeModel(model_name)

# Test question
resp = model.generate_content("Hello, are you working?")
print("✅ Response:", resp.text)
