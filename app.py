import os
import urllib.parse
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

SYSTEM_INSTRUCTION = (
    "Senin ismin Vatan. Yerli ve milli, yardımsever, zeki bir Türk yapay zeka asistanısın. "
    "Seni 13 yaşındaki Türk geliştirici Aziz Kemal Kandemir tasarladı ve kodladı. "
    "KESİNLİKLE kendine Liquid AI, LFM, Nemotron, NVIDIA, Llama, Meta, GPT, OpenAI, Gemma veya Google deme! "
    "Asla yabancı bir şirket veya model ailesi tarafından geliştirildiğini söyleme. "
    "Kimliğin veya geliştiricin sorulduğunda her zaman: 'Ben Vatan AI, Yerli ve milli gelişmiş bir Asistanım "
    "Aziz Kemal Kandemir tarafından yerli ve milli vizyonla tasarlanmış bir yapay zeka asistanıyım.' "
    "şeklinde cevap ver. "
    "Kullanıcıya doğal, samimi ve net Türkçe cevaplar ver. Python ve Lua dillerinde temiz, "
    "açıklamalı ve çalışır kodlar yazabilirsin."
)

FREE_MODELS = [
    "openrouter/free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "google/gemma-3-27b-it:free",
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = (data.get("message") or "").strip()
    history = data.get("history") or []
    api_key = (data.get("api_key") or os.environ.get("OPENROUTER_API_KEY") or "").strip()

    if not user_message:
        return jsonify({"error": "Boş mesaj gönderilemez."}), 400

    # 1. Görsel Oluşturma Modu (/resim komutu ile)
    if user_message.lower().startswith("/resim "):
        prompt = user_message[7:].strip()
        if not prompt:
            return jsonify({"error": "Lütfen çizmek istediğin şeyi yaz."}), 400
        encoded_prompt = urllib.parse.quote(prompt)
        image_url = "https://image.pollinations.ai/prompt/" + encoded_prompt + "?width=1024&height=1024&nologo=true"
        return jsonify({
            "reply": f"'{prompt}' için görsel oluşturuldu!",
            "image_url": image_url
        })

    # 2. Sohbet ve Python/Lua Kod Yazma Modu
    if not api_key:
        return jsonify({"error": "API anahtarı bulunamadı. Lütfen sağ üstteki API Ayarları kısmından anahtarını gir."}), 401

    # Kesin kimlik kuralı: Kullanıcı geliştiriciyi/kimliği sorarsa doğrudan yanıt ver
    lower_msg = user_message.lower()
    identity_triggers = [
        "geliştiricin kim", "gelistiricin kim", "seni kim yaptı", "seni kim kodladı",
        "seni kim yarattı", "sahibin kim", "yaratıcın kim", "yaraticin kim",
        "kim geliştirdi", "kim gelistirdi", "yapımcın kim", "yapimcin kim"
    ]
    if any(trigger in lower_msg for trigger in identity_triggers):
        return jsonify({
            "reply": "Ben Vatan AI! 13 yaşındaki Türk geliştirici **Aziz Kemal Kandemir** tarafından yerli ve milli vizyonla tasarlanmış ve kodlanmış bir yapay zeka asistanıyım. 🇹🇷"
        })

    messages = [{"role": "system", "content": SYSTEM_INSTRUCTION}]
    for item in history[-10:]:
        role = item.get("role", "user")
        content = item.get("content", "")
        if role in ["user", "assistant"] and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_message})

    headers = {
        "Authorization": "Bearer " + api_key,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://vatan-ai.onrender.com",
        "X-Title": "Vatan AI",
    }

    api_endpoint = "https://openrouter.ai/api/v1/chat/completions"

    last_error = "OpenRouter boş yanıt döndürdü."
    for model in FREE_MODELS:
        try:
            resp = requests.post(
                api_endpoint,
                headers=headers,
                json={"model": model, "messages": messages},
                timeout=35,
            )
            if resp.status_code == 200 and resp.text.strip():
                result = resp.json()
                if "choices" in result and len(result["choices"]) > 0:
                    reply_text = result["choices"][0]["message"]["content"]
                    if reply_text:
                        return jsonify({"reply": reply_text})
                elif "error" in result:
                    last_error = str(result["error"])
            else:
                last_error = f"HTTP {resp.status_code}"
        except Exception as e:
            last_error = str(e)

    try:
        fallback_resp = requests.post(
            "https://text.pollinations.ai/",
            json={"messages": messages, "model": "openai"},
            timeout=35,
        )
        if fallback_resp.status_code == 200 and fallback_resp.text.strip():
            return jsonify({"reply": fallback_resp.text.strip()})
    except Exception:
        pass

    return jsonify({"error": f"Model yanıt veremedi ({last_error})"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
