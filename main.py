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

# Mapeo de códigos de idioma a nombres completos
LANG_NAMES = {
    "ar": "Arabic", "ca": "Catalan", "cs": "Czech", "da": "Danish", "de": "German",
    "el": "Greek", "en": "English", "eo": "Esperanto", "es": "Spanish", "fi": "Finnish",
    "fr": "French", "gl": "Galician", "it": "Italian", "ja": "Japanese", "ko": "Korean",
    "nl": "Dutch", "no": "Norwegian", "pl": "Polish", "pt": "Portuguese", "ro": "Romanian",
    "ru": "Russian", "sv": "Swedish", "th": "Thai", "tr": "Turkish", "zh": "Chinese",
    "eu": "Basque", "hi": "Hindi", "id": "Indonesian", "hu": "Hungarian", "sk": "Slovak",
    "uk": "Ukrainian", "vi": "Vietnamese", "fil": "Filipino"
}

# Diccionario de voces estructurado (VOICES_BY_LANGUAGE)
# Usamos el nombre como clave única para el endpoint /tts
VOICES_DATA = {
    "ar": [
        {"name": "Laila", "engine": "2", "lang": "27", "voice": "2", "display": "Laila"},
        {"name": "Tarik", "engine": "2", "lang": "27", "voice": "1", "display": "Tarik"},
        {"name": "Maged", "engine": "4", "lang": "27", "voice": "1", "display": "Maged"},
        {"name": "Amina", "engine": "7", "lang": "27", "voice": "1", "display": "Amina"},
        {"name": "Jamal", "engine": "7", "lang": "27", "voice": "2", "display": "Jamal"}
    ],
    "ca": [
        {"name": "Empar", "engine": "2", "lang": "5", "voice": "3", "display": "Empar (Valencian)"},
        {"name": "Jordi", "engine": "2", "lang": "5", "voice": "2", "display": "Jordi (Catalan)"},
        {"name": "Montserrat", "engine": "2", "lang": "5", "voice": "1", "display": "Montserrat (Catalan)"},
        {"name": "Nuria", "engine": "4", "lang": "5", "voice": "1", "display": "Nuria"}
    ],
    "cs": [
        {"name": "Zuzana", "engine": "4", "lang": "18", "voice": "1", "display": "Zuzana"},
        {"name": "Pavla", "engine": "7", "lang": "18", "voice": "1", "display": "Pavla"}
    ],
    "da": [
        {"name": "Frida", "engine": "2", "lang": "19", "voice": "1", "display": "Frida"},
        {"name": "Ida", "engine": "4", "lang": "19", "voice": "1", "display": "Ida"},
        {"name": "Magnus", "engine": "2", "lang": "19", "voice": "2", "display": "Magnus"},
        {"name": "Nanna", "engine": "4", "lang": "19", "voice": "2", "display": "Nanna"},
        {"name": "Dagny", "engine": "7", "lang": "19", "voice": "1", "display": "Dagny"},
        {"name": "Erik", "engine": "7", "lang": "19", "voice": "2", "display": "Erik"}
    ],
    "de": [
        {"name": "Katrin", "engine": "2", "lang": "3", "voice": "3", "display": "Katrin"},
        {"name": "Klara", "engine": "1", "lang": "3", "voice": "1", "display": "Klara"},
        {"name": "Reiner", "engine": "1", "lang": "3", "voice": "2", "display": "Reiner"},
        {"name": "Stefan", "engine": "2", "lang": "3", "voice": "2", "display": "Stefan"},
        {"name": "Steffi", "engine": "4", "lang": "3", "voice": "1", "display": "Steffi"},
        {"name": "Ulrike", "engine": "2", "lang": "3", "voice": "1", "display": "Ulrike"},
        {"name": "Yannick", "engine": "4", "lang": "3", "voice": "2", "display": "Yannick"},
        {"name": "Anna", "engine": "4", "lang": "3", "voice": "3", "display": "Anna"},
        {"name": "Hilda", "engine": "7", "lang": "3", "voice": "1", "display": "Hilda"},
        {"name": "Heinz", "engine": "7", "lang": "3", "voice": "2", "display": "Heinz"}
    ],
    "el": [
        {"name": "Afroditi", "engine": "2", "lang": "8", "voice": "1", "display": "Afroditi"},
        {"name": "Artemis", "engine": "2", "lang": "8", "voice": "2", "display": "Artemis"},
        {"name": "Nikos", "engine": "2", "lang": "8", "voice": "3", "display": "Nikos"},
        {"name": "Alexandros", "engine": "4", "lang": "8", "voice": "1", "display": "Alexandros"},
        {"name": "Eleni", "engine": "7", "lang": "8", "voice": "1", "display": "Eleni"},
        {"name": "Giorgos", "engine": "7", "lang": "8", "voice": "2", "display": "Giorgos"}
    ],
    "en": [
        {"name": "Alan", "engine": "2", "lang": "1", "voice": "9", "display": "Alan (Australian)"},
        {"name": "Allison", "engine": "2", "lang": "1", "voice": "7", "display": "Allison (US)"},
        {"name": "Ashley", "engine": "3", "lang": "1", "voice": "6", "display": "Ashley (US)"},
        {"name": "Beth", "engine": "3", "lang": "1", "voice": "8", "display": "Beth (US)"},
        {"name": "Bridget", "engine": "3", "lang": "1", "voice": "4", "display": "Bridget (UK)"},
        {"name": "Catherine", "engine": "2", "lang": "1", "voice": "6", "display": "Catherine (UK)"},
        {"name": "Charles", "engine": "1", "lang": "1", "voice": "6", "display": "Charles (UK)"},
        {"name": "Clair", "engine": "1", "lang": "1", "voice": "3", "display": "Clair (US)"},
        {"name": "Crystal", "engine": "1", "lang": "1", "voice": "1", "display": "Crystal (US)"},
        {"name": "Daniel", "engine": "4", "lang": "1", "voice": "5", "display": "Daniel (UK)"},
        {"name": "Dave", "engine": "2", "lang": "1", "voice": "2", "display": "Dave (US)"},
        {"name": "Elizabeth", "engine": "2", "lang": "1", "voice": "4", "display": "Elizabeth (UK)"},
        {"name": "Emily", "engine": "4", "lang": "1", "voice": "6", "display": "Emily (US)"},
        {"name": "Grace", "engine": "2", "lang": "1", "voice": "10", "display": "Grace (Australian)"},
        {"name": "Hugh", "engine": "3", "lang": "1", "voice": "5", "display": "Hugh (UK)"},
        {"name": "James", "engine": "3", "lang": "1", "voice": "7", "display": "James (US)"},
        {"name": "Jennifer", "engine": "4", "lang": "1", "voice": "1", "display": "Jennifer (US)"},
        {"name": "Jill", "engine": "4", "lang": "1", "voice": "2", "display": "Jill (US)"},
        {"name": "Julie", "engine": "3", "lang": "1", "voice": "3", "display": "Julie (US)"},
        {"name": "Karen", "engine": "4", "lang": "1", "voice": "4", "display": "Karen (Canadian)"},
        {"name": "Kate", "engine": "3", "lang": "1", "voice": "1", "display": "Kate (US)"},
        {"name": "Kenneth", "engine": "2", "lang": "1", "voice": "3", "display": "Kenneth (US)"},
        {"name": "Mike", "engine": "1", "lang": "1", "voice": "2", "display": "Mike (US)"},
        {"name": "Moira", "engine": "4", "lang": "1", "voice": "8", "display": "Moira (Irish)"},
        {"name": "Paul", "engine": "3", "lang": "1", "voice": "2", "display": "Paul (US)"},
        {"name": "Rich", "engine": "1", "lang": "1", "voice": "4", "display": "Rich (US)"},
        {"name": "Sangeeta", "engine": "4", "lang": "1", "voice": "9", "display": "Sangeeta (Indian)"},
        {"name": "Serena", "engine": "4", "lang": "1", "voice": "7", "display": "Serena (UK)"},
        {"name": "Simon", "engine": "2", "lang": "1", "voice": "5", "display": "Simon (UK)"},
        {"name": "Steven", "engine": "2", "lang": "1", "voice": "8", "display": "Steven (US)"},
        {"name": "Susan", "engine": "2", "lang": "1", "voice": "1", "display": "Susan (US)"},
        {"name": "Tom", "engine": "4", "lang": "1", "voice": "3", "display": "Tom (US)"},
        {"name": "Veena", "engine": "2", "lang": "1", "voice": "11", "display": "Veena (Indian)"},
        {"name": "Lee", "engine": "4", "lang": "1", "voice": "10", "display": "Lee (Australian)"},
        {"name": "Samantha", "engine": "4", "lang": "1", "voice": "11", "display": "Samantha (US)"},
        {"name": "Fiona", "engine": "4", "lang": "1", "voice": "12", "display": "Fiona (Scottish)"},
        {"name": "Tessa", "engine": "4", "lang": "1", "voice": "13", "display": "Tessa (South African)"},
        {"name": "Olivia", "engine": "7", "lang": "1", "voice": "1", "display": "Olivia (UK)"},
        {"name": "Oliver", "engine": "7", "lang": "1", "voice": "2", "display": "Oliver (UK)"},
        {"name": "Matilda", "engine": "7", "lang": "1", "voice": "3", "display": "Matilda (Australian)"},
        {"name": "Lakshmi", "engine": "7", "lang": "1", "voice": "5", "display": "Lakshmi (Indian)"},
        {"name": "Prashant", "engine": "7", "lang": "1", "voice": "6", "display": "Prashant (Indian)"},
        {"name": "Brenda", "engine": "7", "lang": "1", "voice": "7", "display": "Brenda (US)"},
        {"name": "Bigdude", "engine": "6", "lang": "1", "voice": "1", "display": "Bigdude"},
        {"name": "Giant", "engine": "6", "lang": "1", "voice": "2", "display": "Giant"},
        {"name": "Male", "engine": "6", "lang": "1", "voice": "3", "display": "Male"},
        {"name": "Female", "engine": "6", "lang": "1", "voice": "4", "display": "Female"},
        {"name": "Wee One", "engine": "6", "lang": "1", "voice": "5", "display": "Wee One (Child)"},
        {"name": "Old Woman", "engine": "6", "lang": "1", "voice": "6", "display": "Old Woman"},
        {"name": "Robotoid", "engine": "6", "lang": "1", "voice": "7", "display": "Robotoid"},
        {"name": "Martian", "engine": "6", "lang": "1", "voice": "8", "display": "Martian"},
        {"name": "Munchkin", "engine": "6", "lang": "1", "voice": "9", "display": "Munchkin"},
        {"name": "Colossus", "engine": "6", "lang": "1", "voice": "10", "display": "Colossus"},
        {"name": "Mellow Yellow I", "engine": "6", "lang": "1", "voice": "11", "display": "Mellow Yellow I"},
        {"name": "Mellow Yellow II", "engine": "6", "lang": "1", "voice": "12", "display": "Mellow Yellow II"},
        {"name": "Crisper", "engine": "6", "lang": "1", "voice": "13", "display": "Crisper"},
        {"name": "Fast Fred", "engine": "6", "lang": "1", "voice": "15", "display": "Fast Fred"},
        {"name": "Troll", "engine": "6", "lang": "1", "voice": "16", "display": "Troll"},
        {"name": "Nerd", "engine": "6", "lang": "1", "voice": "17", "display": "Nerd"},
        {"name": "Milk Toast", "engine": "6", "lang": "1", "voice": "18", "display": "Milk Toast"},
        {"name": "Tipsy", "engine": "6", "lang": "1", "voice": "19", "display": "Tipsy"},
        {"name": "Choirboy I", "engine": "6", "lang": "1", "voice": "20", "display": "Choirboy I"},
        {"name": "Choirboy II", "engine": "6", "lang": "1", "voice": "21", "display": "Choirboy II"}
    ],
    "eo": [
        {"name": "Ludoviko", "engine": "2", "lang": "31", "voice": "1", "display": "Ludoviko"}
    ],
    "es": [
        {"name": "Alberto", "engine": "1", "lang": "2", "voice": "2", "display": "Alberto (Mexican)"},
        {"name": "Carlos", "engine": "2", "lang": "2", "voice": "7", "display": "Carlos (American)"},
        {"name": "Carmen", "engine": "2", "lang": "2", "voice": "1", "display": "Carmen (Castilian)"},
        {"name": "Diego_AR", "name_api": "Diego", "engine": "2", "lang": "2", "voice": "4", "display": "Diego (Argentine)"},
        {"name": "Diego_ES", "name_api": "Diego", "engine": "4", "lang": "2", "voice": "1", "display": "Diego (Castilian)"},
        {"name": "Esperanza", "engine": "2", "lang": "2", "voice": "5", "display": "Esperanza (Mexican)"},
        {"name": "Francisco", "engine": "3", "lang": "2", "voice": "2", "display": "Francisco (Mexican)"},
        {"name": "Francisca", "engine": "2", "lang": "2", "voice": "3", "display": "Francisca (Chilean)"},
        {"name": "Gloria", "engine": "3", "lang": "2", "voice": "3", "display": "Gloria (Mexican)"},
        {"name": "Isabel", "engine": "4", "lang": "2", "voice": "2", "display": "Isabel (Castilian)"},
        {"name": "Jorge", "engine": "2", "lang": "2", "voice": "6", "display": "Jorge (Castilian)"},
        {"name": "Juan", "engine": "2", "lang": "2", "voice": "2", "display": "Juan (Castilian)"},
        {"name": "Leonor", "engine": "2", "lang": "2", "voice": "9", "display": "Leonor (Castilian)"},
        {"name": "Monica", "engine": "4", "lang": "2", "voice": "3", "display": "Monica (American)"},
        {"name": "Paulina", "engine": "4", "lang": "2", "voice": "4", "display": "Paulina (Mexican)"},
        {"name": "Rosa", "engine": "1", "lang": "2", "voice": "1", "display": "Rosa (Latin American)"},
        {"name": "Soledad", "engine": "2", "lang": "2", "voice": "8", "display": "Soledad (American)"},
        {"name": "Violeta", "engine": "3", "lang": "2", "voice": "1", "display": "Violeta (Mexican)"},
        {"name": "Ximena", "engine": "2", "lang": "2", "voice": "10", "display": "Ximena (American)"},
        {"name": "Javier", "engine": "4", "lang": "2", "voice": "5", "display": "Javier (Mexican)"}
    ],
    "fi": [
        {"name": "Marko", "engine": "2", "lang": "23", "voice": "2", "display": "Marko"},
        {"name": "Milla", "engine": "2", "lang": "23", "voice": "1", "display": "Milla"},
        {"name": "Mikko", "engine": "4", "lang": "23", "voice": "1", "display": "Mikko"},
        {"name": "Sanna", "engine": "7", "lang": "23", "voice": "1", "display": "Sanna"}
    ],
    "fr": [
        {"name": "Alain", "engine": "1", "lang": "4", "voice": "2", "display": "Alain (European)"},
        {"name": "Bernard", "engine": "2", "lang": "4", "voice": "2", "display": "Bernard (European)"},
        {"name": "Charlotte", "engine": "2", "lang": "4", "voice": "5", "display": "Charlotte (Canadian)"},
        {"name": "Chloe", "engine": "3", "lang": "4", "voice": "1", "display": "Chloe (Canadian)"},
        {"name": "Felix", "engine": "4", "lang": "4", "voice": "1", "display": "Felix (Canadian)"},
        {"name": "Florence", "engine": "2", "lang": "4", "voice": "4", "display": "Florence (European)"},
        {"name": "Jolie", "engine": "2", "lang": "4", "voice": "3", "display": "Jolie (European)"},
        {"name": "Juliette", "engine": "1", "lang": "4", "voice": "1", "display": "Juliette (European)"},
        {"name": "Julie", "engine": "4", "lang": "4", "voice": "2", "display": "Julie (Canadian)"},
        {"name": "Leo", "engine": "3", "lang": "4", "voice": "2", "display": "Leo (Canadian)"},
        {"name": "Pierre", "engine": "1", "lang": "4", "voice": "3", "display": "Pierre (Canadian)"},
        {"name": "Sebastien", "engine": "4", "lang": "4", "voice": "3", "display": "Sebastien (European)"},
        {"name": "Sophie", "engine": "2", "lang": "4", "voice": "1", "display": "Sophie (European)"},
        {"name": "Virginie", "engine": "4", "lang": "4", "voice": "4", "display": "Virginie (European)"},
        {"name": "Thomas", "engine": "4", "lang": "4", "voice": "5", "display": "Thomas (European)"},
        {"name": "Beatrice", "engine": "7", "lang": "4", "voice": "1", "display": "Beatrice"},
        {"name": "Antoine", "engine": "7", "lang": "4", "voice": "2", "display": "Antoine"},
        {"name": "Leonie", "engine": "7", "lang": "4", "voice": "3", "display": "Leonie (Canadian)"},
        {"name": "Gaspard", "engine": "7", "lang": "4", "voice": "4", "display": "Gaspard (Canadian)"}
    ],
    "gl": [{"name": "Carmela", "engine": "2", "lang": "15", "voice": "1", "display": "Carmela"}],
    "it": [
        {"name": "Fabio", "engine": "2", "lang": "7", "voice": "4", "display": "Fabio"},
        {"name": "Federica", "engine": "2", "lang": "7", "voice": "10", "display": "Federica"},
        {"name": "Giulia", "engine": "2", "lang": "7", "voice": "9", "display": "Giulia"},
        {"name": "Luca", "engine": "2", "lang": "7", "voice": "5", "display": "Luca"},
        {"name": "Marcello", "engine": "2", "lang": "7", "voice": "6", "display": "Marcello"},
        {"name": "Matteo", "engine": "2", "lang": "7", "voice": "8", "display": "Matteo"},
        {"name": "Paola", "engine": "2", "lang": "7", "voice": "1", "display": "Paola"},
        {"name": "Paolo", "engine": "4", "lang": "7", "voice": "1", "display": "Paolo"},
        {"name": "Roberto", "engine": "2", "lang": "7", "voice": "7", "display": "Roberto"},
        {"name": "Silvana", "engine": "2", "lang": "7", "voice": "2", "display": "Silvana"},
        {"name": "Silvia", "engine": "4", "lang": "7", "voice": "2", "display": "Silvia"},
        {"name": "Valentina", "engine": "2", "lang": "7", "voice": "3", "display": "Valentina"},
        {"name": "Bianca", "engine": "7", "lang": "7", "voice": "1", "display": "Bianca"},
        {"name": "Alessandro", "engine": "7", "lang": "7", "voice": "2", "display": "Alessandro"}
    ],
    "ja": [
        {"name": "Kyoko", "engine": "4", "lang": "12", "voice": "1", "display": "Kyoko"},
        {"name": "Misaki", "engine": "3", "lang": "12", "voice": "3", "display": "Misaki"},
        {"name": "Show", "engine": "3", "lang": "12", "voice": "2", "display": "Show"},
        {"name": "Himari", "engine": "7", "lang": "12", "voice": "1", "display": "Himari"},
        {"name": "Kaito", "engine": "7", "lang": "12", "voice": "2", "display": "Kaito"}
    ],
    "ko": [
        {"name": "Junwoo", "engine": "3", "lang": "13", "voice": "2", "display": "Junwoo"},
        {"name": "Yumi", "engine": "3", "lang": "13", "voice": "1", "display": "Yumi"},
        {"name": "Narae", "engine": "4", "lang": "13", "voice": "1", "display": "Narae"}
    ],
    "nl": [
        {"name": "Ellen", "engine": "4", "lang": "11", "voice": "1", "display": "Ellen (Belgian)"},
        {"name": "Saskia", "engine": "2", "lang": "11", "voice": "2", "display": "Saskia"},
        {"name": "Willem", "engine": "2", "lang": "11", "voice": "1", "display": "Willem"},
        {"name": "Clair_NL", "name_api": "Clair", "engine": "4", "lang": "11", "voice": "2", "display": "Clair"},
        {"name": "Xander", "engine": "4", "lang": "11", "voice": "4", "display": "Xander"},
        {"name": "Famke", "engine": "7", "lang": "11", "voice": "1", "display": "Famke"},
        {"name": "Dirk", "engine": "7", "lang": "11", "voice": "2", "display": "Dirk"}
    ],
    "no": [
        {"name": "Henrik", "engine": "2", "lang": "20", "voice": "2", "display": "Henrik"},
        {"name": "Nora", "engine": "4", "lang": "20", "voice": "1", "display": "Nora"},
        {"name": "Vilde", "engine": "2", "lang": "20", "voice": "1", "display": "Vilde"},
        {"name": "Stine", "engine": "4", "lang": "20", "voice": "2", "display": "Stine"},
        {"name": "Dagrun", "engine": "7", "lang": "20", "voice": "1", "display": "Dagrun"},
        {"name": "Lars", "engine": "7", "lang": "20", "voice": "2", "display": "Lars"}
    ],
    "pl": [
        {"name": "Agata", "engine": "4", "lang": "14", "voice": "1", "display": "Agata"},
        {"name": "Krzysztof", "engine": "2", "lang": "14", "voice": "2", "display": "Krzysztof"},
        {"name": "Zosia", "engine": "2", "lang": "14", "voice": "1", "display": "Zosia"},
        {"name": "Danota", "engine": "7", "lang": "14", "voice": "1", "display": "Danota"},
        {"name": "Wojciech", "engine": "7", "lang": "14", "voice": "2", "display": "Wojciech"}
    ],
    "pt": [
        {"name": "Amalia", "engine": "2", "lang": "6", "voice": "2", "display": "Amalia (European)"},
        {"name": "Eusebio", "engine": "2", "lang": "6", "voice": "3", "display": "Eusebio (European)"},
        {"name": "Gabriela", "engine": "2", "lang": "6", "voice": "1", "display": "Gabriela (Brazilian)"},
        {"name": "Helena", "engine": "3", "lang": "6", "voice": "1", "display": "Helena (Brazilian)"},
        {"name": "Madalena", "engine": "4", "lang": "6", "voice": "1", "display": "Madalena (European)"},
        {"name": "Rafael", "engine": "3", "lang": "6", "voice": "2", "display": "Rafael (Brazilian)"},
        {"name": "Raquel", "engine": "4", "lang": "6", "voice": "2", "display": "Raquel (Brazilian)"},
        {"name": "Joana", "engine": "4", "lang": "6", "voice": "3", "display": "Joana (European)"},
        {"name": "Ana_PT", "name_api": "Ana", "engine": "7", "lang": "6", "voice": "1", "display": "Ana (Brazilian)"},
        {"name": "Leonor_PT", "name_api": "Leonor", "engine": "7", "lang": "6", "voice": "3", "display": "Leonor"},
        {"name": "Tiago", "engine": "7", "lang": "6", "voice": "4", "display": "Tiago"}
    ],
    "ro": [
        {"name": "Ioana", "engine": "2", "lang": "30", "voice": "1", "display": "Ioana"},
        {"name": "Simona", "engine": "4", "lang": "30", "voice": "1", "display": "Simona"}
    ],
    "ru": [
        {"name": "Dmitri", "engine": "2", "lang": "21", "voice": "2", "display": "Dmitri"},
        {"name": "Katerina", "engine": "4", "lang": "21", "voice": "1", "display": "Katerina"},
        {"name": "Olga", "engine": "2", "lang": "21", "voice": "1", "display": "Olga"},
        {"name": "Milena", "engine": "4", "lang": "21", "voice": "2", "display": "Milena"}
    ],
    "sv": [
        {"name": "Alva", "engine": "4", "lang": "9", "voice": "1", "display": "Alva"},
        {"name": "Annika", "engine": "2", "lang": "9", "voice": "1", "display": "Annika"},
        {"name": "Ingrid", "engine": "4", "lang": "9", "voice": "2", "display": "Ingrid"},
        {"name": "Sven", "engine": "2", "lang": "9", "voice": "2", "display": "Sven"},
        {"name": "Oskar", "engine": "4", "lang": "9", "voice": "3", "display": "Oskar"},
        {"name": "Astrid", "engine": "7", "lang": "9", "voice": "1", "display": "Astrid"},
        {"name": "Gustav", "engine": "7", "lang": "9", "voice": "2", "display": "Gustav"}
    ],
    "th": [
        {"name": "Sarawut", "engine": "3", "lang": "26", "voice": "1", "display": "Sarawut"},
        {"name": "Somsi", "engine": "3", "lang": "26", "voice": "2", "display": "Somsi"}
    ],
    "tr": [
        {"name": "Aylin", "engine": "4", "lang": "16", "voice": "1", "display": "Aylin"},
        {"name": "Kerem", "engine": "2", "lang": "16", "voice": "1", "display": "Kerem"},
        {"name": "Selin", "engine": "2", "lang": "16", "voice": "3", "display": "Selin"},
        {"name": "Zeynep", "engine": "2", "lang": "16", "voice": "2", "display": "Zeynep"},
        {"name": "Zehra", "engine": "7", "lang": "16", "voice": "1", "display": "Zehra"},
        {"name": "Eymen", "engine": "7", "lang": "16", "voice": "2", "display": "Eymen"}
    ],
    "zh": [
        {"name": "Kaho", "engine": "3", "lang": "10", "voice": "6", "display": "Kaho (Cantonese)"},
        {"name": "Kayan", "engine": "3", "lang": "10", "voice": "7", "display": "Kayan (Cantonese)"},
        {"name": "Liang", "engine": "3", "lang": "10", "voice": "4", "display": "Liang (Mandarin)"},
        {"name": "Lily", "engine": "3", "lang": "10", "voice": "1", "display": "Lily (Mandarin)"},
        {"name": "Linlin", "engine": "2", "lang": "10", "voice": "1", "display": "Linlin (Mandarin)"},
        {"name": "Lisheng", "engine": "2", "lang": "10", "voice": "2", "display": "Lisheng (Mandarin)"},
        {"name": "Qiang", "engine": "3", "lang": "10", "voice": "5", "display": "Qiang (Mandarin)"},
        {"name": "Sin-Ji", "engine": "4", "lang": "10", "voice": "1", "display": "Sin-Ji (Cantonese)"},
        {"name": "Ya-Ling", "engine": "4", "lang": "10", "voice": "2", "display": "Ya-Ling (Taiwanese)"},
        {"name": "Yafrang", "engine": "3", "lang": "10", "voice": "8", "display": "Yafrang (Taiwanese)"},
        {"name": "Hui", "engine": "3", "lang": "10", "voice": "3", "display": "Hui (Mandarin)"},
        {"name": "Ting-Ting", "engine": "4", "lang": "10", "voice": "4", "display": "Ting-Ting (Mandarin)"},
        {"name": "Chia-ling", "engine": "7", "lang": "10", "voice": "1", "display": "Chia-ling (Taiwanese)"},
        {"name": "Chia-hao", "engine": "7", "lang": "10", "voice": "2", "display": "Chia-hao (Taiwanese)"},
        {"name": "Yan", "engine": "7", "lang": "10", "voice": "3", "display": "Yan (HK Cantonese)"},
        {"name": "Chan", "engine": "7", "lang": "10", "voice": "4", "display": "Chan (HK Cantonese)"}
    ],
    "eu": [{"name": "Arantxa", "engine": "4", "lang": "22", "voice": "1", "display": "Arantxa"}],
    "hi": [
        {"name": "Lekha", "engine": "4", "lang": "24", "voice": "1", "display": "Lekha"},
        {"name": "Swathi", "engine": "7", "lang": "24", "voice": "1", "display": "Swathi"},
        {"name": "Karan", "engine": "7", "lang": "24", "voice": "2", "display": "Karan"}
    ],
    "id": [
        {"name": "Damayanti", "engine": "4", "lang": "28", "voice": "1", "display": "Damayanti"},
        {"name": "Putri", "engine": "7", "lang": "28", "voice": "1", "display": "Putri"},
        {"name": "Bintang", "engine": "7", "lang": "28", "voice": "2", "display": "Bintang"}
    ],
    "hu": [
        {"name": "Eszter", "engine": "4", "lang": "29", "voice": "1", "display": "Eszter"},
        {"name": "Flora", "engine": "7", "lang": "29", "voice": "1", "display": "Flora"},
        {"name": "Laszlo", "engine": "7", "lang": "29", "voice": "2", "display": "Laszlo"}
    ],
    "sk": [
        {"name": "Nadeja", "engine": "4", "lang": "37", "voice": "3", "display": "Nadeja"},
        {"name": "Eliska", "engine": "7", "lang": "37", "voice": "1", "display": "Eliska"}
    ],
    "uk": [{"name": "Vira", "engine": "7", "lang": "40", "voice": "1", "display": "Vira"}],
    "vi": [
        {"name": "Nguyet", "engine": "7", "lang": "41", "voice": "1", "display": "Nguyet"},
        {"name": "Phuong", "engine": "7", "lang": "41", "voice": "2", "display": "Phuong"}
    ],
    "fil": [
        {"name": "Mayumi", "engine": "7", "lang": "32", "voice": "1", "display": "Mayumi"},
        {"name": "Datu", "engine": "7", "lang": "32", "voice": "2", "display": "Datu"}
    ]
}

# Diccionario plano para búsqueda rápida en /tts
FLAT_VOICES = {}
for lang_code, voices in VOICES_DATA.items():
    for v in voices:
        FLAT_VOICES[v["name"]] = v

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
            content={"success": False, "message": "Parameters 'voice' and 'text' are required"},
            status_code=400
        )
    
    if len(text) > MAX_CHARS:
        return JSONResponse(
            content={"success": False, "message": f"Character limit exceeded. Maximum {MAX_CHARS} characters allowed."},
            status_code=400
        )
    
    if voice not in FLAT_VOICES:
        return JSONResponse(
            content={"success": False, "message": f"Voice '{voice}' not found."},
            status_code=404
        )
    
    try:
        voice_config = FLAT_VOICES[voice]
        # Si tiene un nombre interno para la API de Oddcast, lo usamos
        api_voice_name = voice_config.get("name_api", voice_config["name"])
        # Clonamos la config para no modificar el original
        config_to_use = voice_config.copy()
        config_to_use["name"] = api_voice_name
        
        audio_data = await generate_oddcast_audio(text, config_to_use)
        audio_buffer = BytesIO(audio_data)
        audio_buffer.seek(0)
        
        return StreamingResponse(
            audio_buffer,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=audio.mp3"}
        )
        
    except Exception as e:
        return JSONResponse(
            content={"success": False, "message": f"Error processing request: {str(e)}"},
            status_code=500
        )

@app.get("/voices")
@app.get("/api/voices")
async def list_voices():
    """Lista voces agrupadas jerárquicamente por idioma con nombres completos"""
    result_languages = {}
    
    for code, voices in VOICES_DATA.items():
        lang_name = LANG_NAMES.get(code, code.upper())
        result_languages[lang_name] = [
            {"id": v["name"], "name": v["display"]}
            for v in voices
        ]
    
    # Ordenar idiomas alfabéticamente
    sorted_languages = dict(sorted(result_languages.items()))
    
    return {
        "success": True,
        "total_voices": len(FLAT_VOICES),
        "total_languages": len(sorted_languages),
        "languages": sorted_languages
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
