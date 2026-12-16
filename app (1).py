import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

SYSTEM_INSTRUCTION = (
    "Sen Vatan'sın; yerli ve milli, yardımsever, zeki bir Türk yapay zeka asistanısın. "
    "Kullanıcıya doğal, samimi, saygılı ve net cevaplar ver. "
    "Python ve Lua dillerinde temiz, açıklamalı ve çalışır kodlar yazabilirsin. "
    "Kod bloklarını markdown formatında (```python veya ```lua) paylaş."
)

def get_client(user_api_key: str):
    api_key = (user_api_key or "").strip() or os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    api_key = data.get("api_key") or ""
    previous_id = data.get("previous_interaction_id") or None

    if not message:
        return jsonify({"error": "Lütfen bir mesaj yazın."}), 400

    client = get_client(api_key)
    if client is None:
        return jsonify({"error": "Lütfen Ayarlar menüsünden ücretsiz Google Gemini API anahtarınızı girin."}), 401

    try:
        interaction = client.interactions.create(
            model="gemini-4-hydrogen",
            input=message,
            system_instruction=SYSTEM_INSTRUCTION,
            previous_interaction_id=previous_id,
        )
        return jsonify({
            "reply": interaction.output_text or "",
            "interaction_id": interaction.id,
        })
    except Exception as e:
        return jsonify({"error": f"API Hatası: {str(e)}"}), 500

@app.route("/api/image", methods=["POST"])
def generate_image():
    data = request.get_json(silent=True) or {}
    prompt = (data.get("prompt") or "").strip()
    api_key = data.get("api_key") or ""

    if not prompt:
        return jsonify({"error": "Lütfen çizmek istediğiniz görseli tarif edin."}), 400

    client = get_client(api_key)
    if client is None:
        return jsonify({"error": "Lütfen Ayarlar menüsünden ücretsiz Google Gemini API anahtarınızı girin."}), 401

    try:
        interaction = client.interactions.create(
            model="gemini-3.1-flash-lite-image",
            input=prompt,
            response_format={"type": "image"},
        )
        if interaction.output_image and interaction.output_image.data:
            mime_type = getattr(interaction.output_image, "mime_type", None) or "image/png"
            return jsonify({
                "image_base64": interaction.output_image.data,
                "mime_type": mime_type,
            })
        return jsonify({"error": "Görsel oluşturulamadı. Lütfen farklı bir tarif deneyin."}), 500
    except Exception as e:
        return jsonify({"error": f"Görsel Oluşturma Hatası: {str(e)}"}), 500

if __name__ == "__main__":
    print("Vatan AI Web Sunucusu başlatılıyor: http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
