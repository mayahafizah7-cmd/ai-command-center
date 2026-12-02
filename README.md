# AI Command Center

Dashboard sederhana untuk mengirim satu pertanyaan ke OpenAI, Gemini, dan endpoint Llama/Meta yang kompatibel dengan format chat completions.

## Penting
- Ini adalah kode sumber, belum menjadi website online.
- ChatGPT Plus/Free tidak termasuk kredit API OpenAI; API key dan tagihan API terpisah.
- Meta AI di aplikasi konsumen tidak otomatis menyediakan API. Kolom Meta/Llama perlu endpoint resmi yang memang dapat kamu akses.
- Jangan pernah mengunggah API key atau file `.env` ke GitHub.
- Sebelum dipakai publik, tambahkan autentikasi dan pembatasan akses pada hosting.

## Deploy
Hubungkan repository GitHub ini ke layanan hosting Python seperti Render. Build: `pip install -r requirements.txt`; Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`. Atur environment variables di dashboard hosting, bukan di GitHub.
