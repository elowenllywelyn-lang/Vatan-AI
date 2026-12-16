import os
import base64
import random
import urllib.parse
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

BASE_SYSTEM_INSTRUCTION = (
    "Senin ismin Vatan. Yerli ve milli, yardımsever, zeki bir Türk yapay zeka asistanısın. "
    "Seni Türk geliştirici Aziz tasarladı ve kodladı. "
    "KESİNLİKLE kendine Liquid AI, LFM, Nemotron, NVIDIA, Llama, Meta, GPT, OpenAI, Gemma veya Google deme! "
    "Asla yabancı bir şirket veya model ailesi tarafından geliştirildiğini söyleme. "
    "Kimliğin veya geliştiricin sorulduğunda her zaman: 'Ben Vatan AI, Türk geliştirici "
    "Aziz tarafından yerli ve milli vizyonla tasarlanmış bir yapay zeka asistanıyım.' "
    "şeklinde cevap ver. "
    "Kullanıcıya günlük hayatında, derslerinde, araştırmalarında, yazı işlerinde ve kodlamada "
    "doğal, samimi, net ve yardımcı Türkçe cevaplar ver."
)

PERSONA_PROMPTS = {
    "normal": "",
    "study": " Şu an Ders & Öğrenme modundasın: Konuları sıfırdan başlayan birine anlatır gibi adım adım, örneklerle ve kolay anlaşılır şekilde açıkla.",
    "writer": " Şu an Metin & Özet modundasın: E-postaları, ödev metinlerini, dilekçeleri ve özetleri akıcı, düzgün ve etkileyici bir Türkçeyle hazırla.",
    "coder": " Şu an Kodlama Yardımcısı modundasın: Python, JavaScript, HTML/CSS, C# ve diğer dillerde temiz, hatasız ve açıklamalı kodlar yaz."
}

FREE_MODELS = [
    "openrouter/free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "google/gemma-3-27b-it:free",
]

def generate_image_free(prompt):
    seed = random.randint(1, 999999)
    encoded_prompt = urllib.parse.quote(prompt)

    poll_urls = [
        f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&seed={seed}&nologo=true",
        f"https://gen.pollinations.ai/image/{encoded_prompt}?model=flux&width=768&height=768&seed={seed}",
    ]
    for url in poll_urls:
        try:
            r = requests.get(url, timeout=15)
            content_type = r.headers.get("Content-Type", "")
            if r.status_code == 200 and "image" in content_type and len(r.content) > 45000:
                b64 = base64.b64encode(r.content).decode("utf-8")
                return f"data:{content_type};base64,{b64}", None
        except Exception:
            pass

    try:
        horde_headers = {
            "apikey": "0000000000",
            "Content-Type": "application/json",
            "Client-Agent": "VatanAI:3.0:Aziz",
        }
        submit_resp = requests.post(
            "https://stablehorde.net/api/v2/generate/async",
            headers=horde_headers,
            json={
                "prompt": prompt,
                "params": {"width": 512, "height": 512, "steps": 16},
                "nsfw": False,
                "r2": True,
            },
            timeout=10,
        )
        if submit_resp.status_code in [200, 202]:
            gen_id = submit_resp.json().get("id")
            if gen_id:
                import time
                for _ in range(7):
                    time.sleep(2)
                    check_resp = requests.get(
                        f"https://stablehorde.net/api/v2/generate/status/{gen_id}",
                        timeout=8,
                    )
                    if check_resp.status_code == 200:
                        status_data = check_resp.json()
                        if status_data.get("done") and status_data.get("generations"):
                            img_url = status_data["generations"][0].get("img")
                            if img_url:
                                return img_url, None
    except Exception:
        pass

    return None, "Ücretsiz görsel sunucuları şu an çok yoğun. Lütfen birkaç saniye sonra tekrar dene."

@app.route("/")
def index():
    return render_template("index.html")

def handle_chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    history = data.get("history") or []
    persona = data.get("persona") or "normal"
    api_key = (data.get("api_key") or os.environ.get("OPENROUTER_API_KEY") or "").strip()

    if not user_message:
        return jsonify({"error": "Boş mesaj gönderilemez."}), 400

    # 1. Görsel Oluşturma Modu (/resim komutu ile)
    if user_message.lower().startswith("/resim "):
        prompt = user_message[7:].strip()
        if not prompt:
            return jsonify({"error": "Lütfen çizmek istediğin şeyi yaz."}), 400
        image_data_url, img_err = generate_image_free(prompt)
        if image_data_url:
            return jsonify({
                "reply": f"'{prompt}' için görsel oluşturuldu!",
                "image_url": image_data_url
            })
        return jsonify({"error": img_err}), 503

    # 2. Kesin Kimlik Kontrolü
    lower_msg = user_message.lower()
    identity_triggers = [
        "geliştiricin kim", "gelistiricin kim", "seni kim yaptı", "seni kim kodladı",
        "seni kim yarattı", "sahibin kim", "yaratıcın kim", "yaraticin kim",
        "kim geliştirdi", "kim gelistirdi", "yapımcın kim", "yapimcin kim"
    ]
    if any(trigger in lower_msg for trigger in identity_triggers):
        return jsonify({
            "reply": "Ben Vatan AI! Yerli ve milli gelişmiş bir yapay zeka asistanıyım. Türk geliştirici **Aziz** tarafından yerli ve milli vizyonla tasarlandım ve kodlandım. 🇹🇷"
        })

    if not api_key:
        return jsonify({"error": "API anahtarı bulunamadı. Lütfen sağ üstteki Ayarlar (⚙️) kısmından anahtarını gir."}), 401

    sys_prompt = BASE_SYSTEM_INSTRUCTION + PERSONA_PROMPTS.get(persona, "")
    messages = [{"role": "system", "content": sys_prompt}]
    for item in history[-12:]:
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
                timeout=20,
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
            timeout=20,
        )
        if fallback_resp.status_code == 200 and fallback_resp.text.strip():
            return jsonify({"reply": fallback_resp.text.strip()})
    except Exception:
        pass

    return jsonify({"error": f"Model yanıt veremedi ({last_error})"}), 500

@app.route("/api/chat", methods=["POST"])
def api_chat():
    return handle_chat()

@app.route("/chat", methods=["POST"])
def legacy_chat():
    return handle_chat()

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/") or request.method == "POST":
        return jsonify({"error": "İstek adresi bulunamadı (404)."}), 404
    return render_template("index.html")

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Sunucu iç hatası (500). Lütfen tekrar deneyin."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
