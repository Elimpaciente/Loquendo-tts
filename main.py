from fastapi import FastAPI
from fastapi.responses import JSONResponse, StreamingResponse
import httpx
from io import BytesIO
from pydub import AudioSegment
from urllib.parse import quote
import asyncio

app = FastAPI()

# Configuración de Oddcast
ODDCAST_TTS_URL = "http://cache-a.oddcast.com/tts/genB.php"
ODDCAST_ACCOUNT_ID = "9066743"
MAX_CHARS = 20000
CHUNK_SIZE = 4000

# Diccionario de voces disponibles en Oddcast
VOICES = {
    "Bridget": {"gender": "Female", "language": "English (US)", "engine": "3", "lang": "1", "voice": "3"},
    "Steven": {"gender": "Male", "language": "English (US)", "engine": "3", "lang": "1", "voice": "2"},
    "Julie": {"gender": "Female", "language": "English (US)", "engine": "3", "lang": "1", "voice": "7"},
    "Dave": {"gender": "Male", "language": "English (US)", "engine": "3", "lang": "1", "voice": "6"},
    "Allison": {"gender": "Female", "language": "English (US)", "engine": "2", "lang": "1", "voice": "1"},
    "Kate": {"gender": "Female", "language": "English (British)", "engine": "3", "lang": "1", "voice": "5"},
    "Paul": {"gender": "Male", "language": "English (British)", "engine": "3", "lang": "1", "voice": "4"},
    "Veronica": {"gender": "Female", "language": "Spanish (Spain)", "engine": "3", "lang": "4", "voice": "3"},
    "Violeta": {"gender": "Female", "language": "Spanish (Spain)", "engine": "2", "lang": "4", "voice": "2"},
    "Jorge": {"gender": "Male", "language": "Spanish (Spain)", "engine": "3", "lang": "4", "voice": "2"},
    "Esperanza": {"gender": "Female", "language": "Spanish (Mexican)", "engine": "3", "lang": "11", "voice": "2"},
    "Javier": {"gender": "Male", "language": "Spanish (Mexican)", "engine": "3", "lang": "11", "voice": "1"},
    "Francisca": {"gender": "Female", "language": "Portuguese (Brazilian)", "engine": "3", "lang": "3", "voice": "1"},
    "Celine": {"gender": "Female", "language": "French", "engine": "3", "lang": "2", "voice": "3"},
    "Mathieu": {"gender": "Male", "language": "French", "engine": "3", "lang": "2", "voice": "2"},
    "Audrey": {"gender": "Female", "language": "French", "engine": "2", "lang": "2", "voice": "1"},
    "Reiner": {"gender": "Male", "language": "German", "engine": "3", "lang": "5", "voice": "2"},
    "Katrin": {"gender": "Female", "language": "German", "engine": "3", "lang": "5", "voice": "1"},
    "Vittorio": {"gender": "Male", "language": "Italian", "engine": "3", "lang": "9", "voice": "2"},
    "Paola": {"gender": "Female", "language": "Italian", "engine": "3", "lang": "9", "voice": "1"},
    "Sakura": {"gender": "Female", "language": "Japanese", "engine": "2", "lang": "7", "voice": "1"},
    "Misaki": {"gender": "Female", "language": "Japanese", "engine": "3", "lang": "7", "voice": "1"},
    "Lulu": {"gender": "Female", "language": "Chinese (Mandarin)", "engine": "3", "lang": "12", "voice": "3"},
    "Liang": {"gender": "Male", "language": "Chinese (Mandarin)", "engine": "3", "lang": "12", "voice": "2"},
    "Yelda": {"gender": "Female", "language": "Turkish", "engine": "3", "lang": "8", "voice": "1"},
    "Milena": {"gender": "Female", "language": "Russian", "engine": "3", "lang": "10", "voice": "3"},
    "Yuri": {"gender": "Male", "language": "Russian", "engine": "3", "lang": "10", "voice": "2"},
    "Aylin": {"gender": "Female", "language": "Arabic", "engine": "2", "lang": "6", "voice": "1"}
}

def split_text(text: str, chunk_size: int = CHUNK_SIZE):
    """Divide el texto en fragmentos más pequeños"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        word_length = len(word) + 1
        if current_length + word_length > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_length = word_length
        else:
            current_chunk.append(word)
            current_length += word_length
    
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks

async def generate_oddcast_audio(text: str, voice_config: dict):
    """Genera audio usando Oddcast TTS"""
    params = {
        "EID": voice_config["engine"],
        "LID": voice_config["lang"],
        "VID": voice_config["voice"],
        "TXT": quote(text),
        "EXT": "mp3",
        "ACC": ODDCAST_ACCOUNT_ID,
        "HTTP_ERR": "0"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(ODDCAST_TTS_URL, params=params, timeout=30.0)
        if response.status_code == 200:
            return response.content
        else:
            raise Exception(f"Error HTTP: {response.status_code}")

@app.get("/")
async def root():
    return JSONResponse(
        content={
            "status_code": 400,
            "message": "Parameters 'voice' and 'text' are required",
            "developer": "El Impaciente",
            "telegram_channel": "https://t.me/Apisimpacientes",
            "endpoints": {
                "tts": "/tts?voice=Esperanza&text=Hola",
                "voices": "/voices",
                "voice_config": "/voice/{voice_name}"
            }
        },
        status_code=400
    )

@app.get("/tts")
async def text_to_speech_main(voice: str = "", text: str = ""):
    if not voice or not text or voice.strip() == "" or text.strip() == "":
        return JSONResponse(
            content={
                "status_code": 400,
                "message": "Parameters 'voice' and 'text' are required",
                "developer": "El Impaciente",
                "telegram_channel": "https://t.me/Apisimpacientes"
            },
            status_code=400
        )
    
    if len(text) > MAX_CHARS:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": f"Text exceeds maximum length of {MAX_CHARS} characters",
                "developer": "El Impaciente",
                "telegram_channel": "https://t.me/Apisimpacientes"
            },
            status_code=400
        )
    
    if voice not in VOICES:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": f"Voice '{voice}' not found. Use /voices to see available voices",
                "developer": "El Impaciente",
                "telegram_channel": "https://t.me/Apisimpacientes"
            },
            status_code=400
        )
    
    try:
        # EXTRACCIÓN AUTOMÁTICA DE CONFIGURACIÓN INTERNA
        voice_config = VOICES[voice]
        
        # Si el texto es pequeño, hacer una sola solicitud
        if len(text) <= CHUNK_SIZE:
            audio_data = await generate_oddcast_audio(text, voice_config)
            audio_buffer = BytesIO(audio_data)
            audio_buffer.seek(0)
            
            return StreamingResponse(
                audio_buffer,
                media_type="audio/mpeg",
                headers={"Content-Disposition": "inline; filename=audio.mp3"}
            )
        
        # Si el texto es largo, dividir en chunks
        chunks = split_text(text, CHUNK_SIZE)
        audio_segments = []
        
        for chunk in chunks:
            audio_data = await generate_oddcast_audio(chunk, voice_config)
            audio_segment = AudioSegment.from_mp3(BytesIO(audio_data))
            audio_segments.append(audio_segment)
        
        combined_audio = audio_segments[0]
        for segment in audio_segments[1:]:
            combined_audio += segment
        
        output = BytesIO()
        combined_audio.export(output, format="mp3")
        output.seek(0)
        
        return StreamingResponse(
            output,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=audio.mp3"}
        )
        
    except Exception as e:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": f"Error processing the request: {str(e)}",
                "developer": "El Impaciente",
                "telegram_channel": "https://t.me/Apisimpacientes"
            },
            status_code=400
        )

@app.get("/api/tts")
async def text_to_speech_api(voice: str = "", text: str = ""):
    return await text_to_speech_main(voice, text)

@app.get("/voices")
async def list_voices():
    """Lista todas las voces disponibles con información básica"""
    formatted_voices = [
        {
            "name": name,
            "gender": info["gender"],
            "language": info["language"]
        }
        for name, info in VOICES.items()
    ]
    
    return {
        "status_code": 200,
        "developer": "El Impaciente",
        "telegram_channel": "https://t.me/Apisimpacientes",
        "total": len(formatted_voices),
        "voices": formatted_voices
    }

@app.get("/api/voices")
async def list_voices_api():
    return await list_voices()

@app.get("/voice/{voice_name}")
async def get_voice_config(voice_name: str):
    """
    NUEVO: Obtiene la configuración completa de una voz específica
    Útil para debugging o para usar los parámetros directamente con Oddcast
    """
    if voice_name not in VOICES:
        return JSONResponse(
            content={
                "status_code": 404,
                "message": f"Voice '{voice_name}' not found",
                "developer": "El Impaciente",
                "telegram_channel": "https://t.me/Apisimpacientes"
            },
            status_code=404
        )
    
    voice_config = VOICES[voice_name]
    
    return {
        "status_code": 200,
        "voice_name": voice_name,
        "config": {
            "gender": voice_config["gender"],
            "language": voice_config["language"],
            "oddcast_params": {
                "EID": voice_config["engine"],
                "LID": voice_config["lang"],
                "VID": voice_config["voice"]
            }
        },
        "example_url": f"{ODDCAST_TTS_URL}?EID={voice_config['engine']}&LID={voice_config['lang']}&VID={voice_config['voice']}&TXT=Hello&EXT=mp3&ACC={ODDCAST_ACCOUNT_ID}",
        "developer": "El Impaciente",
        "telegram_channel": "https://t.me/Apisimpacientes"
    }

@app.get("/api/voice/{voice_name}")
async def get_voice_config_api(voice_name: str):
    return await get_voice_config(voice_name)

@app.get("/languages")
async def list_languages():
    """
    NUEVO: Lista todos los idiomas disponibles agrupados
    """
    languages = {}
    
    for name, info in VOICES.items():
        lang = info["language"]
        if lang not in languages:
            languages[lang] = []
        languages[lang].append({
            "name": name,
            "gender": info["gender"]
        })
    
    return {
        "status_code": 200,
        "total_languages": len(languages),
        "languages": languages,
        "developer": "El Impaciente",
        "telegram_channel": "https://t.me/Apisimpacientes"
    }

@app.get("/api/languages")
async def list_languages_api():
    return await list_languages()
