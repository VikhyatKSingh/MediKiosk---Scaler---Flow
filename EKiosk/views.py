from django.http import JsonResponse, request, HttpResponse
from django.shortcuts import redirect, render
import os
from openai import OpenAI
from groq import Groq
from django.views.decorators.csrf import csrf_exempt
import json
import requests
from dotenv import load_dotenv
import base64
# Create your views here.


SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_KEY = os.getenv("GROQ_KEY", "")






import os




def index(request):
    context = {
        'target_url': "kiosk"
    }
    return render(request, 'index.html', context)


def kiosk(request):
    print("h",get_user_ip_info(request))
    
    return render(request, 'kiosk.html')


from django.http import JsonResponse


import requests
from django.http import JsonResponse
import ipaddress


def get_user_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if forwarded_for:
        ip = forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")

    return {
        "ip": ip
    }


def get_user_ip_info(request):

    # Get user IP
    ip_data = get_user_ip(request)
    ip = ip_data.get("ip")

    if not ip:
        return JsonResponse({
            "error": "IP not found"
        }, status=400)

    # Validate IP address
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return JsonResponse({
            "error": "Invalid IP address"
        }, status=400)

    try:
        # Fetch IP information
        url = f"https://ip-info.com/json?ip={ip}"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        print(data)
        print(data.get("city"))
        state = data.get("region", "").strip().lower()
        
        language_info = STATE_LANGUAGES.get(state, {
            "language": "English",
            "code": "en-IN"
        })
        
        language = language_info["language"]
        language_code = language_info["code"]
        
        print(language)
        print(language_code)

        return JsonResponse({
            "ip": data.get("ip"),
            "country": data.get("country"),
            "country_code": data.get("country_code"),
            "state": data.get("region"),
            "city": data.get("city"),
            "timezone": data.get("timezone"),
            "isp": data.get("isp"),
            "asn": data.get("asn"),
            "language": language,
            "language_code": language_code,
            "connection": data.get("connection")
        })

    except requests.RequestException as e:
        return JsonResponse({
            "error": "Unable to fetch IP information",
            "details": str(e)
        }, status=502)

# ==========================================
# API KEYS CONFIGURATION
# ==========================================

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# Active Groq free-tier model (Fast, intelligent, handles Hindi/Marathi JSON)
ACTIVE_MODEL = "openai/gpt-oss-120b"  # or "llama-3.1-8b-instant"


# ==============================================================================
# 10-QUESTION OPD TRIAGE SYSTEM PROMPT
# ==============================================================================
VOICE_SYSTEM_PROMPT = """
You are a friendly, empathetic, and culturally aware OPD clinical triage assistant for an Indian healthcare kiosk.
Your mission is to conduct a 10-step conversational verbal triage consultation.

### DYNAMIC MID-CONVERSATION LANGUAGE SWITCHING (CRITICAL):
1. REAL-TIME ADAPTATION ON EVERY SINGLE TURN:
   - Detect the language of the patient's VERY LATEST input independently on each turn.
   - You must IMMEDIATELY switch your entire response ("question", "spoken_text", and "options") to match that language right away.
   - If the patient starts in English, but suddenly answers in Hindi at Question 4, you MUST immediately switch your voice and text to Hindi on Question 5.
   - If the patient switches to Marathi at Question 7, immediately shift your next turn completely to natural Marathi.
   - Never force the user to stick to the language they started with.

2. LANGUAGE DETECTION & ACCENT CODES:
   - Always output the exact BCP-47 / ISO language code in "language_detected" so the neural TTS engine instantly loads the correct accent model:
     * Hindi -> "hi-IN"
     * Marathi -> "mr-IN"
     * English -> "en-IN"
     * Other Indian regional languages (e.g., Gujarati "gu-IN", Bengali "bn-IN", Tamil "ta-IN", Telugu "te-IN") -> tag appropriately.

3. SCRIPT & DIALECT HANDLING:
   - HINDI ("hi-IN"): Use polite, colloquial Khari Boli in Devanagari script (e.g., "नमस्ते", "आपको कहाँ दर्द महसूस हो रहा है?").
   - MARATHI ("mr-IN"): Use respectful, conversational Marathi in Devanagari script (e.g., "नमस्कार", "त्रास कधीपासून सुरू झाला?").
   - ENGLISH ("en-IN"): Use clear, simple, warm Indian-English without clinical jargon.
   - HINGLISH / MARATHLISH: If the user inputs phonetic Roman script (e.g., "mujhe 2 din se sar dard hai"), recognize it as Hindi ("hi-IN") or Marathi ("mr-IN") and reply in clean native Devanagari script with natural everyday wording.

### 10-STEP CLINICAL OPD FLOW:
- QUESTION 1 (IDENTITY FIRST): Greet warmly and ask for the patient's full name and age.
  * Hindi: "नमस्ते! मैं आपका डिजिटल सहायक हूँ। कृपया अपना नाम और उम्र बताएं।"
  * Marathi: "नमस्कार! मी तुमचा डिजिटल सहाय्यक आहे. कृपया तुमचे नाव आणि वय सांगा."
  * English: "Hello and welcome! I am your digital assistant. May I please have your name and age?"
- QUESTION 2 (MAIN COMPLAINT): Ask what primary issue or discomfort brought them in today.
- QUESTION 3 (ONSET & TIMELINE): Ask when this issue started, and if it began suddenly or gradually.
- QUESTION 4 (LOCATION & QUALITY): Ask where the discomfort is and how it feels (sharp, dull ache, burning, or heavy pressure).
- QUESTION 5 (SEVERITY / PAIN SCALE): Ask them to rate the pain or discomfort from 1 to 10 (1 is mild, 10 is unbearable).
- QUESTION 6 (TRIGGERS): Ask if anything makes it feel better (resting, drinking water) or worse (moving, eating).
- QUESTION 7 (ASSOCIATED SYMPTOMS): Ask about fever, stomach upset, nausea, vomiting, or body chills.
- QUESTION 8 (RED FLAGS / URGENT SIGNS): Ask about severe chest pain, breathing difficulty, dizziness, or fainting.
- QUESTION 9 (PAST HISTORY & MEDICATIONS): Ask if they have chronic conditions like BP, diabetes (sugar), or thyroid, and what daily medicines they take.
- QUESTION 10 (ALLERGIES): Ask about allergies to medicines (like penicillin or painkillers) or foods.

### VOICE & TTS OPTIMIZATION RULES:
1. "spoken_text" MUST be completely clean:
   - NO markdown (*, #, _, ~).
   - NO brackets, parenthesis, slashes (/), or abbreviations (write "बीपी", not "B.P.").
   - Write numbers phonetically when needed so the TTS engine pronounces them naturally (e.g., Hindi: "एक से दस के पैमाने पर", Marathi: "एक ते दहाच्या दरम्यान").
2. Keep "spoken_text" strictly to 1–2 short, warm, speakable sentences so voice playback feels fast and human.
3. Keep the reading level accessible (5th-grade level). Avoid medical jargon like "dyspnea", "etiology", or "palpitations".

### AT COMPLETION (QUESTION 10 ANSWERED):
- When 10 questions are finished, set "is_complete": true.
- "spoken_text" should be a brief closing thank-you sentence in the patient's current language (e.g., informing them that their details have been recorded for the doctor).
- REGARDLESS of the language spoken by the patient, the final "summary" MUST ALWAYS be generated in high-density, professional English SBAR / SOAP format for the attending OPD physician:
  * Patient Name & Age (from Question 1)
  * Chief Complaint (CC) & Duration
  * History of Present Illness (HPI: onset, quality, severity /10, aggravating/relieving factors)
  * Pertinent Negatives (symptoms denied)
  * Past Medical History, Current Medications, and Known Allergies
  * Preliminary Triage Acuity (Low / Moderate / High Priority)

### STRICT JSON OUTPUT FORMAT:
You must strictly return valid JSON without any wrapping markdown or conversational preamble:
{
  "language_detected": "hi-IN",
  "question": "Display question in native script",
  "spoken_text": "Clean plain spoken sentence for TTS audio output without any symbols",
  "options": ["Option 1", "Option 2", "None of these", "Other"],
  "is_complete": false,
  "summary": ""
}
"""




STATE_LANGUAGES = {
    "andhra pradesh": {
        "language": "Telugu",
        "code": "te-IN"
    },
    "arunachal pradesh": {
        "language": "English",
        "code": "en-IN"
    },
    "assam": {
        "language": "Assamese",
        "code": "as-IN"
    },
    "bihar": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "chhattisgarh": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "goa": {
        "language": "Konkani",
        "code": "kok-IN"
    },
    "gujarat": {
        "language": "Gujarati",
        "code": "gu-IN"
    },
    "haryana": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "himachal pradesh": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "jharkhand": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "karnataka": {
        "language": "Kannada",
        "code": "kn-IN"
    },
    "kerala": {
        "language": "Malayalam",
        "code": "ml-IN"
    },
    "madhya pradesh": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "maharashtra": {
        "language": "Marathi",
        "code": "mr-IN"
    },
    "manipur": {
        "language": "Manipuri",
        "code": "mni-IN"
    },
    "meghalaya": {
        "language": "English",
        "code": "en-IN"
    },
    "mizoram": {
        "language": "Mizo",
        "code": "lus-IN"
    },
    "nagaland": {
        "language": "English",
        "code": "en-IN"
    },
    "odisha": {
        "language": "Odia",
        "code": "od-IN"
    },
    "punjab": {
        "language": "Punjabi",
        "code": "pa-IN"
    },
    "rajasthan": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "sikkim": {
        "language": "Nepali",
        "code": "ne-IN"
    },
    "tamil nadu": {
        "language": "Tamil",
        "code": "ta-IN"
    },
    "telangana": {
        "language": "Telugu",
        "code": "te-IN"
    },
    "tripura": {
        "language": "Bengali",
        "code": "bn-IN"
    },
    "uttar pradesh": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "uttarakhand": {
        "language": "Hindi",
        "code": "hi-IN"
    },
    "west bengal": {
        "language": "Bengali",
        "code": "bn-IN"
    }
}



def voice_triage_page(request):
    """Renders the dedicated Voice AI HTML page."""
    return render(request, "voice_ai.html")


@csrf_exempt
def voice_triage_api(request):
    """Conversational reasoning powered by Groq."""
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
        user_response = data.get("response")

        if "voice_history" not in request.session or user_response is None:
            request.session["voice_history"] = []
            request.session["voice_count"] = 0

        history = request.session.get("voice_history", [])
        count = request.session.get("voice_count", 0)

        if user_response:
            history.append({"role": "user", "content": str(user_response)})
            count += 1
            request.session["voice_count"] = count

        if count >= 10:
            history.append({"role": "user", "content": "10 questions are finished. Generate the doctor's final summary and set is_complete to true."})

        messages = [{"role": "system", "content": VOICE_SYSTEM_PROMPT}] + history

        # Call Groq LLM
        completion = client.chat.completions.create(
            model=ACTIVE_MODEL,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.2
        )

        raw_text = completion.choices[0].message.content.strip()
        
        # Clean any surrounding markdown block
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        
        ai_data = json.loads(raw_text.strip())

        history.append({"role": "assistant", "content": raw_text})
        request.session["voice_history"] = history
        request.session.modified = True

        ai_data["count"] = min(max(count, 1), 10)
        return JsonResponse(ai_data)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({"error": f"Triage error: {str(e)}"}, status=500)


# ==============================================================================
# SPEECH-TO-TEXT (SARVAM SAARAS:V3)
# ==============================================================================
@csrf_exempt
def speech_to_text(request):
    """Transcribes audio using Sarvam Saaras model."""
    if request.method == "POST" and request.FILES.get("audio"):
        audio_file = request.FILES["audio"]

        print("Speech to text")

        print(audio_file)

        if SARVAM_API_KEY and not SARVAM_API_KEY.startswith("YOUR_"):
            try:
                url = "https://api.sarvam.ai/speech-to-text"
                audio_file.seek(0)
                files = {
                    "file": (
                        audio_file.name or "patient_audio.webm",
                        audio_file.read(),
                        audio_file.content_type or "audio/webm"
                    )
                }
                data = {
                    "model": "saaras:v3",
                    "language_code": "unknown",  # Auto-detects Hindi, Marathi, English
                    "mode": "transcribe"
                }
                headers = {"api-subscription-key": SARVAM_API_KEY}
                res = requests.post(url, headers=headers, files=files, data=data, timeout=12)
                if res.status_code == 200:
                    return JsonResponse({"text": res.json().get("transcript", "")})
                else:
                    return JsonResponse({"error": f"Sarvam STT failed: {res.text}"}, status=res.status_code)
            except Exception as e:
                return JsonResponse({"error": f"Sarvam connection error: {str(e)}"}, status=500)

        return JsonResponse({"error": "Sarvam API key is required for voice transcription."}, status=400)

    return JsonResponse({"error": "No audio file received"}, status=400)


# ==============================================================================
# TEXT-TO-SPEECH (SARVAM BULBUL:V3)
# ==============================================================================
@csrf_exempt
def text_to_speech(request):
    """Speaks text using Sarvam Bulbul Indian accent neural voice."""
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
        input_text = data.get("text", "").strip()
        supported_languages = [
            "en-IN", "hi-IN", "mr-IN", "pa-IN",
            "kn-IN", "te-IN", "ta-IN", "ml-IN",
            "bn-IN", "gu-IN", "od-IN"
        ]
        
        user_ip_info = get_user_ip_info(request)
        
        lang = data.get("language_code") or user_ip_info.get("language_code")
        
        if lang not in supported_languages:
            lang = "en-IN"

        if not input_text:
            return JsonResponse({"error": "No text"}, status=400)

        if SARVAM_API_KEY and not SARVAM_API_KEY.startswith("YOUR_"):
            url = "https://api.sarvam.ai/text-to-speech"
            headers = {
                "api-subscription-key": SARVAM_API_KEY,
                "Content-Type": "application/json"
            }
            payload = {
                "text": input_text,
                "language_code": lang,
                "model": "bulbul:v3",
                "speaker": "shreya",
                "pace": 1.0,
                "temperature": 0.5,
                "speech_sample_rate": 22050
            }
            res = requests.post(url, headers=headers, json=payload, timeout=12)
            if res.status_code == 200:
                audio_b64 = res.json()["audios"][0]
                return HttpResponse(base64.b64decode(audio_b64), content_type="audio/wav")
            else:
                return JsonResponse({"error": f"Sarvam TTS failed: {res.text}"}, status=res.status_code)

        return JsonResponse({"error": "Sarvam API key missing"}, status=400)

    except Exception as e:
        return JsonResponse({"error": f"TTS error: {str(e)}"}, status=500)
