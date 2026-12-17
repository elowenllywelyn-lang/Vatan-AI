[README (1).md](https://github.com/user-attachments/files/36498483/README.1.md)
# Vatan AI

Flask ile yazılmış Türkçe yapay zeka asistanı. Sohbet için OpenRouter'daki ücretsiz modelleri (yedek: Pollinations), görseller için Pollinations ve Stable Horde kullanır.

## Yerelde çalıştırma

```bash
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-...   # ya da anahtarı sitedeki Ayarlar'dan gir
python app.py
```

Tarayıcıda http://127.0.0.1:5000 adresini aç.

## Render

- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app --timeout 120 --threads 4`
- Environment: `OPENROUTER_API_KEY` (isteğe bağlı: `PER_IP_LIMIT`, `GLOBAL_LIMIT`)
