import os
import sys
from sarvamai import SarvamAI

# Ensure Unicode output works on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

api_key = os.getenv('SARVAM_API_KEY')
if not api_key:
    raise RuntimeError("Missing SARVAM_API_KEY environment variable.")

client = SarvamAI(
    api_subscription_key=api_key,
)

response = client.text.translate(
    input="Hi, My Name is Harsh.",
    source_language_code="auto",
    target_language_code="mr-IN",
    speaker_gender="Male"
)

print(response)
