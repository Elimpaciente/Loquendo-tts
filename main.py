from fastapi import FastAPI
from fastapi.responses import JSONResponse, StreamingResponse
import httpx
from io import BytesIO
from urllib.parse import quote
import asyncio

app = FastAPI()

# Configuración de Oddcast
ODDCAST_TTS_URL = "http://cache-a.oddcast.com/tts/genB.php"
ODDCAST_ACCOUNT_ID = "9066743"
MAX_CHARS = 600
CHUNK_SIZE = 600

# Diccionario de voces disponibles en Oddcast
VOICES = {
    "Laila": {"gender": "Female", "language": "Arabic", "engine": "2", "lang": "27", "voice": "2"},
    "Tarik": {"gender": "Male", "language": "Arabic", "engine": "2", "lang": "27", "voice": "1"},
    "Empar": {"gender": "Female", "language": "Catalan", "engine": "2", "lang": "5", "voice": "3"},
    "Jordi": {"gender": "Male", "language": "Catalan", "engine": "2", "lang": "5", "voice": "2"},
    "Montserrat": {"gender": "Female", "language": "Catalan", "engine": "2", "lang": "5", "voice": "1"},
    "Zuzana": {"gender": "Female", "language": "Czech", "engine": "4", "lang": "18", "voice": "1"},
    "Frida": {"gender": "Female", "language": "Danish", "engine": "2", "lang": "19", "voice": "1"},
    "Ida": {"gender": "Female", "language": "Danish", "engine": "4", "lang": "19", "voice": "1"},
    "Magnus": {"gender": "Male", "language": "Danish", "engine": "2", "lang": "19", "voice": "2"},
    "Nanna": {"gender": "Female", "language": "Danish", "engine": "4", "lang": "19", "voice": "2"},
    "Katrin": {"gender": "Female", "language": "German", "engine": "2", "lang": "3", "voice": "3"},
    "Klara": {"gender": "Female", "language": "German", "engine": "1", "lang": "3", "voice": "1"},
    "Reiner": {"gender": "Male", "language": "German", "engine": "1", "lang": "3", "voice": "2"},
    "Stefan": {"gender": "Male", "language": "German", "engine": "2", "lang": "3", "voice": "2"},
    "Steffi": {"gender": "Female", "language": "German", "engine": "4", "lang": "3", "voice": "1"},
    "Ulrike": {"gender": "Female", "language": "German", "engine": "2", "lang": "3", "voice": "1"},
    "Yannick": {"gender": "Male", "language": "German", "engine": "4", "lang": "3", "voice": "2"},
    "Afroditi": {"gender": "Female", "language": "Greek", "engine": "2", "lang": "8", "voice": "1"},
    "Artemis": {"gender": "Female", "language": "Greek", "engine": "2", "lang": "8", "voice": "2"},
    "Nikos": {"gender": "Male", "language": "Greek", "engine": "2", "lang": "8", "voice": "3"},
    "Alan": {"gender": "Male", "language": "English", "engine": "2", "lang": "1", "voice": "9"},
    "Allison": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "7"},
    "Ashley": {"gender": "Female", "language": "English", "engine": "3", "lang": "1", "voice": "6"},
    "Beth": {"gender": "Female", "language": "English", "engine": "3", "lang": "1", "voice": "8"},
    "Bridget": {"gender": "Female", "language": "English", "engine": "3", "lang": "1", "voice": "4"},
    "Catherine": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "6"},
    "Charles": {"gender": "Male", "language": "English", "engine": "1", "lang": "1", "voice": "6"},
    "Clair": {"gender": "Female", "language": "English", "engine": "1", "lang": "1", "voice": "3"},
    "Crystal": {"gender": "Female", "language": "English", "engine": "1", "lang": "1", "voice": "1"},
    "Daniel": {"gender": "Male", "language": "English", "engine": "4", "lang": "1", "voice": "5"},
    "Dave": {"gender": "Male", "language": "English", "engine": "2", "lang": "1", "voice": "2"},
    "Elizabeth": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "4"},
    "Emily": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "6"},
    "Grace": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "10"},
    "Hugh": {"gender": "Male", "language": "English", "engine": "3", "lang": "1", "voice": "5"},
    "James": {"gender": "Male", "language": "English", "engine": "3", "lang": "1", "voice": "7"},
    "Jennifer": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "1"},
    "Jill": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "2"},
    "Julie": {"gender": "Female", "language": "English", "engine": "3", "lang": "1", "voice": "3"},
    "Karen": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "4"},
    "Kate": {"gender": "Female", "language": "English", "engine": "3", "lang": "1", "voice": "1"},
    "Kenneth": {"gender": "Male", "language": "English", "engine": "2", "lang": "1", "voice": "3"},
    "Mike": {"gender": "Male", "language": "English", "engine": "1", "lang": "1", "voice": "2"},
    "Moira": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "8"},
    "Paul": {"gender": "Male", "language": "English", "engine": "3", "lang": "1", "voice": "2"},
    "Rich": {"gender": "Male", "language": "English", "engine": "1", "lang": "1", "voice": "4"},
    "Sangeeta": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "9"},
    "Serena": {"gender": "Female", "language": "English", "engine": "4", "lang": "1", "voice": "7"},
    "Simon": {"gender": "Male", "language": "English", "engine": "2", "lang": "1", "voice": "5"},
    "Steven": {"gender": "Male", "language": "English", "engine": "2", "lang": "1", "voice": "8"},
    "Susan": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "1"},
    "Tom": {"gender": "Male", "language": "English", "engine": "4", "lang": "1", "voice": "3"},
    "Veena": {"gender": "Female", "language": "English", "engine": "2", "lang": "1", "voice": "11"},
    "Ludoviko": {"gender": "Male", "language": "Esperanto", "engine": "2", "lang": "31", "voice": "1"},
    "Alberto": {"gender": "Male", "language": "Spanish", "engine": "1", "lang": "2", "voice": "2"},
    "Carlos": {"gender": "Male", "language": "Spanish", "engine": "2", "lang": "2", "voice": "7"},
    "Carmen": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "1"},
    "Diego": {"gender": "Male", "language": "Spanish", "engine": "2", "lang": "2", "voice": "4"},
    "Diego": {"gender": "Male", "language": "Spanish", "engine": "4", "lang": "2", "voice": "1"},
    "Esperanza": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "5"},
    "Francisco": {"gender": "Male", "language": "Spanish", "engine": "3", "lang": "2", "voice": "2"},
    "Francisca": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "3"},
    "Gloria": {"gender": "Female", "language": "Spanish", "engine": "3", "lang": "2", "voice": "3"},
    "Isabel": {"gender": "Female", "language": "Spanish", "engine": "4", "lang": "2", "voice": "2"},
    "Jorge": {"gender": "Male", "language": "Spanish", "engine": "2", "lang": "2", "voice": "6"},
    "Juan": {"gender": "Male", "language": "Spanish", "engine": "2", "lang": "2", "voice": "2"},
    "Leonor": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "9"},
    "Monica": {"gender": "Female", "language": "Spanish", "engine": "4", "lang": "2", "voice": "3"},
    "Paulina": {"gender": "Female", "language": "Spanish", "engine": "4", "lang": "2", "voice": "4"},
    "Rosa": {"gender": "Female", "language": "Spanish", "engine": "1", "lang": "2", "voice": "1"},
    "Soledad": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "8"},
    "Violeta": {"gender": "Female", "language": "Spanish", "engine": "3", "lang": "2", "voice": "1"},
    "Ximena": {"gender": "Female", "language": "Spanish", "engine": "2", "lang": "2", "voice": "10"},
    "Marko": {"gender": "Male", "language": "Finnish", "engine": "2", "lang": "23", "voice": "2"},
    "Milla": {"gender": "Female", "language": "Finnish", "engine": "2", "lang": "23", "voice": "1"},
    "Alain": {"gender": "Male", "language": "French", "engine": "1", "lang": "4", "voice": "2"},
    "Arnaud": {"gender": "Male", "language": "French", "engine": "1", "lang": "4", "voice": "4"},
    "Bernard": {"gender": "Male", "language": "French", "engine": "2", "lang": "4", "voice": "2"},
    "Charlotte": {"gender": "Female", "language": "French", "engine": "2", "lang": "4", "voice": "5"},
    "Chloe": {"gender": "Female", "language": "French", "engine": "3", "lang": "4", "voice": "1"},
    "Felix": {"gender": "Male", "language": "French", "engine": "4", "lang": "4", "voice": "1"},
    "Florence": {"gender": "Female", "language": "French", "engine": "2", "lang": "4", "voice": "4"},
    "Jolie": {"gender": "Female", "language": "French", "engine": "2", "lang": "4", "voice": "3"},
    "Juliette": {"gender": "Female", "language": "French", "engine": "1", "lang": "4", "voice": "1"},
    "Julie": {"gender": "Female", "language": "French", "engine": "4", "lang": "4", "voice": "2"},
    "Leo": {"gender": "Male", "language": "French", "engine": "3", "lang": "4", "voice": "2"},
    "Olivier": {"gender": "Male", "language": "French", "engine": "2", "lang": "4", "voice": "6"},
    "Pierre": {"gender": "Male", "language": "French", "engine": "1", "lang": "4", "voice": "3"},
    "Sebastien": {"gender": "Male", "language": "French", "engine": "4", "lang": "4", "voice": "3"},
    "Sophie": {"gender": "Female", "language": "French", "engine": "2", "lang": "4", "voice": "1"},
    "Virginie": {"gender": "Female", "language": "French", "engine": "4", "lang": "4", "voice": "4"},
    "Carmela": {"gender": "Female", "language": "Galician", "engine": "2", "lang": "15", "voice": "1"},
    "Fabio": {"gender": "Male", "language": "Italian", "engine": "2", "lang": "7", "voice": "4"},
    "Federica": {"gender": "Female", "language": "Italian", "engine": "2", "lang": "7", "voice": "10"},
    "Giulia": {"gender": "Female", "language": "Italian", "engine": "2", "lang": "7", "voice": "9"},
    "Luca": {"gender": "Male", "language": "Italian", "engine": "2", "lang": "7", "voice": "5"},
    "Marcello": {"gender": "Male", "language": "Italian", "engine": "2", "lang": "7", "voice": "6"},
    "Matteo": {"gender": "Male", "language": "Italian", "engine": "2", "lang": "7", "voice": "8"},
    "Paola": {"gender": "Female", "language": "Italian", "engine": "2", "lang": "7", "voice": "1"},
    "Paolo": {"gender": "Male", "language": "Italian", "engine": "4", "lang": "7", "voice": "1"},
    "Roberto": {"gender": "Male", "language": "Italian", "engine": "2", "lang": "7", "voice": "7"},
    "Silvana": {"gender": "Female", "language": "Italian", "engine": "2", "lang": "7", "voice": "2"},
    "Silvia": {"gender": "Female", "language": "Italian", "engine": "4", "lang": "7", "voice": "2"},
    "Valentina": {"gender": "Female", "language": "Italian", "engine": "2", "lang": "7", "voice": "3"},
    "Kyoko": {"gender": "Female", "language": "Japanese", "engine": "4", "lang": "12", "voice": "1"},
    "Misaki": {"gender": "Female", "language": "Japanese", "engine": "3", "lang": "12", "voice": "3"},
    "Show": {"gender": "Male", "language": "Japanese", "engine": "3", "lang": "12", "voice": "2"},
    "Junwoo": {"gender": "Male", "language": "Korean", "engine": "3", "lang": "13", "voice": "2"},
    "Yumi": {"gender": "Female", "language": "Korean", "engine": "3", "lang": "13", "voice": "1"},
    "Ellen": {"gender": "Female", "language": "Dutch", "engine": "4", "lang": "11", "voice": "1"},
    "Saskia": {"gender": "Female", "language": "Dutch", "engine": "2", "lang": "11", "voice": "2"},
    "Willem": {"gender": "Male", "language": "Dutch", "engine": "2", "lang": "11", "voice": "1"},
    "Henrik": {"gender": "Male", "language": "Norwegian", "engine": "2", "lang": "20", "voice": "2"},
    "Nora": {"gender": "Female", "language": "Norwegian", "engine": "4", "lang": "20", "voice": "1"},
    "Vilde": {"gender": "Female", "language": "Norwegian", "engine": "2", "lang": "20", "voice": "1"},
    "Agata": {"gender": "Female", "language": "Polish", "engine": "4", "lang": "14", "voice": "1"},
    "Krzysztof": {"gender": "Male", "language": "Polish", "engine": "2", "lang": "14", "voice": "2"},
    "Zosia": {"gender": "Female", "language": "Polish", "engine": "2", "lang": "14", "voice": "1"},
    "Amalia": {"gender": "Female", "language": "Portuguese", "engine": "2", "lang": "6", "voice": "2"},
    "Eusebio": {"gender": "Male", "language": "Portuguese", "engine": "2", "lang": "6", "voice": "3"},
    "Gabriela": {"gender": "Female", "language": "Portuguese", "engine": "2", "lang": "6", "voice": "1"},
    "Helena": {"gender": "Female", "language": "Portuguese", "engine": "3", "lang": "6", "voice": "1"},
    "Madalena": {"gender": "Female", "language": "Portuguese", "engine": "4", "lang": "6", "voice": "1"},
    "Rafael": {"gender": "Male", "language": "Portuguese", "engine": "3", "lang": "6", "voice": "2"},
    "Raquel": {"gender": "Female", "language": "Portuguese", "engine": "4", "lang": "6", "voice": "2"},
    "Ioana": {"gender": "Female", "language": "Romanian", "engine": "2", "lang": "30", "voice": "1"},
    "Dmitri": {"gender": "Male", "language": "Russian", "engine": "2", "lang": "21", "voice": "2"},
    "Katerina": {"gender": "Female", "language": "Russian", "engine": "4", "lang": "21", "voice": "1"},
    "Olga": {"gender": "Female", "language": "Russian", "engine": "2", "lang": "21", "voice": "1"},
    "Alva": {"gender": "Male", "language": "Swedish", "engine": "4", "lang": "9", "voice": "1"},
    "Annika": {"gender": "Female", "language": "Swedish", "engine": "2", "lang": "9", "voice": "1"},
    "Ingrid": {"gender": "Female", "language": "Swedish", "engine": "4", "lang": "9", "voice": "2"},
    "Sven": {"gender": "Male", "language": "Swedish", "engine": "2", "lang": "9", "voice": "2"},
    "Sarawut": {"gender": "Male", "language": "Thai", "engine": "3", "lang": "26", "voice": "1"},
    "Somsi": {"gender": "Female", "language": "Thai", "engine": "3", "lang": "26", "voice": "2"},
    "Aylin": {"gender": "Female", "language": "Turkish", "engine": "4", "lang": "16", "voice": "1"},
    "Kerem": {"gender": "Male", "language": "Turkish", "engine": "2", "lang": "16", "voice": "1"},
    "Selin": {"gender": "Female", "language": "Turkish", "engine": "2", "lang": "16", "voice": "3"},
    "Zeynep": {"gender": "Female", "language": "Turkish", "engine": "2", "lang": "16", "voice": "2"},
    "Kaho": {"gender": "Male", "language": "Chinese", "engine": "3", "lang": "10", "voice": "6"},
    "Kayan": {"gender": "Female", "language": "Chinese", "engine": "3", "lang": "10", "voice": "7"},
    "Liang": {"gender": "Male", "language": "Chinese", "engine": "3", "lang": "10", "voice": "4"},
    "Lily": {"gender": "Female", "language": "Chinese", "engine": "3", "lang": "10", "voice": "1"},
    "Linlin": {"gender": "Female", "language": "Chinese", "engine": "2", "lang": "10", "voice": "1"},
    "Lisheng": {"gender": "Female", "language": "Chinese", "engine": "2", "lang": "10", "voice": "2"},
    "Qiang": {"gender": "Male", "language": "Chinese", "engine": "3", "lang": "10", "voice": "5"},
    "Sin-Ji": {"gender": "Female", "language": "Chinese", "engine": "4", "lang": "10", "voice": "1"},
    "Ya-Ling": {"gender": "Female", "language": "Chinese", "engine": "4", "lang": "10", "voice": "2"},
    "Yafrang": {"gender": "Female", "language": "Chinese", "engine": "3", "lang": "10", "voice": "8"},
    "Hui": {"gender": "Female", "language": "Chinese", "engine": "3", "lang": "10", "voice": "3"}
}

LANGUAGES = {
    "en": {"name": "English", "display": "English"},
    "es": {"name": "Spanish", "display": "Spanish"},
    "de": {"name": "German", "display": "German"},
    "fr": {"name": "French", "display": "French"},
    "ca": {"name": "Catalan", "display": "Catalan"},
    "pt": {"name": "Portuguese", "display": "Portuguese"},
    "it": {"name": "Italian", "display": "Italian"},
    "el": {"name": "Greek", "display": "Greek"},
    "sv": {"name": "Swedish", "display": "Swedish"},
    "zh": {"name": "Chinese", "display": "Chinese"},
    "nl": {"name": "Dutch", "display": "Dutch"},
    "ja": {"name": "Japanese", "display": "Japanese"},
    "ko": {"name": "Korean", "display": "Korean"},
    "pl": {"name": "Polish", "display": "Polish"},
    "gl": {"name": "Galician", "display": "Galician"},
    "tr": {"name": "Turkish", "display": "Turkish"},
    "cs": {"name": "Czech", "display": "Czech"},
    "da": {"name": "Danish", "display": "Danish"},
    "no": {"name": "Norwegian", "display": "Norwegian"},
    "ru": {"name": "Russian", "display": "Russian"},
    "fi": {"name": "Finnish", "display": "Finnish"},
    "th": {"name": "Thai", "display": "Thai"},
    "ar": {"name": "Arabic", "display": "Arabic"},
    "ro": {"name": "Romanian", "display": "Romanian"},
    "eo": {"name": "Esperanto", "display": "Esperanto"}
}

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
            "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
            "telegram_channels": [
                "https://t.me/Apisimpacientes",
                "https://t.me/Tech_VisionaryM_M"
            ],
            "endpoints": {
                "tts": "/tts?voice=Esperanza&text=Hola",
                "voices": "/voices",
                "voice_config": "/voice/{voice_name}",
                "languages": "/languages"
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
                "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
                "telegram_channels": [
                    "https://t.me/Apisimpacientes",
                    "https://t.me/Tech_VisionaryM_M"
                ]
            },
            status_code=400
        )
    
    if len(text) > MAX_CHARS:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": "You have exceeded the character limit. You cannot go over 600 characters.",
                "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
                "telegram_channels": [
                    "https://t.me/Apisimpacientes",
                    "https://t.me/Tech_VisionaryM_M"
                ]
            },
            status_code=400
        )
    
    if voice not in VOICES:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": f"Voice '{voice}' not found. Use /voices to see available voices",
                "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
                "telegram_channels": [
                    "https://t.me/Apisimpacientes",
                    "https://t.me/Tech_VisionaryM_M"
                ]
            },
            status_code=400
        )
    
    try:
        # EXTRACCIÓN AUTOMÁTICA DE CONFIGURACIÓN INTERNA
        voice_config = VOICES[voice]
        
        audio_data = await generate_oddcast_audio(text, voice_config)
        audio_buffer = BytesIO(audio_data)
        audio_buffer.seek(0)
        
        return StreamingResponse(
            audio_buffer,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=audio.mp3"}
        )
        
    except Exception as e:
        return JSONResponse(
            content={
                "status_code": 400,
                "message": f"Error processing the request: {str(e)}",
                "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
                "telegram_channels": [
                    "https://t.me/Apisimpacientes",
                    "https://t.me/Tech_VisionaryM_M"
                ]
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
        "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
        "telegram_channels": [
            "https://t.me/Apisimpacientes",
            "https://t.me/Tech_VisionaryM_M"
        ],
        "total": len(formatted_voices),
        "voices": formatted_voices
    }

@app.get("/api/voices")
async def list_voices_api():
    return await list_voices()

@app.get("/voice/{voice_name}")
async def get_voice_config(voice_name: str):
    """
    Obtiene la configuración completa de una voz específica
    Útil para debugging o para usar los parámetros directamente con Oddcast
    """
    if voice_name not in VOICES:
        return JSONResponse(
            content={
                "status_code": 404,
                "message": f"Voice '{voice_name}' not found",
                "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
                "telegram_channels": [
                    "https://t.me/Apisimpacientes",
                    "https://t.me/Tech_VisionaryM_M"
                ]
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
        "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
        "telegram_channels": [
            "https://t.me/Apisimpacientes",
            "https://t.me/Tech_VisionaryM_M"
        ]
    }

@app.get("/api/voice/{voice_name}")
async def get_voice_config_api(voice_name: str):
    return await get_voice_config(voice_name)

@app.get("/languages")
async def list_languages():
    """
    Lista todos los idiomas disponibles agrupados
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
        "desarrolladores": "El Impaciente Cañadas y David Treminio Canales",
        "telegram_channels": [
            "https://t.me/Apisimpacientes",
            "https://t.me/Tech_VisionaryM_M"
        ]
    }

@app.get("/api/languages")
async def list_languages_api():
    return await list_languages()
