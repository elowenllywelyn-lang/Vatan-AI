# Vatan AI — Yerli ve Milli Türk Yapay Zeka Web Uygulaması

Bu proje, ücretsiz Google Gemini API (`gemini-4-hydrogen` ve `gemini-3.1-flash-lite-image`) kullanarak çalışan tam kapsamlı bir sohbet, kod üretimi (Python & Lua) ve görsel oluşturma web uygulamasıdır.

## Kurulum ve Çalıştırma

1. Proje klasörünüzü aşağıdaki gibi düzenleyin:
   ```text
   vatan-ai/
   ├── app.py
   └── templates/
       └── index.html
   ```
   *(Not: İndirdiğiniz `index.html` dosyasını `templates` adlı bir klasörün içine yerleştirin.)*

2. Gerekli Python paketlerini kurun:
   ```bash
   pip install -U flask google-genai
   ```

3. Sunucuyu başlatın:
   ```bash
   python app.py
   ```

4. Tarayıcınızda **http://127.0.0.1:5000** adresini açın, **API Ayarları** bölümüne Google AI Studio'dan aldığınız ücretsiz API anahtarını yapıştırın ve kullanmaya başlayın.
