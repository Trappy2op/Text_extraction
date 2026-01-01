import ollama
import os

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

def run_ollama(image_bytes: bytes, model: str):
    response = ollama.chat(
        model=model,
        messages=[{
            "role": "user",
            "content": (
                "Extract all text from the image. "
                "Return clean structured JSON only."
            ),
            "images": [image_bytes]
        }],
        host=OLLAMA_HOST
    )
    return response.message.content
