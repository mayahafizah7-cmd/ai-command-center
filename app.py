import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx

app = FastAPI(title="AI Command Center")
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatRequest(BaseModel):
    message: str

@app.get("/")
async def home():
    return FileResponse("static/index.html")

@app.get("/api/status")
async def status():
    return {
        "openai": bool(os.getenv("OPENAI_API_KEY")),
        "gemini": bool(os.getenv("GEMINI_API_KEY")),
        "meta": bool(os.getenv("META_API_URL") and os.getenv("META_API_KEY"))
    }

async def ask_openai(message):
    key = os.getenv("OPENAI_API_KEY")
    if not key: return "Belum dikonfigurasi: OPENAI_API_KEY"
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post("https://api.openai.com/v1/responses",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                  "input": message})
        r.raise_for_status()
        data = r.json()
        return "".join(x.get("text","") for item in data.get("output", [])
                       for x in item.get("content", []) if x.get("type") == "output_text") or str(data)

async def ask_gemini(message):
    key = os.getenv("GEMINI_API_KEY")
    if not key: return "Belum dikonfigurasi: GEMINI_API_KEY"
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
            json={"contents":[{"parts":[{"text":message}]}]})
        r.raise_for_status()
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

async def ask_meta(message):
    url, key = os.getenv("META_API_URL"), os.getenv("META_API_KEY")
    if not url or not key:
        return ("Belum dikonfigurasi. Meta AI konsumen tidak otomatis menyediakan API; "
                "perlu endpoint resmi Meta/penyedia Llama yang memang kamu punya aksesnya.")
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers={"Authorization": f"Bearer {key}",
            "Content-Type":"application/json"},
            json={"messages":[{"role":"user","content":message}],
                  "model":os.getenv("META_MODEL","")})
        r.raise_for_status()
        data = r.json()
        return data.get("choices",[{}])[0].get("message",{}).get("content",str(data))

@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(400, "Pesan kosong")
    results = {}
    for name, fn in [("ChatGPT", ask_openai), ("Gemini", ask_gemini), ("Meta/Llama", ask_meta)]:
        try:
            results[name] = await fn(req.message)
        except Exception as e:
            results[name] = f"Gagal menghubungi layanan: {type(e).__name__}. Periksa konfigurasi API."
    return {"answers": results}
