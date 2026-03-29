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

# Diccionario de voces disponibles en Oddcast (Sin duplicados y con todas las nuevas voces)
VOICES = {
    # Arabic
    "Laila": {"engine": "2", "lang": "27", "voice": "2", "language": "Arabic"},
    "Tarik": {"engine": "2", "lang": "27", "voice": "1", "language": "Arabic"},
    "Maged": {"engine": "4", "lang": "27", "voice": "1", "language": "Arabic"},
    "Amina": {"engine": "7", "lang": "27", "voice": "1", "language": "Arabic"},
    "Jamal": {"engine": "7", "lang": "27", "voice": "2", "language": "Arabic"},
    # Catalan
    "Empar": {"engine": "2", "lang": "5", "voice": "3", "language": "Catalan"},
    "Jordi": {"engine": "2", "lang": "5", "voice": "2", "language": "Catalan"},
    "Montserrat": {"engine": "2", "lang": "5", "voice": "1", "language": "Catalan"},
    "Nuria": {"engine": "4", "lang": "5", "voice": "1", "language": "Catalan"},
    # Czech
    "Zuzana": {"engine": "4", "lang": "18", "voice": "1", "language": "Czech"},
    "Pavla": {"engine": "7", "lang": "18", "voice": "1", "language": "Czech"},
    # Danish
    "Frida": {"engine": "2", "lang": "19", "voice": "1", "language": "Danish"},
    "Ida": {"engine": "4", "lang": "19", "voice": "1", "language": "Danish"},
    "Magnus": {"engine": "2", "lang": "19", "voice": "2", "language": "Danish"},
    "Nanna": {"engine": "4", "lang": "19", "voice": "2", "language": "Danish"},
    "Dagny": {"engine": "7", "lang": "19", "voice": "1", "language": "Danish"},
    "Erik": {"engine": "7", "lang": "19", "voice": "2", "language": "Danish"},
    # German
    "Katrin": {"engine": "2", "lang": "3", "voice": "3", "language": "German"},
    "Klara": {"engine": "1", "lang": "3", "voice": "1", "language": "German"},
    "Reiner": {"engine": "1", "lang": "3", "voice": "2", "language": "German"},
    "Stefan": {"engine": "2", "lang": "3", "voice": "2", "language": "German"},
    "Steffi": {"engine": "4", "lang": "3", "voice": "1", "language": "German"},
    "Ulrike": {"engine": "2", "lang": "3", "voice": "1", "language": "German"},
    "Yannick": {"engine": "4", "lang": "3", "voice": "2", "language": "German"},
    "Anna": {"engine": "4", "lang": "3", "voice": "3", "language": "German"},
    "Hilda": {"engine": "7", "lang": "3", "voice": "1", "language": "German"},
    "Heinz": {"engine": "7", "lang": "3", "voice": "2", "language": "German"},
    # Greek
    "Afroditi": {"engine": "2", "lang": "8", "voice": "1", "language": "Greek"},
    "Artemis": {"engine": "2", "lang": "8", "voice": "2", "language": "Greek"},
    "Nikos": {"engine": "2", "lang": "8", "voice": "3", "language": "Greek"},
    "Alexandros": {"engine": "4", "lang": "8", "voice": "1", "language": "Greek"},
    "Eleni": {"engine": "7", "lang": "8", "voice": "1", "language": "Greek"},
    "Giorgos": {"engine": "7", "lang": "8", "voice": "2", "language": "Greek"},
    # English
    "Alan": {"engine": "2", "lang": "1", "voice": "9", "language": "English"},
    "Allison": {"engine": "2", "lang": "1", "voice": "7", "language": "English"},
    "Ashley": {"engine": "3", "lang": "1", "voice": "6", "language": "English"},
    "Beth": {"engine": "3", "lang": "1", "voice": "8", "language": "English"},
    "Bridget": {"engine": "3", "lang": "1", "voice": "4", "language": "English"},
    "Catherine": {"engine": "2", "lang": "1", "voice": "6", "language": "English"},
    "Charles": {"engine": "1", "lang": "1", "voice": "6", "language": "English"},
    "Clair": {"engine": "1", "lang": "1", "voice": "3", "language": "English"},
    "Crystal": {"engine": "1", "lang": "1", "voice": "1", "language": "English"},
    "Daniel": {"engine": "4", "lang": "1", "voice": "5", "language": "English"},
    "Dave": {"engine": "2", "lang": "1", "voice": "2", "language": "English"},
    "Elizabeth": {"engine": "2", "lang": "1", "voice": "4", "language": "English"},
    "Emily": {"engine": "4", "lang": "1", "voice": "6", "language": "English"},
    "Grace": {"engine": "2", "lang": "1", "voice": "10", "language": "English"},
    "Hugh": {"engine": "3", "lang": "1", "voice": "5", "language": "English"},
    "James": {"engine": "3", "lang": "1", "voice": "7", "language": "English"},
    "Jennifer": {"engine": "4", "lang": "1", "voice": "1", "language": "English"},
    "Jill": {"engine": "4", "lang": "1", "voice": "2", "language": "English"},
    "Julie": {"engine": "3", "lang": "1", "voice": "3", "language": "English"},
    "Karen": {"engine": "4", "lang": "1", "voice": "4", "language": "English"},
    "Kate": {"engine": "3", "lang": "1", "voice": "1", "language": "English"},
    "Kenneth": {"engine": "2", "lang": "1", "voice": "3", "language": "English"},
    "Mike": {"engine": "1", "lang": "1", "voice": "2", "language": "English"},
    "Moira": {"engine": "4", "lang": "1", "voice": "8", "language": "English"},
    "Paul": {"engine": "3", "lang": "1", "voice": "2", "language": "English"},
    "Rich": {"engine": "1", "lang": "1", "voice": "4", "language": "English"},
    "Sangeeta": {"engine": "4", "lang": "1", "voice": "9", "language": "English"},
    "Serena": {"engine": "4", "lang": "1", "voice": "7", "language": "English"},
    "Simon": {"engine": "2", "lang": "1", "voice": "5", "language": "English"},
    "Steven": {"engine": "2", "lang": "1", "voice": "8", "language": "English"},
    "Susan": {"engine": "2", "lang": "1", "voice": "1", "language": "English"},
    "Tom": {"engine": "4", "lang": "1", "voice": "3", "language": "English"},
    "Veena": {"engine": "2", "lang": "1", "voice": "11", "language": "English"},
    "Lee": {"engine": "4", "lang": "1", "voice": "10", "language": "English"},
    "Samantha": {"engine": "4", "lang": "1", "voice": "11", "language": "English"},
    "Fiona": {"engine": "4", "lang": "1", "voice": "12", "language": "English"},
    "Tessa": {"engine": "4", "lang": "1", "voice": "13", "language": "English"},
    "Olivia": {"engine": "7", "lang": "1", "voice": "1", "language": "English"},
    "Oliver": {"engine": "7", "lang": "1", "voice": "2", "language": "English"},
    "Matilda": {"engine": "7", "lang": "1", "voice": "3", "language": "English"},
    "Lakshmi": {"engine": "7", "lang": "1", "voice": "5", "language": "English"},
    "Prashant": {"engine": "7", "lang": "1", "voice": "6", "language": "English"},
    "Brenda": {"engine": "7", "lang": "1", "voice": "7", "language": "English"},
    "Bigdude": {"engine": "6", "lang": "1", "voice": "1", "language": "English"},
    "Giant": {"engine": "6", "lang": "1", "voice": "2", "language": "English"},
    "Male": {"engine": "6", "lang": "1", "voice": "3", "language": "English"},
    "Female": {"engine": "6", "lang": "1", "voice": "4", "language": "English"},
    "Wee One": {"engine": "6", "lang": "1", "voice": "5", "language": "English"},
    "Old Woman": {"engine": "6", "lang": "1", "voice": "6", "language": "English"},
    "Robotoid": {"engine": "6", "lang": "1", "voice": "7", "language": "English"},
    "Martian": {"engine": "6", "lang": "1", "voice": "8", "language": "English"},
    "Munchkin": {"engine": "6", "lang": "1", "voice": "9", "language": "English"},
    "Colossus": {"engine": "6", "lang": "1", "voice": "10", "language": "English"},
    "Mellow Yellow I": {"engine": "6", "lang": "1", "voice": "11", "language": "English"},
    "Mellow Yellow II": {"engine": "6", "lang": "1", "voice": "12", "language": "English"},
    "Crisper": {"engine": "6", "lang": "1", "voice": "13", "language": "English"},
    "Fast Fred": {"engine": "6", "lang": "1", "voice": "15", "language": "English"},
    "Troll": {"engine": "6", "lang": "1", "voice": "16", "language": "English"},
    "Nerd": {"engine": "6", "lang": "1", "voice": "17", "language": "English"},
    "Milk Toast": {"engine": "6", "lang": "1", "voice": "18", "language": "English"},
    "Tipsy": {"engine": "6", "lang": "1", "voice": "19", "language": "English"},
    "Choirboy I": {"engine": "6", "lang": "1", "voice": "20", "language": "English"},
    "Choirboy II": {"engine": "6", "lang": "1", "voice": "21", "language": "English"},
    # Esperanto
    "Ludoviko": {"engine": "2", "lang": "31", "voice": "1", "language": "Esperanto"},
    # Spanish
    "Alberto": {"engine": "1", "lang": "2", "voice": "2", "language": "Spanish"},
    "Carlos": {"engine": "2", "lang": "2", "voice": "7", "language": "Spanish"},
    "Carmen": {"engine": "2", "lang": "2", "voice": "1", "language": "Spanish"},
    "Diego": {"engine": "4", "lang": "2", "voice": "1", "language": "Spanish"},
    "Esperanza": {"engine": "2", "lang": "2", "voice": "5", "language": "Spanish"},
    "Francisco": {"engine": "3", "lang": "2", "voice": "2", "language": "Spanish"},
    "Francisca": {"engine": "2", "lang": "2", "voice": "3", "language": "Spanish"},
    "Gloria": {"engine": "3", "lang": "2", "voice": "3", "language": "Spanish"},
    "Isabel": {"engine": "4", "lang": "2", "voice": "2", "language": "Spanish"},
    "Jorge": {"engine": "2", "lang": "2", "voice": "6", "language": "Spanish"},
    "Juan": {"engine": "2", "lang": "2", "voice": "2", "language": "Spanish"},
    "Leonor": {"engine": "2", "lang": "2", "voice": "9", "language": "Spanish"},
    "Monica": {"engine": "4", "lang": "2", "voice": "3", "language": "Spanish"},
    "Paulina": {"engine": "4", "lang": "2", "voice": "4", "language": "Spanish"},
    "Rosa": {"engine": "1", "lang": "2", "voice": "1", "language": "Spanish"},
    "Soledad": {"engine": "2", "lang": "2", "voice": "8", "language": "Spanish"},
    "Violeta": {"engine": "3", "lang": "2", "voice": "1", "language": "Spanish"},
    "Ximena": {"engine": "2", "lang": "2", "voice": "10", "language": "Spanish"},
    "Javier": {"engine": "4", "lang": "2", "voice": "5", "language": "Spanish"},
    # Finnish
    "Marko": {"engine": "2", "lang": "23", "voice": "2", "language": "Finnish"},
    "Milla": {"engine": "2", "lang": "23", "voice": "1", "language": "Finnish"},
    "Mikko": {"engine": "4", "lang": "23", "voice": "1", "language": "Finnish"},
    "Sanna": {"engine": "7", "lang": "23", "voice": "1", "language": "Finnish"},
    # French
    "Alain": {"engine": "1", "lang": "4", "voice": "2", "language": "French"},
    "Bernard": {"engine": "2", "lang": "4", "voice": "2", "language": "French"},
    "Charlotte": {"engine": "2", "lang": "4", "voice": "5", "language": "French"},
    "Chloe": {"engine": "3", "lang": "4", "voice": "1", "language": "French"},
    "Felix": {"engine": "4", "lang": "4", "voice": "1", "language": "French"},
    "Florence": {"engine": "2", "lang": "4", "voice": "4", "language": "French"},
    "Jolie": {"engine": "2", "lang": "4", "voice": "3", "language": "French"},
    "Juliette": {"engine": "1", "lang": "4", "voice": "1", "language": "French"},
    "Julie": {"engine": "4", "lang": "4", "voice": "2", "language": "French"},
    "Leo": {"engine": "3", "lang": "4", "voice": "2", "language": "French"},
    "Pierre": {"engine": "1", "lang": "4", "voice": "3", "language": "French"},
    "Sebastien": {"engine": "4", "lang": "4", "voice": "3", "language": "French"},
    "Sophie": {"engine": "2", "lang": "4", "voice": "1", "language": "French"},
    "Virginie": {"engine": "4", "lang": "4", "voice": "4", "language": "French"},
    "Thomas": {"engine": "4", "lang": "4", "voice": "5", "language": "French"},
    "Beatrice": {"engine": "7", "lang": "4", "voice": "1", "language": "French"},
    "Antoine": {"engine": "7", "lang": "4", "voice": "2", "language": "French"},
    "Leonie": {"engine": "7", "lang": "4", "voice": "3", "language": "French"},
    "Gaspard": {"engine": "7", "lang": "4", "voice": "4", "language": "French"},
    # Galician
    "Carmela": {"engine": "2", "lang": "15", "voice": "1", "language": "Galician"},
    # Italian
    "Fabio": {"engine": "2", "lang": "7", "voice": "4", "language": "Italian"},
    "Federica": {"engine": "2", "lang": "7", "voice": "10", "language": "Italian"},
    "Giulia": {"engine": "2", "lang": "7", "voice": "9", "language": "Italian"},
    "Luca": {"engine": "2", "lang": "7", "voice": "5", "language": "Italian"},
    "Marcello": {"engine": "2", "lang": "7", "voice": "6", "language": "Italian"},
    "Matteo": {"engine": "2", "lang": "7", "voice": "8", "language": "Italian"},
    "Paola": {"engine": "2", "lang": "7", "voice": "1", "language": "Italian"},
    "Paolo": {"engine": "4", "lang": "7", "voice": "1", "language": "Italian"},
    "Roberto": {"engine": "2", "lang": "7", "voice": "7", "language": "Italian"},
    "Silvana": {"engine": "2", "lang": "7", "voice": "2", "language": "Italian"},
    "Silvia": {"engine": "4", "lang": "7", "voice": "2", "language": "Italian"},
    "Valentina": {"engine": "2", "lang": "7", "voice": "3", "language": "Italian"},
    "Bianca": {"engine": "7", "lang": "7", "voice": "1", "language": "Italian"},
    "Alessandro": {"engine": "7", "lang": "7", "voice": "2", "language": "Italian"},
    # Japanese
    "Kyoko": {"engine": "4", "lang": "12", "voice": "1", "language": "Japanese"},
    "Misaki": {"engine": "3", "lang": "12", "voice": "3", "language": "Japanese"},
    "Show": {"engine": "3", "lang": "12", "voice": "2", "language": "Japanese"},
    "Himari": {"engine": "7", "lang": "12", "voice": "1", "language": "Japanese"},
    "Kaito": {"engine": "7", "lang": "12", "voice": "2", "language": "Japanese"},
    # Korean
    "Junwoo": {"engine": "3", "lang": "13", "voice": "2", "language": "Korean"},
    "Yumi": {"engine": "3", "lang": "13", "voice": "1", "language": "Korean"},
    "Narae": {"engine": "4", "lang": "13", "voice": "1", "language": "Korean"},
    # Dutch
    "Ellen": {"engine": "4", "lang": "11", "voice": "1", "language": "Dutch"},
    "Saskia": {"engine": "2", "lang": "11", "voice": "2", "language": "Dutch"},
    "Willem": {"engine": "2", "lang": "11", "voice": "1", "language": "Dutch"},
    "Clair_NL": {"engine": "4", "lang": "11", "voice": "2", "language": "Dutch"},
    "Xander": {"engine": "4", "lang": "11", "voice": "4", "language": "Dutch"},
    "Famke": {"engine": "7", "lang": "11", "voice": "1", "language": "Dutch"},
    "Dirk": {"engine": "7", "lang": "11", "voice": "2", "language": "Dutch"},
    # Norwegian
    "Henrik": {"engine": "2", "lang": "20", "voice": "2", "language": "Norwegian"},
    "Nora": {"engine": "4", "lang": "20", "voice": "1", "language": "Norwegian"},
    "Vilde": {"engine": "2", "lang": "20", "voice": "1", "language": "Norwegian"},
    "Stine": {"engine": "4", "lang": "20", "voice": "2", "language": "Norwegian"},
    "Dagrun": {"engine": "7", "lang": "20", "voice": "1", "language": "Norwegian"},
    "Lars": {"engine": "7", "lang": "20", "voice": "2", "language": "Norwegian"},
    # Polish
    "Agata": {"engine": "4", "lang": "14", "voice": "1", "language": "Polish"},
    "Krzysztof": {"engine": "2", "lang": "14", "voice": "2", "language": "Polish"},
    "Zosia": {"engine": "2", "lang": "14", "voice": "1", "language": "Polish"},
    "Danota": {"engine": "7", "lang": "14", "voice": "1", "language": "Polish"},
    "Wojciech": {"engine": "7", "lang": "14", "voice": "2", "language": "Polish"},
    # Portuguese
    "Amalia": {"engine": "2", "lang": "6", "voice": "2", "language": "Portuguese"},
    "Eusebio": {"engine": "2", "lang": "6", "voice": "3", "language": "Portuguese"},
    "Gabriela": {"engine": "2", "lang": "6", "voice": "1", "language": "Portuguese"},
    "Helena": {"engine": "3", "lang": "6", "voice": "1", "language": "Portuguese"},
    "Madalena": {"engine": "4", "lang": "6", "voice": "1", "language": "Portuguese"},
    "Rafael": {"engine": "3", "lang": "6", "voice": "2", "language": "Portuguese"},
    "Raquel": {"engine": "4", "lang": "6", "voice": "2", "language": "Portuguese"},
    "Joana": {"engine": "4", "lang": "6", "voice": "3", "language": "Portuguese"},
    "Ana": {"engine": "7", "lang": "6", "voice": "1", "language": "Portuguese"},
    "Leonor_PT": {"engine": "7", "lang": "6", "voice": "3", "language": "Portuguese"},
    "Tiago": {"engine": "7", "lang": "6", "voice": "4", "language": "Portuguese"},
    # Romanian
    "Ioana": {"engine": "2", "lang": "30", "voice": "1", "language": "Romanian"},
    "Simona": {"engine": "4", "lang": "30", "voice": "1", "language": "Romanian"},
    # Russian
    "Dmitri": {"engine": "2", "lang": "21", "voice": "2", "language": "Russian"},
    "Katerina": {"engine": "4", "lang": "21", "voice": "1", "language": "Russian"},
    "Olga": {"engine": "2", "lang": "21", "voice": "1", "language": "Russian"},
    "Milena": {"engine": "4", "lang": "21", "voice": "2", "language": "Russian"},
    # Swedish
    "Alva": {"engine": "4", "lang": "9", "voice": "1", "language": "Swedish"},
    "Annika": {"engine": "2", "lang": "9", "voice": "1", "language": "Swedish"},
    "Ingrid": {"engine": "4", "lang": "9", "voice": "2", "language": "Swedish"},
    "Sven": {"engine": "2", "lang": "9", "voice": "2", "language": "Swedish"},
    "Oskar": {"engine": "4", "lang": "9", "voice": "3", "language": "Swedish"},
    "Astrid": {"engine": "7", "lang": "9", "voice": "1", "language": "Swedish"},
    "Gustav": {"engine": "7", "lang": "9", "voice": "2", "language": "Swedish"},
    # Thai
    "Sarawut": {"engine": "3", "lang": "26", "voice": "1", "language": "Thai"},
    "Somsi": {"engine": "3", "lang": "26", "voice": "2", "language": "Thai"},
    # Turkish
    "Aylin": {"engine": "4", "lang": "16", "voice": "1", "language": "Turkish"},
    "Kerem": {"engine": "2", "lang": "16", "voice": "1", "language": "Turkish"},
    "Selin": {"engine": "2", "lang": "16", "voice": "3", "language": "Turkish"},
    "Zeynep": {"engine": "2", "lang": "16", "voice": "2", "language": "Turkish"},
    "Zehra": {"engine": "7", "lang": "16", "voice": "1", "language": "Turkish"},
    "Eymen": {"engine": "7", "lang": "16", "voice": "2", "language": "Turkish"},
    # Chinese
    "Kaho": {"engine": "3", "lang": "10", "voice": "6", "language": "Chinese"},
    "Kayan": {"engine": "3", "lang": "10", "voice": "7", "language": "Chinese"},
    "Liang": {"engine": "3", "lang": "10", "voice": "4", "language": "Chinese"},
    "Lily": {"engine": "3", "lang": "10", "voice": "1", "language": "Chinese"},
    "Linlin": {"engine": "2", "lang": "10", "voice": "1", "language": "Chinese"},
    "Lisheng": {"engine": "2", "lang": "10", "voice": "2", "language": "Chinese"},
    "Qiang": {"engine": "3", "lang": "10", "voice": "5", "language": "Chinese"},
    "Sin-Ji": {"engine": "4", "lang": "10", "voice": "1", "language": "Chinese"},
    "Ya-Ling": {"engine": "4", "lang": "10", "voice": "2", "language": "Chinese"},
    "Yafrang": {"engine": "3", "lang": "10", "voice": "8", "language": "Chinese"},
    "Hui": {"engine": "3", "lang": "10", "voice": "3", "language": "Chinese"},
    "Ting-Ting": {"engine": "4", "lang": "10", "voice": "4", "language": "Chinese"},
    "Chia-ling": {"engine": "7", "lang": "10", "voice": "1", "language": "Chinese"},
    "Chia-hao": {"engine": "7", "lang": "10", "voice": "2", "language": "Chinese"},
    "Yan": {"engine": "7", "lang": "10", "voice": "3", "language": "Chinese"},
    "Chan": {"engine": "7", "lang": "10", "voice": "4", "language": "Chinese"},
    # Basque
    "Arantxa": {"engine": "4", "lang": "22", "voice": "1", "language": "Basque"},
    # Hindi
    "Lekha": {"engine": "4", "lang": "24", "voice": "1", "language": "Hindi"},
    "Swathi": {"engine": "7", "lang": "24", "voice": "1", "language": "Hindi"},
    "Karan": {"engine": "7", "lang": "24", "voice": "2", "language": "Hindi"},
    # Indonesian
    "Damayanti": {"engine": "4", "lang": "28", "voice": "1", "language": "Indonesian"},
    "Putri": {"engine": "7", "lang": "28", "voice": "1", "language": "Indonesian"},
    "Bintang": {"engine": "7", "lang": "28", "voice": "2", "language": "Indonesian"},
    # Hungarian
    "Eszter": {"engine": "4", "lang": "29", "voice": "1", "language": "Hungarian"},
    "Flora": {"engine": "7", "lang": "29", "voice": "1", "language": "Hungarian"},
    "Laszlo": {"engine": "7", "lang": "29", "voice": "2", "language": "Hungarian"},
    # Slovak
    "Nadeja": {"engine": "4", "lang": "37", "voice": "3", "language": "Slovak"},
    "Eliska": {"engine": "7", "lang": "37", "voice": "1", "language": "Slovak"},
    # Ukrainian
    "Vira": {"engine": "7", "lang": "40", "voice": "1", "language": "Ukrainian"},
    # Vietnamese
    "Nguyet": {"engine": "7", "lang": "41", "voice": "1", "language": "Vietnamese"},
    "Phuong": {"engine": "7", "lang": "41", "voice": "2", "language": "Vietnamese"},
    # Filipino
    "Mayumi": {"engine": "7", "lang": "32", "voice": "1", "language": "Filipino"},
    "Datu": {"engine": "7", "lang": "32", "voice": "2", "language": "Filipino"}
}

async def generate_oddcast_audio(text: str, voice_config: dict):
    """Genera audio usando Oddcast TTS"""
    params = {
        "EID": voice_config["engine"],
        "LID": voice_config["lang"],
        "VID": voice_config["voice"],
        "TXT": text,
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
    return {
        "success": False,
        "message": "Parameters 'voice' and 'text' are required. Use /voices to see available options.",
        "developers": "El Impaciente and David Treminio"
    }

@app.get("/tts")
@app.get("/generate")
@app.get("/api/tts")
async def text_to_speech(voice: str = "", text: str = ""):
    if not voice or not text:
        return JSONResponse(
            content={
                "success": False,
                "message": "Parameters 'voice' and 'text' are required"
            },
            status_code=400
        )
    
    if len(text) > MAX_CHARS:
        return JSONResponse(
            content={
                "success": False,
                "message": f"Character limit exceeded. Maximum {MAX_CHARS} characters allowed."
            },
            status_code=400
        )
    
    if voice not in VOICES:
        return JSONResponse(
            content={
                "success": False,
                "message": f"Voice '{voice}' not found."
            },
            status_code=404
        )
    
    try:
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
                "success": False,
                "message": f"Error processing request: {str(e)}"
            },
            status_code=500
        )

@app.get("/voices")
@app.get("/api/voices")
async def list_voices():
    """Lista voces agrupadas jerárquicamente por idioma"""
    languages = {}
    
    for name, info in VOICES.items():
        lang = info["language"]
        if lang not in languages:
            languages[lang] = []
        languages[lang].append({
            "id": name,
            "name": name
        })
    
    # Ordenar idiomas alfabéticamente
    sorted_languages = dict(sorted(languages.items()))
    
    return {
        "success": True,
        "total_voices": len(VOICES),
        "total_languages": len(sorted_languages),
        "languages": sorted_languages
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
