import os
import requests
import subprocess
import time

key_file = os.path.expanduser("~/.config/jarvis/.env")

with open(key_file) as f:
    API_KEY = f.read().strip().split("=", 1)[1]

URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"

def speak(text):
    print("JARVIS:", text)
    subprocess.run(["termux-tts-speak", text])

def listen():
    print("\nListening... Speak now!")
    result = subprocess.run(
        ["termux-speech-to-text"],
        capture_output=True,
        text=True,
        timeout=60
    )
    return result.stdout.strip()
def battery_status():
    result = subprocess.run(
        ["termux-battery-status"],
        capture_output=True,
        text=True
    )
    import json
    battery = json.loads(result.stdout)
    return f"Battery is {battery['percentage']} percent. Status: {battery['status']}."
def ask_gemini(question):
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KE
    }
    data = {
        "contents": [{
            "parts": [{"text": question}]
        }]
    }

    for attempt in range(3):
        try:
            response = requests.post(
                URL, headers=headers, json=data, timeout=90
            )

            if response.status_code == 200:
                return response.json()["candidates"][0]["content"]["parts"][0]["text"]

            print("API Error:", response.status_code, response.text[:500])

            if response.status_code in (429, 500, 503):
                time.sleep(3 * (attempt + 1))
                continue

            return "Gemini connection error."

        except requests.exceptions.RequestException as e:
            print("Connection error:", e)
            time.sleep(3)

    return "Gemini is temporarily unavailable. Please try again."

speak("Hello! Jarvis is ready. I am listening.")

while True:
    try:
        question = listen()

        if not question:
            speak("I did not hear anything. Please try again.")
            continue

        print("You:", question)
        if "battery" in question.lower():
              speak(battery_status())
              continue
        if any(word in question.lower().split() for word in ["exit", "stop", "quit", "bye"]):
            speak("Goodbye!")
            break

        answer = ask_gemini(question)
        speak(answer)

    except KeyboardInterrupt:
        speak("Jarvis shutting down.")
        break
    except Exception as e:
        print("Error:", e)
        speak("Something went wrong.")
