import speech_recognition as sr
import pyttsx3
import requests
import time

# Initialize recognizer and TTS engine
r = sr.Recognizer()
tts = pyttsx3.init()

def speak(text):
    print("Assistant:", text)
    tts.say(text)
    tts.runAndWait()

def listen():
    with sr.Microphone() as source:
        print("Listening...")
        audio = r.listen(source)
        try:
            text = r.recognize_google(audio)
            print("You:", text)
            return text.lower()
        except sr.UnknownValueError:
            speak("Sorry, I did not understand.")
            return ""
        except sr.RequestError:
            speak("Could not request results from Google Speech.")
            return ""

def set_reminder(text):
    with open("reminders.txt", "a") as f:
        f.write(text + "\n")
    speak(f"Reminder saved: {text}")

def check_weather(city="London"):
    api_key = "d66046600b203ad280c859061bc53d1d"  # Use your own free key from https://openweathermap.org/api for more requests
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    res = requests.get(url)
    print("API Response:", res.text) 
    if res.ok:
        info = res.json()
        desc = info["weather"][0]["description"]
        temp = info["main"]["temp"]
        speak(f"The weather in {city} is {desc} with a temperature of {temp} degrees Celsius.")
    else:
        speak("Sorry, I couldn't get the weather.")

def read_news():
    url = "https://newsapi.org/v2/top-headlines?country=us&apiKey=cac5a40661db4dfeb7d6b9a0d35fc326"  # Use your own free key from https://newsapi.org
    res = requests.get(url)
    if res.ok:
        articles = res.json()["articles"][:3]
        for idx, article in enumerate(articles, 1):
            speak(f"Headline {idx}: {article['title']}")
    else:
        speak("Sorry, I couldn't get the news.")

def read_reminders():
    try:
        with open("reminders.txt", "r") as f:
            reminders = f.readlines()
        if reminders:
            for line in reminders:
                speak(f"Reminder: {line.strip()}")
        else:
            speak("You have no reminders.")
    except FileNotFoundError:
        speak("You have no reminders.")

def main():
    speak("Hello! I am your personal assistant. How can I help you?")
    while True:
        query = listen()
        if "reminder" in query and ("set" in query or "add" in query):
            speak("What should I remind you?")
            reminder = listen()
            set_reminder(reminder)
        elif "reminder" in query and ("read" in query or "show" in query):
            read_reminders()
        elif "weather" in query:
            speak("For which city?")
            city = listen()
            check_weather(city if city else "London")
        elif "news" in query:
            read_news()
        elif "stop" in query or "exit" in query or "bye" in query:
            speak("Goodbye!")
            break
        elif query.strip() == "":
            continue
        else:
            speak("Sorry, I can't do that yet. Try asking for the weather, news, or a reminder.")

if __name__ == "__main__":
    main()
