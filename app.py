import paho.mqtt.client as mqtt
import time
import datetime
import random
import requests
import html
import json
import os
import psutil
from collections import deque
from typing import Optional, Callable

# --- LOAD CONFIGURATION FROM JSON ---
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def load_config():
    """Load configuration from JSON file."""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️ Config file not found: {CONFIG_FILE}")
        print("  Using default configuration...")
        return {}
    except json.JSONDecodeError as e:
        print(f"⚠️ Error parsing config file: {e}")
        print("  Using default configuration...")
        return {}

# Load config
CONFIG = load_config()

# --- LOAD MQTT INFO FROM EXTERNAL JSON ---
MQTT_INFO_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mqtt-info.json")

def load_mqtt_info():
    """Load MQTT info from separate JSON file."""
    try:
        with open(MQTT_INFO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f).get("mqtt", {})
    except FileNotFoundError:
        print(f"⚠️ MQTT info file not found: {MQTT_INFO_FILE}")
        return {}
    except json.JSONDecodeError as e:
        print(f"⚠️ Error parsing MQTT info file: {e}")
        return {}

mqtt_config = load_mqtt_info()
if not mqtt_config:
    # Fallback to main config if mqtt-info.json is missing or empty
    mqtt_config = CONFIG.get("mqtt", {})

MQTT_BROKER = mqtt_config.get("broker", "100.78.7.115")
MQTT_PORT = mqtt_config.get("port", 1883)
MQTT_TOPIC = mqtt_config.get("topic", "office/countdown")
CLIENT_ID = mqtt_config.get("client_id", "TimeAnnouncer_Bot")
MQTT_USERNAME = mqtt_config.get("username", "")
MQTT_PASSWORD = mqtt_config.get("password", "")

# Time settings
time_config = CONFIG.get("time_settings", {})
TARGET_HOUR = time_config.get("target_hour", 17)
WORK_START_HOUR = time_config.get("work_start_hour", 8)
SLEEP_HOUR = time_config.get("sleep_hour", 23)
TIMEZONE_OFFSET = time_config.get("timezone_offset", 7)

# Location for weather
location_config = CONFIG.get("location", {})
WEATHER_CITY = location_config.get("weather_city", "Ho Chi Minh")
WEATHER_LAT = location_config.get("weather_lat", 10.82)
WEATHER_LONG = location_config.get("weather_long", 106.63)

# Interval settings
interval_config = CONFIG.get("intervals", {})
NORMAL_MODE_MINS = interval_config.get("normal_mode_minutes", 10)
ACTIVE_MODE_MINS = interval_config.get("active_mode_minutes", 10)
FINAL_COUNTDOWN_MINS = interval_config.get("final_countdown_minutes", 1)
EVENING_MODE_MINS = interval_config.get("evening_mode_minutes", 1)
SLEEP_MODE_MINS = interval_config.get("sleep_mode_minutes", 5)
BREAK_REMINDER_MINS = interval_config.get("break_reminder_minutes", 45)
EYE_REMINDER_MINS = interval_config.get("eye_reminder_minutes", 20)
BREATHING_REMINDER_MINS = interval_config.get("breathing_reminder_minutes", 60)
WATER_REMINDER_MINS = interval_config.get("water_reminder_minutes", 30)

# Content weights
CONTENT_WEIGHTS = CONFIG.get("content_weights", {})

# Vietnamese songs (fallback only - prefer API)
VIETNAMESE_SONGS_FALLBACK = CONFIG.get("vietnamese_songs", {})
SONG_TEMPLATES = CONFIG.get("song_suggestion_templates", [])

# AI Generation settings
ai_config = CONFIG.get("ai_generation", {})
AI_ENABLED = ai_config.get("enabled", True)
AI_PROVIDER = ai_config.get("provider", "pollinations")  # pollinations, deepinfra, huggingface
DEEPINFRA_API_KEY = ai_config.get("deepinfra_api_key", "")
HUGGINGFACE_API_KEY = ai_config.get("huggingface_api_key", "")

# --- FREE APIs (from config or defaults) ---
api_urls = CONFIG.get("api_urls", {})
WEATHER_URL = f"https://wttr.in/{WEATHER_CITY}?format=j1"
WEATHER_SIMPLE_URL = f"https://wttr.in/{WEATHER_CITY}?format=%C+%t+%h+%w"
QUOTE_URL = api_urls.get("quote", "https://zenquotes.io/api/random")
FACT_URL = api_urls.get("fact", "https://uselessfacts.jsph.pl/api/v2/facts/random")
ADVICE_URL = api_urls.get("advice", "https://api.adviceslip.com/advice")
TRIVIA_URL = api_urls.get("trivia", "https://opentdb.com/api.php?amount=1&type=multiple")
JOKE_URL = api_urls.get("joke", "https://official-joke-api.appspot.com/random_joke")
NEWS_URL = api_urls.get("news", "https://newsdata.io/api/1/news?apikey=pub_63067b75b40c0c7ac3e59aea67b25f8e8b866&country=vn&language=vi")
HISTORY_URL = api_urls.get("history", "https://history.muffinlabs.com/date")
CATFACT_URL = api_urls.get("catfact", "https://catfact.ninja/fact")
DOGFACT_URL = api_urls.get("dogfact", "https://dog-api.kinduff.com/api/facts")
ACTIVITY_URL = api_urls.get("activity", "https://www.boredapi.com/api/activity")
AFFIRMATION_URL = api_urls.get("affirmation", "https://www.affirmations.dev")
KANYE_URL = api_urls.get("kanye", "https://api.kanye.rest")
CHUCK_URL = api_urls.get("chuck", "https://api.chucknorris.io/jokes/random")
PROGRAMMING_QUOTE_URL = api_urls.get("programming_quote", "https://programming-quotesapi.vercel.app/api/random")
DAD_JOKE_URL = api_urls.get("dad_joke", "https://icanhazdadjoke.com/")
RIDDLE_URL = api_urls.get("riddle", "https://riddles-api.vercel.app/random")
STOIC_URL = api_urls.get("stoic_quote", "https://stoic.tekloon.net/stoic-quote")
NUMBER_FACT_URL = api_urls.get("number_fact", "http://numbersapi.com/random/trivia")
YEAR_FACT_URL = api_urls.get("year_fact", "http://numbersapi.com/random/year")
MATH_FACT_URL = api_urls.get("math_fact", "http://numbersapi.com/random/math")

# FREE AI APIs (no API key required!)
POLLINATIONS_URL = "https://text.pollinations.ai/"
DEEPINFRA_URL = "https://api.deepinfra.com/v1/openai/chat/completions"
HUGGINGFACE_URL = "https://api-inference.huggingface.co/models/"

# Vietnamese Music APIs
ZINGMP3_CHART_URL = "https://mp3.zing.vn/xhr/chart-realtime?songId=0&videoId=0&albumId=0&chart=song&time=-1"
ZINGMP3_TOP100_URL = "https://zingmp3.vn/api/v2/page/get/chart-home"
NHACCUATUI_URL = "https://beta.nhaccuatui.com/ajax/song/get-song-detail"
SPOTIFY_VIETNAM_URL = "https://open.spotify.com/playlist/37i9dQZEVXbLdGSmz6xilI"  # Top 50 Vietnam


def get_now_local() -> datetime.datetime:
    """Get current local time (UTC+offset) - using non-deprecated method."""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    local_tz = datetime.timezone(datetime.timedelta(hours=TIMEZONE_OFFSET))
    return now_utc.astimezone(local_tz)


def check_overload(cpu_percent: float, mem_percent: float, temps: dict) -> str:
    """Check for system overload conditions."""
    warnings = []
    
    if cpu_percent > 90:
        warnings.append("CPU")
    if mem_percent > 90:
        warnings.append("RAM")
        
    # Check temperatures
    for name, entries in temps.items():
        for entry in entries:
            if entry.current and entry.current > 85:
                warnings.append("TEMP")
                break
    
    if warnings:
        return f" ⚠️ OVERLOAD: {', '.join(list(set(warnings)))}"
    return ""

def get_system_metrics() -> str:
    """Collect system metrics (Compact Version)."""
    try:
        # CPU
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_freq = psutil.cpu_freq()
        freq_str = f"{cpu_freq.current/1000:.1f}GHz" if cpu_freq else "N/A"
        
        # RAM
        mem = psutil.virtual_memory()
        
        # GPU (limited support via shell if nvidia-smi exists, otherwise skip or mock)
        # For simplicity, we stick to CPU/RAM/Temp as requested mostly.
        # If user has nvidia-smi, we could parse it, but let's keep it simple first.
        
        # Temp
        temp_str = "N/A"
        temps = {}
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                # Try to find a core package temp or similar
                avg_temp = 0
                count = 0
                for name, entries in temps.items():
                    for entry in entries:
                        if entry.current:
                            avg_temp += entry.current
                            count += 1
                if count > 0:
                    temp_str = f"{avg_temp/count:.1f}°C"
        except:
            pass
            
        overload = check_overload(cpu_percent, mem.percent, temps)
        
        return f"🖥️ CPU: {cpu_percent}% ({freq_str}) | RAM: {mem.percent}% | Temp: {temp_str}{overload}"
    
    except Exception as e:
        return f"⚠️ Metrics Error: {e}"


# --- SESSION TRACKING ---
class SessionStats:
    def __init__(self):
        self.messages_sent = 0
        self.api_calls = 0
        self.api_failures = 0
        self.start_time = get_now_local()
        self.content_history = deque(maxlen=10)  # Avoid repeating same content
        self.last_break_reminder = None
        self.last_eye_reminder = None
        self.last_breathing_reminder = None
        self.last_water_reminder = None
        self.pomodoro_count = 0
        self.songs_suggested = []  # Track suggested songs to avoid repeats
        self.cached_songs = []  # Cache fetched songs from API
        self.song_cache_time = None  # When songs were cached
    
    def add_message(self, content_type: str):
        self.messages_sent += 1
        self.content_history.append(content_type)
    
    def get_uptime(self) -> str:
        delta = get_now_local() - self.start_time
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, _ = divmod(remainder, 60)
        return f"{hours}h {minutes}m"

stats = SessionStats()

# --- MESSAGES FROM CONFIG (with defaults) ---
messages_config = CONFIG.get("messages", {})
MOTIVATION_MESSAGES = messages_config.get("motivation", [
    "🔥 You're doing amazing! Keep that momentum going strong!",
    "💪 Every minute of effort brings you closer to success!",
    "🌟 Stay focused! Great things are built one moment at a time!",
    "🚀 You're crushing it! The finish line is getting closer!",
    "✨ Remember why you started - you've got this!",
    "🎯 Excellence is not a skill, it's an attitude. Keep shining!",
    "⚡ Your energy is contagious! Keep spreading positivity!",
    "🏆 Champions are made in moments like these!",
    "🌈 Every task completed is a step toward greatness!",
    "💫 Believe in yourself - you're capable of amazing things!",
])

DRINK_MESSAGES = messages_config.get("drink_water", [
    "💧 Hydration check! Your brain needs water to stay sharp!",
    "🥤 Time for a water break! Stay hydrated, stay productive!",
    "💦 Don't forget to drink water! Your body will thank you!",
    "🌊 Water is fuel for your mind! Take a sip right now!",
    "💧 Quick reminder: Grab that water bottle and hydrate!",
    "🥛 Hydration = Concentration! Drink some water!",
    "🧊 Cool down with some water! Your brain will thank you!",
    "💧 8 glasses a day keeps the fatigue away!",
])

EVENING_MESSAGES = messages_config.get("evening", [
    "🌙 Enjoy your evening! You've earned it!",
    "🌅 Time to unwind and relax!",
    "✨ Great job today! Now it's me-time!",
    "🏠 Home sweet home vibes!",
    "🎬 Movie night? Game time? You deserve it!",
    "🍽️ Time for a delicious dinner!",
    "📚 Perfect time for some reading!",
    "🎵 Put on your favorite music and relax!",
])

BREAK_REMINDERS = messages_config.get("break_reminders", [
    "🧘 STRETCH BREAK! Stand up, stretch your arms, roll your shoulders!",
    "🚶 WALK BREAK! Take a quick 2-minute walk to refresh!",
    "🙆 POSTURE CHECK! Sit up straight, shoulders back!",
    "🤸 MOVEMENT TIME! Do 10 jumping jacks or squats!",
    "🦵 LEG STRETCH! Extend those legs under the desk!",
])

EYE_CARE_REMINDERS = messages_config.get("eye_care", [
    "👀 20-20-20 RULE! Look at something 20 feet away for 20 seconds!",
    "😌 EYE BREAK! Close your eyes for 20 seconds and relax!",
    "🌿 FOCUS SHIFT! Look out the window at something green!",
    "👁️ BLINK! Remember to blink often to prevent dry eyes!",
])

SLEEP_REMINDERS = messages_config.get("sleep_reminders", [
    "😴 TIME TO SLEEP! Your body needs 7-8 hours of rest!",
    "🌙 BEDTIME! Put down your devices and get some quality sleep!",
    "💤 SLEEP TIME! Tomorrow will be better after a good night's rest!",
    "🛏️ GO TO BED! Your brain needs sleep to function at its best!",
    "🌜 GOODNIGHT! Turn off screens and let your mind rest!",
    "😪 IT'S LATE! Quality sleep = Quality life. Time for bed!",
    "🌟 SLEEP IS IMPORTANT! Don't sacrifice rest for screens!",
    "🛌 REST UP! A well-rested you is a better you tomorrow!",
])

SLEEP_FACTS = messages_config.get("sleep_facts", [
    "💡 Sleep helps consolidate memories and learning!",
    "💡 Lack of sleep can weaken your immune system!",
    "💡 Adults need 7-9 hours of sleep per night!",
    "💡 Blue light from screens disrupts your sleep cycle!",
    "💡 Good sleep improves mood and reduces stress!",
    "💡 Sleep deprivation affects concentration like alcohol!",
    "💡 Your body repairs itself during deep sleep!",
    "💡 Consistent sleep schedule improves sleep quality!",
])

BREATHING_EXERCISES = messages_config.get("breathing_exercises", [
    "🌬️ BOX BREATHING! 4 sec inhale → 4 sec hold → 4 sec exhale → 4 sec hold",
    "🧘 4-7-8 TECHNIQUE! Inhale 4s → Hold 7s → Exhale 8s. Repeat 3x!",
    "🌊 OCEAN BREATH! Breathe in through nose, out through mouth like waves!",
    "💨 DEEP BELLY BREATH! Put hand on belly, breathe deep, feel it rise!",
    "🎈 BALLOON BREATH! Imagine inflating a balloon in your belly!",
])

MINDFULNESS_MESSAGES = messages_config.get("mindfulness", [
    "🧠 MINDFUL MOMENT! Notice 5 things you can see right now!",
    "👂 SOUND CHECK! Close your eyes and identify 3 sounds around you!",
    "✋ BODY SCAN! Notice how each part of your body feels right now!",
    "🌈 GRATITUDE PAUSE! Think of 3 things you're grateful for today!",
    "🎯 PRESENT MOMENT! Where are your feet? Ground yourself!",
])

PRODUCTIVITY_TIPS = messages_config.get("productivity_tips", [
    "📋 TIP: Break big tasks into smaller, manageable chunks!",
    "🎯 TIP: Use the 2-minute rule - if it takes <2 mins, do it now!",
    "⏰ TIP: Try the Pomodoro Technique: 25 min work, 5 min break!",
    "🚫 TIP: Turn off notifications during deep work sessions!",
    "📝 TIP: Write tomorrow's to-do list before leaving today!",
])

VIETNAM_FACTS = messages_config.get("vietnam_facts", [
    "🇻🇳 Vietnam has over 3,000 km of coastline with beautiful beaches!",
    "🍜 Phở is Vietnam's national dish, enjoyed at any time of day!",
    "🏍️ Vietnam has over 45 million motorbikes - the most per capita!",
    "☕ Vietnam is the 2nd largest coffee exporter in the world!",
    "🎋 Bamboo is used for everything in Vietnam - food to furniture!",
])

PROGRAMMING_WISDOM = messages_config.get("programming_wisdom", [
    "💻 Remember: Code is read more often than it's written!",
    "🐛 Debugging tip: Rubber duck it - explain the problem out loud!",
    "📖 RTFM = Read The Friendly Manual (always check docs first)!",
    "🔄 DRY: Don't Repeat Yourself - refactor duplicate code!",
    "💡 KISS: Keep It Simple, Stupid - avoid over-engineering!",
])

MORNING_GREETINGS = messages_config.get("morning_greetings", [
    "🌅 Good Morning! Today is full of possibilities!",
    "☀️ Rise and Shine! Make today amazing!",
    "🌄 Hello Sunshine! Ready to conquer the day?",
])

FUN_CHALLENGES = messages_config.get("fun_challenges", [
    "🎯 CHALLENGE: Give a genuine compliment to someone today!",
    "📸 CHALLENGE: Take a photo of something beautiful around you!",
    "😊 CHALLENGE: Smile at 5 people today!",
])

RANDOM_WISDOM = messages_config.get("random_wisdom", [
    "🦉 The best time to plant a tree was 20 years ago. Second best is now.",
    "🌊 You can't stop the waves, but you can learn to surf.",
    "🔥 The only way to do great work is to love what you do.",
])


def get_minutes_remaining() -> int:
    """Returns minutes remaining until target time, or negative if passed."""
    now_local = get_now_local()
    target_time = now_local.replace(hour=TARGET_HOUR, minute=0, second=0, microsecond=0)
    
    delta = target_time - now_local
    return int(delta.total_seconds() / 60)


def is_after_work() -> bool:
    """Check if current time is after TARGET_HOUR."""
    return get_minutes_remaining() < 0


def is_bedtime() -> bool:
    """Check if current time is after SLEEP_HOUR (23h)."""
    hour = get_now_local().hour
    return hour >= SLEEP_HOUR or hour < WORK_START_HOUR


def get_day_of_week() -> str:
    """Get current day name."""
    return get_now_local().strftime("%A")


def get_days_until_weekend() -> int:
    """Calculate days until Saturday."""
    today = get_now_local().weekday()  # Monday=0, Sunday=6
    if today >= 5:  # Already weekend
        return 0
    return 5 - today


def should_send_break_reminder() -> bool:
    """Check if it's time for a break reminder (configurable)."""
    global stats
    now = get_now_local()
    if stats.last_break_reminder is None:
        stats.last_break_reminder = now
        return False
    
    delta = (now - stats.last_break_reminder).total_seconds() / 60
    if delta >= BREAK_REMINDER_MINS:
        stats.last_break_reminder = now
        return True
    return False


def should_send_eye_reminder() -> bool:
    """Check if it's time for an eye care reminder (configurable)."""
    global stats
    now = get_now_local()
    if stats.last_eye_reminder is None:
        stats.last_eye_reminder = now
        return False
    
    delta = (now - stats.last_eye_reminder).total_seconds() / 60
    if delta >= EYE_REMINDER_MINS:
        stats.last_eye_reminder = now
        return True
    return False


# ============================================================
# FREE API CONTENT FETCHERS (with caching & retry)
# ============================================================

def safe_api_call(func: Callable, name: str) -> Optional[str]:
    """Wrapper for API calls with stats tracking."""
    global stats
    stats.api_calls += 1
    try:
        result = func()
        if result:
            return result
        stats.api_failures += 1
    except Exception as e:
        print(f"  [API Error - {name}: {e}]")
        stats.api_failures += 1
    return None


def get_weather() -> Optional[str]:
    """Fetch weather from OpenMeteo (Free, No Key)."""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={WEATHER_LAT}&longitude={WEATHER_LONG}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=Asia%2FBangkok"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            current = data.get("current", {})
            
            temp = current.get("temperature_2m", "N/A")
            humidity = current.get("relative_humidity_2m", "N/A")
            wind = current.get("wind_speed_10m", "N/A")
            wcode = current.get("weather_code", 0)
            
            # WMO Weather interpretation codes (http://www.nodc.noaa.gov/archive/arc0021/0002199/1.1/data/0-data/HTML/WMO-CODE/WMO4677.HTM)
            weather_emoji = "🌤️"
            desc = "Clear"
            if wcode <= 1: weather_emoji, desc = "☀️", "Clear/Mainly Clear"
            elif wcode <= 3: weather_emoji, desc = "⛅", "Partly Cloudy"
            elif wcode <= 48: weather_emoji, desc = "🌫️", "Foggy"
            elif wcode <= 67: weather_emoji, desc = "🌧️", "Rain"
            elif wcode <= 77: weather_emoji, desc = "❄️", "Snow/Grains"
            elif wcode <= 82: weather_emoji, desc = "🌦️", "Rain Showers"
            elif wcode <= 99: weather_emoji, desc = "⛈️", "Thunderstorm"

            advice = "😊 Have a nice day!"
            try:
                if isinstance(temp, (int, float)):
                    if temp > 32: advice = "🥵 Hot outside! Stay cool."
                    elif temp < 20: advice = "🧥 Cooling down. Bring a jacket."
            except:
                pass

            return f"weather_update: {weather_emoji} {temp}°C | 💧 {humidity}% | 💨 {wind}km/h | {desc}\n{advice}"
            
    except Exception as e:
        print(f"  [Weather API Error: {e}]")
    return None


def get_quote() -> Optional[str]:
    """Fetch inspirational quote from ZenQuotes (free)."""
    try:
        response = requests.get(QUOTE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()[0]
            quote = data.get("q", "")
            author = data.get("a", "Unknown")
            if quote:
                return f"""💭 INSPIRATIONAL QUOTE

"{quote}"

— {author} ✨

📌 Save this for motivation!"""
    except Exception as e:
        print(f"  [Quote API Error: {e}]")
    return None


def get_random_fact() -> Optional[str]:
    """Fetch random fact from uselessfacts API (free)."""
    try:
        response = requests.get(FACT_URL, headers={"Accept": "application/json"}, timeout=10)
        if response.status_code == 200:
            data = response.json()
            fact = data.get("text", "")
            if fact:
                return f"""🧠 DID YOU KNOW?

{fact}

💡 Share this with a colleague!"""
    except Exception as e:
        print(f"  [Fact API Error: {e}]")
    return None


def get_advice() -> Optional[str]:
    """Fetch random advice from Advice Slip API (free)."""
    try:
        response = requests.get(ADVICE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            advice = data.get("slip", {}).get("advice", "")
            if advice:
                return f"""🎯 LIFE ADVICE

💬 "{advice}"

🌟 Take it to heart!"""
    except Exception as e:
        print(f"  [Advice API Error: {e}]")
    return None


def get_trivia() -> Optional[str]:
    """Fetch trivia question from Open Trivia DB (free)."""
    try:
        response = requests.get(TRIVIA_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                q = data["results"][0]
                question = html.unescape(q.get("question", ""))
                answer = html.unescape(q.get("correct_answer", ""))
                category = q.get("category", "General")
                difficulty = q.get("difficulty", "").capitalize()
                
                diff_emoji = "🟢" if difficulty == "Easy" else "🟡" if difficulty == "Medium" else "🔴"
                
                return f"""🎮 TRIVIA CHALLENGE!

📚 Category: {category}
{diff_emoji} Difficulty: {difficulty}

❓ {question}

🤔 Think about it...

✅ Answer: ||{answer}||"""
    except Exception as e:
        print(f"  [Trivia API Error: {e}]")
    return None


def get_joke() -> Optional[str]:
    """Fetch random joke (free)."""
    try:
        response = requests.get(JOKE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            setup = data.get("setup", "")
            punchline = data.get("punchline", "")
            if setup and punchline:
                return f"""😂 JOKE BREAK!

🎭 {setup}

...

😆 {punchline}

🤣 Share the laughter!"""
    except Exception as e:
        print(f"  [Joke API Error: {e}]")
    return None


def get_news() -> Optional[str]:
    """Fetch latest news headlines."""
    try:
        response = requests.get(NEWS_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            articles = data.get("results", [])[:3]
            if articles:
                news_text = "📰 TIN TỨC MỚI NHẤT\n\n"
                for i, article in enumerate(articles, 1):
                    title = article.get("title", "No title")[:100]
                    news_text += f"📌 {i}. {title}\n\n"
                news_text += "📱 Stay informed, stay ahead!"
                return news_text
    except Exception as e:
        print(f"  [News API Error: {e}]")
    return None


def get_today_in_history() -> Optional[str]:
    """Fetch historical events that happened today."""
    try:
        response = requests.get(HISTORY_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            events = data.get("data", {}).get("Events", [])[:3]
            if events:
                history_text = "📜 TODAY IN HISTORY\n\n"
                for event in events:
                    year = event.get("year", "?")
                    text = event.get("text", "")[:150]
                    history_text += f"🗓️ {year}: {text}\n\n"
                history_text += "🎓 Learning from the past!"
                return history_text
    except Exception as e:
        print(f"  [History API Error: {e}]")
    return None


def get_cat_fact() -> Optional[str]:
    """Fetch random cat fact."""
    try:
        response = requests.get(CATFACT_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            fact = data.get("fact", "")
            if fact:
                return f"""🐱 CAT FACT!

{fact}

😺 Meow-velous knowledge!"""
    except Exception as e:
        print(f"  [Cat Fact API Error: {e}]")
    return None


def get_dog_fact() -> Optional[str]:
    """Fetch random dog fact."""
    try:
        response = requests.get(DOGFACT_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            facts = data.get("facts", [])
            if facts:
                return f"""🐕 DOG FACT!

{facts[0]}

🐾 Paw-some knowledge!"""
    except Exception as e:
        print(f"  [Dog Fact API Error: {e}]")
    return None


def get_activity_suggestion() -> Optional[str]:
    """Fetch random activity suggestion."""
    try:
        response = requests.get(ACTIVITY_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            activity = data.get("activity", "")
            activity_type = data.get("type", "").capitalize()
            participants = data.get("participants", 1)
            if activity:
                return f"""🎯 ACTIVITY IDEA

💡 {activity}

📂 Type: {activity_type}
👥 Participants: {participants}

🌟 Try it after work!"""
    except Exception as e:
        print(f"  [Activity API Error: {e}]")
    return None


def get_affirmation() -> Optional[str]:
    """Fetch positive affirmation."""
    try:
        response = requests.get(AFFIRMATION_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            affirmation = data.get("affirmation", "")
            if affirmation:
                return f"""💖 DAILY AFFIRMATION

🌸 "{affirmation}"

✨ You are worthy of all good things!"""
    except Exception as e:
        print(f"  [Affirmation API Error: {e}]")
    return None


def get_kanye_quote() -> Optional[str]:
    """Fetch random Kanye West quote."""
    try:
        response = requests.get(KANYE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            quote = data.get("quote", "")
            if quote:
                return f"""🎤 KANYE SAYS...

"{quote}"

— Kanye West 🎵"""
    except Exception as e:
        print(f"  [Kanye API Error: {e}]")
    return None


def get_chuck_norris_joke() -> Optional[str]:
    """Fetch random Chuck Norris joke."""
    try:
        response = requests.get(CHUCK_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            joke = data.get("value", "")
            if joke:
                return f"""💪 CHUCK NORRIS FACT

🥋 {joke}

😎 Stay tough!"""
    except Exception as e:
        print(f"  [Chuck Norris API Error: {e}]")
    return None


def get_programming_quote() -> Optional[str]:
    """Fetch random programming quote from API."""
    try:
        response = requests.get(PROGRAMMING_QUOTE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            quote = data.get("quote", "")
            author = data.get("author", "Unknown")
            if quote:
                return f"""💻 PROGRAMMING WISDOM

"{quote}"

— {author} 🖥️

🐛 Keep coding!"""
    except Exception as e:
        print(f"  [Programming Quote API Error: {e}]")
    # Fallback to local
    return f"""💻 PROGRAMMING WISDOM

{random.choice(PROGRAMMING_WISDOM)}

🐛 Keep coding!"""


def get_real_person_motivation() -> Optional[str]:
    """Fetch motivational quotes from REAL famous people using multiple APIs."""
    
    # API sources for real quotes with authors
    quote_apis = [
        # Quotable API - verified quotes with authors
        {
            "url": "https://api.quotable.io/random?tags=inspirational|motivational|success|wisdom",
            "parse": lambda d: (d.get("content", ""), d.get("author", "Unknown"))
        },
        # ZenQuotes - verified quotes
        {
            "url": "https://zenquotes.io/api/random",
            "parse": lambda d: (d[0].get("q", ""), d[0].get("a", "Unknown")) if isinstance(d, list) else (d.get("q", ""), d.get("a", "Unknown"))
        },
        # FavQs API - curated quotes
        {
            "url": "https://favqs.com/api/qotd",
            "parse": lambda d: (d.get("quote", {}).get("body", ""), d.get("quote", {}).get("author", "Unknown"))
        },
        # They Said So - quote of the day
        {
            "url": "https://quotes.rest/qod?language=en",
            "parse": lambda d: (d.get("contents", {}).get("quotes", [{}])[0].get("quote", ""), d.get("contents", {}).get("quotes", [{}])[0].get("author", "Unknown"))
        },
        # Forismatic - famous quotes
        {
            "url": "https://api.forismatic.com/api/1.0/?method=getQuote&format=json&lang=en",
            "parse": lambda d: (d.get("quoteText", ""), d.get("quoteAuthor", "") or "Unknown")
        },
    ]
    
    random.shuffle(quote_apis)
    
    for api in quote_apis:
        try:
            headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
            response = requests.get(api["url"], headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                quote, author = api["parse"](data)
                if quote and len(quote) > 10:
                    # Format nicely
                    return f"""🔥 MOTIVATION FROM THE GREATS

"{quote}"

— {author} ✨

💪 Words from real legends!"""
        except Exception as e:
            print(f"  [Quote API Error: {e}]")
            continue
    
    return None


def get_famous_quotes() -> Optional[str]:
    """Get quotes from various famous people categories."""
    
    # Different categories of famous people
    categories = [
        ("business", "💼", "Business Leaders"),
        ("technology", "💻", "Tech Visionaries"),
        ("science", "🔬", "Scientists"),
        ("sports", "⚽", "Athletes"),
        ("wisdom", "🦉", "Philosophers"),
        ("life", "🌟", "Life Wisdom"),
    ]
    
    tag, emoji, category_name = random.choice(categories)
    
    try:
        # Quotable API with category
        url = f"https://api.quotable.io/random?tags={tag}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            quote = data.get("content", "")
            author = data.get("author", "Unknown")
            if quote:
                return f"""{emoji} {category_name.upper()}

"{quote}"

— {author}

✨ Real wisdom from real people!"""
    except Exception as e:
        print(f"  [Famous Quotes API Error: {e}]")
    
    return None


def get_dad_joke() -> Optional[str]:
    """Fetch random dad joke from API."""
    try:
        headers = {"Accept": "application/json"}
        response = requests.get(DAD_JOKE_URL, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            joke = data.get("joke", "")
            if joke:
                return f"""👨 DAD JOKE ALERT!

😄 {joke}

🤣 *ba dum tss* 🥁"""
    except Exception as e:
        print(f"  [Dad Joke API Error: {e}]")
    return None


def get_riddle() -> Optional[str]:
    """Fetch random riddle from API."""
    try:
        response = requests.get(RIDDLE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            riddle = data.get("riddle", "")
            answer = data.get("answer", "")
            if riddle and answer:
                return f"""🧩 RIDDLE TIME!

❓ {riddle}

🤔 Think about it...

✅ Answer: ||{answer}||"""
    except Exception as e:
        print(f"  [Riddle API Error: {e}]")
    return None


def get_stoic_quote() -> Optional[str]:
    """Fetch stoic philosophy quote."""
    try:
        response = requests.get(STOIC_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            quote = data.get("quote", data.get("data", {}).get("quote", ""))
            author = data.get("author", data.get("data", {}).get("author", "Unknown"))
            if quote:
                return f"""🏛️ STOIC WISDOM

"{quote}"

— {author} 📜

🧘 Reflect on this..."""
    except Exception as e:
        print(f"  [Stoic Quote API Error: {e}]")
    return None


def get_number_fact() -> Optional[str]:
    """Fetch random number/math/year fact from API."""
    try:
        fact_type = random.choice(["trivia", "year", "math"])
        url = f"http://numbersapi.com/random/{fact_type}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            fact = response.text
            emoji = "🔢" if fact_type == "trivia" else "📅" if fact_type == "year" else "🧮"
            title = "NUMBER FACT" if fact_type == "trivia" else "YEAR FACT" if fact_type == "year" else "MATH FACT"
            return f"""{emoji} {title}

{fact}

🤓 Numbers are fascinating!"""
    except Exception as e:
        print(f"  [Number Fact API Error: {e}]")
    return None


def get_productivity_tip() -> Optional[str]:
    """Get a productivity tip (from config or generated)."""
    tip = random.choice(PRODUCTIVITY_TIPS)
    return f"""⚡ PRODUCTIVITY BOOST

{tip}

💪 Work smarter, not harder!"""


def get_vietnam_fact() -> Optional[str]:
    """Get a fact about Vietnam."""
    fact = random.choice(VIETNAM_FACTS)
    return f"""🇻🇳 VIETNAM FACT

{fact}

🌏 Beautiful Vietnam!"""


def get_mindfulness_tip() -> Optional[str]:
    """Get a mindfulness/breathing exercise."""
    if random.random() < 0.5:
        tip = random.choice(MINDFULNESS_MESSAGES)
        return f"""🧘 MINDFULNESS MOMENT

{tip}

🌸 Be present, be peaceful."""
    else:
        exercise = random.choice(BREATHING_EXERCISES)
        return f"""🌬️ BREATHING EXERCISE

{exercise}

😌 Relax and reset."""


def get_fun_challenge() -> Optional[str]:
    """Get a fun daily challenge."""
    challenge = random.choice(FUN_CHALLENGES)
    return f"""🎯 DAILY CHALLENGE

{challenge}

🌟 Small actions, big impact!"""


def get_random_wisdom() -> Optional[str]:
    """Get random wisdom quote."""
    wisdom = random.choice(RANDOM_WISDOM)
    return f"""🦉 WISDOM

{wisdom}

💭 Let that sink in..."""


# ============================================================
# AI-GENERATED CONTENT (FREE APIs!)
# ============================================================

AI_PROMPTS = {
    "motivation": "Generate a short, powerful motivational message for office workers. Include 1-2 relevant emojis. Keep it under 50 words. Be creative and inspiring.",
    "productivity": "Give a unique productivity tip for developers/office workers. Include 1 emoji. Keep it practical and under 40 words.",
    "mindfulness": "Create a brief mindfulness or breathing exercise instruction. Include calming emojis. Keep it under 50 words.",
    "fun_fact": "Share an interesting, lesser-known fun fact. Include a relevant emoji. Keep it under 40 words.",
    "life_advice": "Give a piece of thoughtful life advice or wisdom. Include 1 emoji. Keep it under 40 words.",
    "coding_tip": "Share a programming tip, best practice, or debugging advice. Include 💻 or 🐛 emoji. Keep it under 40 words.",
    "health_reminder": "Create a health/wellness reminder for desk workers. Include health emojis. Keep it under 40 words.",
    "gratitude": "Write a gratitude prompt or appreciation message. Include warm emojis. Keep it under 40 words.",
    "creativity": "Give a creative thinking prompt or exercise. Include 🎨 emoji. Keep it under 40 words.",
    "vietnamese_greeting": "Write a friendly greeting in Vietnamese with English translation. Include Vietnamese flag 🇻🇳 emoji.",
}


def generate_with_pollinations(prompt: str, category: str = "general") -> Optional[str]:
    """Generate text using Pollinations AI (completely FREE, no API key!)."""
    try:
        full_prompt = f"{prompt}\n\nRespond directly without any preamble or explanation."
        
        # Pollinations.ai free text API
        url = f"https://text.pollinations.ai/{requests.utils.quote(full_prompt)}"
        
        headers = {
            "User-Agent": "Mozilla/5.0",
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            text = response.text.strip()
            if text and len(text) > 10:
                return text
    except Exception as e:
        print(f"  [Pollinations AI Error: {e}]")
    return None


def generate_with_deepinfra(prompt: str, category: str = "general") -> Optional[str]:
    """Generate text using DeepInfra (free tier available)."""
    if not DEEPINFRA_API_KEY:
        return None
    
    try:
        headers = {
            "Authorization": f"Bearer {DEEPINFRA_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "meta-llama/Meta-Llama-3-8B-Instruct",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 150,
            "temperature": 0.8
        }
        
        response = requests.post(DEEPINFRA_URL, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            result = response.json()
            text = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            if text:
                return text
    except Exception as e:
        print(f"  [DeepInfra AI Error: {e}]")
    return None


def generate_with_huggingface(prompt: str, category: str = "general") -> Optional[str]:
    """Generate text using HuggingFace Inference API (free tier)."""
    if not HUGGINGFACE_API_KEY:
        return None
    
    try:
        # Using a small, fast model
        model = "microsoft/DialoGPT-medium"
        url = f"{HUGGINGFACE_URL}{model}"
        
        headers = {
            "Authorization": f"Bearer {HUGGINGFACE_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 100,
                "temperature": 0.8,
                "return_full_text": False
            }
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and result:
                text = result[0].get("generated_text", "").strip()
                if text:
                    return text
    except Exception as e:
        print(f"  [HuggingFace AI Error: {e}]")
    return None


def get_ai_generated_content() -> Optional[str]:
    """Get AI-generated content using free APIs."""
    if not AI_ENABLED:
        return None
    
    # Pick a random category
    category = random.choice(list(AI_PROMPTS.keys()))
    prompt = AI_PROMPTS[category]
    
    print(f"  🤖 Generating AI content ({category})...")
    
    # Try providers in order
    generators = [
        ("Pollinations", generate_with_pollinations),
        ("DeepInfra", generate_with_deepinfra),
        ("HuggingFace", generate_with_huggingface),
    ]
    
    # Prefer Pollinations as it's completely free
    if AI_PROVIDER == "pollinations":
        generators = [("Pollinations", generate_with_pollinations)] + [g for g in generators if g[0] != "Pollinations"]
    elif AI_PROVIDER == "deepinfra":
        generators = [("DeepInfra", generate_with_deepinfra)] + [g for g in generators if g[0] != "DeepInfra"]
    elif AI_PROVIDER == "huggingface":
        generators = [("HuggingFace", generate_with_huggingface)] + [g for g in generators if g[0] != "HuggingFace"]
    
    for name, generator in generators:
        try:
            result = generator(prompt, category)
            if result:
                # Format the result
                category_emojis = {
                    "motivation": "🔥",
                    "productivity": "⚡",
                    "mindfulness": "🧘",
                    "fun_fact": "🧠",
                    "life_advice": "💡",
                    "coding_tip": "💻",
                    "health_reminder": "💚",
                    "gratitude": "🙏",
                    "creativity": "🎨",
                    "vietnamese_greeting": "🇻🇳",
                }
                
                emoji = category_emojis.get(category, "✨")
                title = category.replace("_", " ").upper()
                
                return f"""{emoji} AI-GENERATED {title}

{result}

🤖 Powered by {name} AI"""
        except Exception as e:
            print(f"  [{name} Error: {e}]")
            continue
    
    return None


def get_ai_motivation() -> Optional[str]:
    """Get AI-generated motivation specifically."""
    if not AI_ENABLED:
        return random.choice(MOTIVATION_MESSAGES)
    
    prompt = "Write an original, powerful motivational message for someone working hard at their desk. Be creative, inspiring, and include 2 relevant emojis. Under 50 words."
    
    result = generate_with_pollinations(prompt, "motivation")
    if result:
        return f"""🤖 AI MOTIVATION

{result}

✨ Generated just for you!"""
    
    return random.choice(MOTIVATION_MESSAGES)


def get_ai_joke() -> Optional[str]:
    """Get AI-generated joke."""
    if not AI_ENABLED:
        return None
    
    prompts = [
        "Tell a funny, clean office/programming joke. Keep it short and family-friendly.",
        "Create a clever programming pun or tech joke. Keep it clean and funny.",
        "Write a short, witty one-liner about working from home or office life.",
    ]
    
    prompt = random.choice(prompts)
    result = generate_with_pollinations(prompt, "joke")
    
    if result:
        return f"""🤖 AI JOKE

{result}

😄 AI-generated humor!"""
    
    return None


def get_ai_vietnamese_song_recommendation() -> Optional[str]:
    """Get AI recommendation for Vietnamese music."""
    if not AI_ENABLED:
        return None
    
    prompt = """Recommend a popular Vietnamese song (V-Pop). Include:
- Song title in Vietnamese
- Artist name  
- A brief reason why it's good (1 sentence)
- The mood/vibe of the song
Format it nicely with emojis. Keep it short."""
    
    result = generate_with_pollinations(prompt, "music")
    
    if result:
        return f"""🎵 AI NHẠC VIỆT RECOMMENDATION

{result}

🤖 AI-curated music pick!
🔍 Search on YouTube/Spotify!"""
    
    return None


# ============================================================
# VIETNAMESE MUSIC API FETCHERS
# ============================================================

def fetch_zingmp3_trending() -> list:
    """Fetch trending songs from ZingMP3 API."""
    try:
        # Try multiple ZingMP3 endpoints
        urls = [
            "https://zingmp3.vn/api/v2/chart/get-chart-home",
            "https://zingmp3.vn/api/v2/page/get/top-100",
        ]
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
        }
        
        for url in urls:
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    songs = []
                    
                    # Try to extract songs from various response formats
                    if "data" in data:
                        items = data["data"].get("items", data["data"].get("song", []))
                        if isinstance(items, list):
                            for item in items[:20]:
                                if isinstance(item, dict):
                                    songs.append({
                                        "title": item.get("title", item.get("name", "")),
                                        "artist": item.get("artistsNames", item.get("artist", "")),
                                        "year": 2024,
                                        "mood": "trending",
                                        "source": "ZingMP3"
                                    })
                    if songs:
                        return songs
            except:
                continue
    except Exception as e:
        print(f"  [ZingMP3 API Error: {e}]")
    return []


def fetch_itunes_vietnam() -> list:
    """Fetch Vietnamese songs from iTunes Search API with year info."""
    try:
        # Search for various Vietnamese music terms to get diverse results
        search_terms = [
            "nhạc việt", "vpop", "nhạc trẻ", "bolero việt nam",
            "sơn tùng", "đen vâu", "hieuthuhai", "hoàng thùy linh",
            "bích phương", "mỹ tâm", "erik", "mono", "jack",
            "rap việt", "nhạc trữ tình", "nhạc vàng"
        ]
        term = random.choice(search_terms)
        
        url = f"https://itunes.apple.com/search?term={requests.utils.quote(term)}&country=vn&media=music&limit=50"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            songs = []
            results = data.get("results", [])
            
            for item in results:
                title = item.get("trackName", "")
                artist = item.get("artistName", "")
                release_date = item.get("releaseDate", "")
                genre = item.get("primaryGenreName", "V-Pop")
                preview_url = item.get("previewUrl", "")
                
                # Extract year from release date
                year = 2024
                if release_date:
                    try:
                        year = int(release_date[:4])
                    except:
                        pass
                
                if title and artist:
                    songs.append({
                        "title": title,
                        "artist": artist,
                        "year": year,
                        "mood": genre.lower(),
                        "source": "iTunes",
                        "preview_url": preview_url,
                        "verified": True
                    })
            return songs
    except Exception as e:
        print(f"  [iTunes API Error: {e}]")
    return []


def fetch_lastfm_vietnam() -> list:
    """Fetch popular Vietnamese artists' top tracks from Last.fm."""
    try:
        # Popular Vietnamese artists
        artists = ["Sơn Tùng M-TP", "HIEUTHUHAI", "Đen Vâu", "Hoàng Thùy Linh", "MONO", "Erik"]
        artist = random.choice(artists)
        
        url = f"https://ws.audioscrobbler.com/2.0/?method=artist.gettoptracks&artist={artist}&api_key=YOUR_API_KEY&format=json&limit=10"
        # Using a public endpoint that doesn't require API key
        url = f"https://www.last.fm/music/{artist.replace(' ', '+')}/+tracks"
        
        # Since Last.fm API needs key, return artist-based suggestions
        artist_songs = {
            "Sơn Tùng M-TP": [
                {"title": "Chúng Ta Của Hiện Tại", "artist": "Sơn Tùng M-TP", "year": 2020, "mood": "emotional"},
                {"title": "Nơi Này Có Anh", "artist": "Sơn Tùng M-TP", "year": 2017, "mood": "romantic"},
                {"title": "Lạc Trôi", "artist": "Sơn Tùng M-TP", "year": 2017, "mood": "powerful"},
            ],
            "HIEUTHUHAI": [
                {"title": "Walk", "artist": "HIEUTHUHAI", "year": 2024, "mood": "confident"},
                {"title": "Cua", "artist": "HIEUTHUHAI", "year": 2024, "mood": "fun"},
                {"title": "Ngủ Một Mình", "artist": "HIEUTHUHAI", "year": 2022, "mood": "chill"},
            ],
            "Đen Vâu": [
                {"title": "Mang Tiền Về Cho Mẹ", "artist": "Đen Vâu", "year": 2022, "mood": "motivational"},
                {"title": "Đi Về Nhà", "artist": "Đen Vâu ft. JustaTee", "year": 2020, "mood": "heartwarming"},
                {"title": "Bài Này Chill Phết", "artist": "Đen Vâu ft. MIN", "year": 2019, "mood": "chill"},
            ],
        }
        return artist_songs.get(artist, [])
    except Exception as e:
        print(f"  [Last.fm Error: {e}]")
    return []


def fetch_spotify_vietnam_playlist() -> list:
    """Comprehensive Vietnamese song database spanning multiple years (verified songs)."""
    # VERIFIED Vietnamese songs from multiple eras
    all_songs = [
        # 2024 Hits
        {"title": "Đừng Làm Trái Tim Anh Đau", "artist": "Sơn Tùng M-TP", "year": 2024, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Walk", "artist": "HIEUTHUHAI", "year": 2024, "mood": "confident", "source": "Verified", "verified": True},
        {"title": "Cua", "artist": "HIEUTHUHAI", "year": 2024, "mood": "fun", "source": "Verified", "verified": True},
        {"title": "Ngày Lang Thang", "artist": "Đen Vâu", "year": 2024, "mood": "peaceful", "source": "Verified", "verified": True},
        {"title": "Sao Hạng A", "artist": "HIEUTHUHAI ft. Manbo", "year": 2024, "mood": "hype", "source": "Verified", "verified": True},
        {"title": "Ngáo Ngơ", "artist": "ERIK x Suni Hạ Linh", "year": 2024, "mood": "cute", "source": "Verified", "verified": True},
        
        # 2023 Hits
        {"title": "Không Phải Gu", "artist": "Wren Evans", "year": 2023, "mood": "confident", "source": "Verified", "verified": True},
        {"title": "Cắt Đôi Nỗi Sầu", "artist": "Tăng Duy Tân", "year": 2023, "mood": "viral", "source": "Verified", "verified": True},
        {"title": "Đã Lỡ Yêu Em Nhiều", "artist": "JustaTee", "year": 2023, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Sau Lời Từ Khước", "artist": "Phan Mạnh Quỳnh", "year": 2023, "mood": "sad", "source": "Verified", "verified": True},
        {"title": "Kệ", "artist": "Hải Hà Anh", "year": 2023, "mood": "chill", "source": "Verified", "verified": True},
        
        # 2022 Hits
        {"title": "Making My Way", "artist": "Sơn Tùng M-TP", "year": 2022, "mood": "energetic", "source": "Verified", "verified": True},
        {"title": "See Tình", "artist": "Hoàng Thùy Linh", "year": 2022, "mood": "fun", "source": "Verified", "verified": True},
        {"title": "Waiting For You", "artist": "MONO", "year": 2022, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Mang Tiền Về Cho Mẹ", "artist": "Đen Vâu ft. Nguyên Thảo", "year": 2022, "mood": "motivational", "source": "Verified", "verified": True},
        {"title": "Vì Mẹ Anh Bắt Chia Tay", "artist": "Miu Lê ft. Karik", "year": 2022, "mood": "emotional", "source": "Verified", "verified": True},
        
        # 2021 Hits
        {"title": "Dễ Đến Dễ Đi", "artist": "Quang Hùng MasterD", "year": 2021, "mood": "chill", "source": "Verified", "verified": True},
        {"title": "Muộn Rồi Mà Sao Còn", "artist": "Sơn Tùng M-TP", "year": 2021, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Bigcityboi", "artist": "Binz ft. Touliver", "year": 2021, "mood": "hype", "source": "Verified", "verified": True},
        {"title": "Thôi Anh Không Chơi", "artist": "WOWY", "year": 2021, "mood": "rap", "source": "Verified", "verified": True},
        
        # 2020 Hits
        {"title": "Có Chắc Yêu Là Đây", "artist": "Sơn Tùng M-TP", "year": 2020, "mood": "chill", "source": "Verified", "verified": True},
        {"title": "Đi Về Nhà", "artist": "Đen Vâu ft. JustaTee", "year": 2020, "mood": "heartwarming", "source": "Verified", "verified": True},
        {"title": "Hai Phút Hơn", "artist": "Pháo", "year": 2020, "mood": "viral", "source": "Verified", "verified": True},
        {"title": "Chúng Ta Của Hiện Tại", "artist": "Sơn Tùng M-TP", "year": 2020, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Yêu Đơn Phương", "artist": "OnlyC ft. Karik", "year": 2020, "mood": "sad", "source": "Verified", "verified": True},
        
        # 2019 Hits
        {"title": "Để Mị Nói Cho Mà Nghe", "artist": "Hoàng Thùy Linh", "year": 2019, "mood": "cultural", "source": "Verified", "verified": True},
        {"title": "Bạc Phận", "artist": "Jack x K-ICM", "year": 2019, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Hồng Nhan", "artist": "Jack", "year": 2019, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Bài Này Chill Phết", "artist": "Đen Vâu ft. MIN", "year": 2019, "mood": "chill", "source": "Verified", "verified": True},
        {"title": "Anh Đang Ở Đâu Đấy Anh", "artist": "Hương Giang", "year": 2019, "mood": "dance", "source": "Verified", "verified": True},
        
        # 2018 Hits
        {"title": "Trốn Tìm", "artist": "Đen Vâu", "year": 2018, "mood": "thoughtful", "source": "Verified", "verified": True},
        {"title": "Đi Để Trở Về", "artist": "Soobin Hoàng Sơn", "year": 2018, "mood": "nostalgic", "source": "Verified", "verified": True},
        {"title": "Người Lạ Ơi", "artist": "Karik ft. Orange", "year": 2018, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Chạy Ngay Đi", "artist": "Sơn Tùng M-TP", "year": 2018, "mood": "energetic", "source": "Verified", "verified": True},
        
        # 2017 Hits
        {"title": "Nơi Này Có Anh", "artist": "Sơn Tùng M-TP", "year": 2017, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Lạc Trôi", "artist": "Sơn Tùng M-TP", "year": 2017, "mood": "powerful", "source": "Verified", "verified": True},
        {"title": "Đừng Như Thói Quen", "artist": "JayKii ft. Sara Lưu", "year": 2017, "mood": "sad", "source": "Verified", "verified": True},
        {"title": "Em Gái Mưa", "artist": "Hương Tràm", "year": 2017, "mood": "emotional", "source": "Verified", "verified": True},
        
        # 2016 Hits
        {"title": "Phía Sau Một Cô Gái", "artist": "Soobin Hoàng Sơn", "year": 2016, "mood": "sweet", "source": "Verified", "verified": True},
        {"title": "Âm Thầm Bên Em", "artist": "Sơn Tùng M-TP", "year": 2016, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Buông Đôi Tay Nhau Ra", "artist": "Sơn Tùng M-TP", "year": 2016, "mood": "sad", "source": "Verified", "verified": True},
        
        # 2015 & Earlier Classics
        {"title": "Em Của Ngày Hôm Qua", "artist": "Sơn Tùng M-TP", "year": 2014, "mood": "nostalgic", "source": "Verified", "verified": True},
        {"title": "Cơn Mưa Ngang Qua", "artist": "Sơn Tùng M-TP", "year": 2013, "mood": "classic", "source": "Verified", "verified": True},
        {"title": "Yêu Xa", "artist": "Vũ Cát Tường", "year": 2015, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Sau Tất Cả", "artist": "ERIK", "year": 2015, "mood": "romantic", "source": "Verified", "verified": True},
        
        # Legendary Classics
        {"title": "Giấc Mơ Trưa", "artist": "Thuỳ Chi", "year": 2008, "mood": "nostalgic", "source": "Verified", "verified": True},
        {"title": "Nụ Hôn Và Nước Mắt", "artist": "Hà Anh Tuấn", "year": 2012, "mood": "romantic", "source": "Verified", "verified": True},
        {"title": "Tình Thôi Xót Xa", "artist": "Lam Trường", "year": 2003, "mood": "classic", "source": "Verified", "verified": True},
        {"title": "Dấu Mưa", "artist": "Trung Quân Idol", "year": 2015, "mood": "emotional", "source": "Verified", "verified": True},
        {"title": "Tình Nhớ", "artist": "Mỹ Tâm", "year": 2010, "mood": "romantic", "source": "Verified", "verified": True},
        
        # Bolero/Nhạc Vàng Classics
        {"title": "Thương Hoài Ngàn Năm", "artist": "Quang Lê", "year": 2005, "mood": "bolero", "source": "Verified", "verified": True},
        {"title": "Duyên Phận", "artist": "Như Quỳnh", "year": 1995, "mood": "bolero", "source": "Verified", "verified": True},
        {"title": "Sầu Lẻ Bóng", "artist": "Đan Nguyên", "year": 2008, "mood": "bolero", "source": "Verified", "verified": True},
    ]
    return all_songs


def get_vietnamese_song() -> Optional[str]:
    """Get Vietnamese song suggestion - tries APIs first, falls back to config."""
    global stats
    
    songs = []
    source = "Unknown"
    
    # Check cache (refresh every 30 minutes)
    now = get_now_local()
    cache_valid = (stats.song_cache_time and 
                (now - stats.song_cache_time).total_seconds() < 1800 and 
                stats.cached_songs)
    
    if cache_valid:
        songs = stats.cached_songs
        source = "Cache"
    else:
        # Try to fetch from APIs
        print("  🎵 Fetching Vietnamese songs from APIs...")
        
        # Try iTunes Vietnam first (most reliable)
        songs = fetch_itunes_vietnam()
        if songs:
            source = "iTunes Vietnam"
        
        # If iTunes fails, try ZingMP3
        if not songs:
            songs = fetch_zingmp3_trending()
            if songs:
                source = "ZingMP3"
        
        # Try Spotify playlist (curated)
        if not songs:
            songs = fetch_spotify_vietnam_playlist()
            if songs:
                source = "Spotify Vietnam"
        
        # Cache the results
        if songs:
            stats.cached_songs = songs
            stats.song_cache_time = now
    
    # Fallback to config if API fails
    if not songs and VIETNAMESE_SONGS_FALLBACK:
        all_songs = []
        for genre, song_list in VIETNAMESE_SONGS_FALLBACK.items():
            for song in song_list:
                song["genre"] = genre
                all_songs.append(song)
        songs = all_songs
        source = "Config"
    
    if not songs:
        return None
    
    # Filter out recently suggested
    available = [s for s in songs if s.get("title") not in stats.songs_suggested[-15:]]
    if not available:
        stats.songs_suggested = []
        available = songs
    
    # Pick a random song
    song = random.choice(available)
    stats.songs_suggested.append(song.get("title", ""))
    
    # Format output
    title = song.get("title", "Unknown")
    artist = song.get("artist", "Unknown")
    year = song.get("year", "?")
    mood = song.get("mood", "trending").capitalize()
    song_source = song.get("source", source)
    
    # Use template if available
    if SONG_TEMPLATES:
        template = random.choice(SONG_TEMPLATES)
        return template.format(
            title=title,
            artist=artist,
            year=year,
            mood=mood,
            genre=song_source
        )
    
    return f"""🎵 GỢI Ý NHẠC VIỆT

🎧 Bài hát: {title}
🎤 Ca sĩ: {artist}
📅 Năm: {year}
💫 Mood: {mood}
📡 Nguồn: {song_source}

🎶 Mở Spotify/YouTube và thưởng thức!
🔍 Search: "{title} {artist}"
"""


def get_random_content() -> str:
    """Randomly select and fetch content from various free APIs."""
    global stats
    
    # Use weights from config or defaults - expanded with all new content types!
    content_fetchers = [
        ("weather", get_weather, CONTENT_WEIGHTS.get("weather", 12)),
        ("quote", get_quote, CONTENT_WEIGHTS.get("quote", 10)),
        ("fact", get_random_fact, CONTENT_WEIGHTS.get("fact", 8)),
        ("advice", get_advice, CONTENT_WEIGHTS.get("advice", 8)),
        ("trivia", get_trivia, CONTENT_WEIGHTS.get("trivia", 7)),
        ("joke", get_joke, CONTENT_WEIGHTS.get("joke", 8)),
        ("news", get_news, CONTENT_WEIGHTS.get("news", 4)),
        ("history", get_today_in_history, CONTENT_WEIGHTS.get("history", 6)),
        ("cat_fact", get_cat_fact, CONTENT_WEIGHTS.get("cat_fact", 5)),
        ("dog_fact", get_dog_fact, CONTENT_WEIGHTS.get("dog_fact", 5)),
        ("activity", get_activity_suggestion, CONTENT_WEIGHTS.get("activity", 4)),
        ("affirmation", get_affirmation, CONTENT_WEIGHTS.get("affirmation", 8)),
        ("kanye", get_kanye_quote, CONTENT_WEIGHTS.get("kanye", 3)),
        ("chuck", get_chuck_norris_joke, CONTENT_WEIGHTS.get("chuck", 4)),
        ("viet_song", get_vietnamese_song, CONTENT_WEIGHTS.get("viet_song", 15)),
        ("programming", get_programming_quote, CONTENT_WEIGHTS.get("programming", 8)),
        ("dad_joke", get_dad_joke, CONTENT_WEIGHTS.get("dad_joke", 6)),
        ("riddle", get_riddle, CONTENT_WEIGHTS.get("riddle", 5)),
        ("number_fact", get_number_fact, CONTENT_WEIGHTS.get("number_fact", 5)),
        ("productivity_tip", get_productivity_tip, CONTENT_WEIGHTS.get("productivity_tip", 10)),
        ("vietnam_fact", get_vietnam_fact, CONTENT_WEIGHTS.get("vietnam_fact", 6)),
        ("mindfulness", get_mindfulness_tip, CONTENT_WEIGHTS.get("mindfulness", 8)),
        ("stoic", get_stoic_quote, CONTENT_WEIGHTS.get("stoic", 6)),
        ("fun_challenge", get_fun_challenge, CONTENT_WEIGHTS.get("fun_challenge", 5)),
        ("wisdom", get_random_wisdom, CONTENT_WEIGHTS.get("wisdom", 5)),
        # REAL PERSON QUOTES - verified from APIs!
        ("real_motivation", get_real_person_motivation, CONTENT_WEIGHTS.get("real_motivation", 15)),
        ("famous_quotes", get_famous_quotes, CONTENT_WEIGHTS.get("famous_quotes", 12)),
        # AI-Generated Content (completely FREE via Pollinations!)
        ("ai_content", get_ai_generated_content, CONTENT_WEIGHTS.get("ai_content", 10)),
        ("ai_motivation", get_ai_motivation, CONTENT_WEIGHTS.get("ai_motivation", 8)),
        ("ai_joke", get_ai_joke, CONTENT_WEIGHTS.get("ai_joke", 6)),
        ("ai_viet_song", get_ai_vietnamese_song_recommendation, CONTENT_WEIGHTS.get("ai_viet_song", 5)),
    ]
    
    # Filter out recently used content types
    available = [(n, f, w) for n, f, w in content_fetchers 
                if n not in list(stats.content_history)[-3:]]
    
    if not available:
        available = content_fetchers
    
    # Weighted random selection
    total = sum(w for _, _, w in available)
    r = random.randint(1, total)
    cumulative = 0
    
    for name, fetcher, weight in available:
        cumulative += weight
        if r <= cumulative:
            print(f"  📡 Fetching: {name}...")
            content = safe_api_call(fetcher, name)
            if content:
                stats.add_message(name)
                return content
            break
    
    # Fallback: try others
    random.shuffle(available)
    for name, fetcher, _ in available:
        print(f"  📡 Trying backup: {name}...")
        content = safe_api_call(fetcher, name)
        if content:
            stats.add_message(name)
            return content
    
    # Ultimate fallback
    return random.choice(EVENING_MESSAGES + MOTIVATION_MESSAGES)


# ============================================================
# MESSAGE GENERATORS
# ============================================================

def get_health_reminder() -> Optional[str]:
    """Generate health reminders (breaks, eyes, posture)."""
    reminders = []
    
    if should_send_eye_reminder():
        reminders.append(random.choice(EYE_CARE_REMINDERS))
    
    if should_send_break_reminder():
        reminders.append(random.choice(BREAK_REMINDERS))
    
    if reminders:
        return "\n\n".join(reminders)
    return None


def get_work_message(minutes_left: int) -> str:
    """Generate message for work hours (before 17h)."""
    parts = []
    
    # Always include countdown
    parts.append(get_countdown_message(minutes_left))
    
    # Add health reminder if due
    health = get_health_reminder()
    if health:
        parts.append(f"{'─' * 30}\n⚕️ HEALTH REMINDER\n\n{health}")
    
    # 40% chance for extra content
    if random.random() < 0.4:
        extra_content = get_random_content()
        parts.append(f"{'─' * 30}\n\n{extra_content}")
    
    return "\n\n".join(parts)


def get_countdown_message(minutes_left: int) -> str:
    """Generate countdown message with motivation."""
    theme = random.choice(["motivation", "drink water", "motivation", "energy"])
    
    if theme == "drink water":
        base = random.choice(DRINK_MESSAGES)
    else:
        base = random.choice(MOTIVATION_MESSAGES)
    
    # Time formatting with more personality
    if minutes_left <= 5:
        time_note = f"🏁 FINAL STRETCH! Only {minutes_left} minutes remaining!"
        energy = "🔥🔥🔥"
    elif minutes_left <= 10:
        time_note = f"⚡ Almost there! {minutes_left} minutes to freedom!"
        energy = "🔥🔥"
    elif minutes_left <= 30:
        time_note = f"🎯 {minutes_left} minutes left - the countdown is ON!"
        energy = "🔥"
    elif minutes_left <= 60:
        time_note = f"⏰ Less than an hour! {minutes_left} minutes to 17:00"
        energy = "💪"
    else:
        hours = minutes_left // 60
        mins = minutes_left % 60
        time_note = f"⏰ {hours}h {mins}m remaining until 17:00"
        energy = "☕"
    
    # Weekend countdown
    days_to_weekend = get_days_until_weekend()
    weekend_note = ""
    if days_to_weekend == 0:
        weekend_note = "\n🎉 It's the weekend!"
    elif days_to_weekend == 1:
        weekend_note = "\n📅 Tomorrow is Saturday! 🎊"
    elif days_to_weekend <= 2:
        weekend_note = f"\n📅 {days_to_weekend} days until weekend!"
    
    return f"{energy} {base}\n\n{time_note}{weekend_note}"


def get_evening_message() -> str:
    """Generate message for after work hours (after 17h, before 23h)."""
    now = get_now_local()
    current_time = now.strftime("%H:%M")
    day_name = now.strftime("%A")
    
    # Get random interesting content
    content = get_random_content()
    
    header = f"🌙 EVENING BROADCAST | {day_name} {current_time}\n\n"
    footer = f"\n\n{'─' * 30}\n{random.choice(EVENING_MESSAGES)}"
    
    # Add session stats occasionally
    if random.random() < 0.2:
        footer += f"\n\n📊 Session: {stats.messages_sent} msgs | Uptime: {stats.get_uptime()}"
    
    return header + content + footer


def get_sleep_message() -> str:
    """Generate bedtime reminder message (after 23h)."""
    now = get_now_local()
    current_time = now.strftime("%H:%M")
    day_name = now.strftime("%A")
    
    # Calculate hours until wake up (assuming 7 AM wake up)
    if now.hour >= SLEEP_HOUR:
        hours_until_morning = (24 - now.hour) + 7
    else:
        hours_until_morning = 7 - now.hour
    
    sleep_reminder = random.choice(SLEEP_REMINDERS)
    sleep_fact = random.choice(SLEEP_FACTS)
    
    # Urgency based on how late it is
    if now.hour >= 0 and now.hour < 3:
        urgency = "🚨 IT'S VERY LATE!"
        extra = "😰 You're seriously cutting into your sleep time!"
    elif now.hour >= 3 and now.hour < WORK_START_HOUR:
        urgency = "⚠️ IT'S EXTREMELY LATE!"
        extra = "😱 You need to sleep NOW if you want any rest!"
    elif now.hour == SLEEP_HOUR:
        urgency = "🌙 BEDTIME!"
        extra = "✨ Perfect time to start winding down."
    else:  # 23:xx or later
        urgency = "😴 TIME FOR BED!"
        extra = "📵 Put your phone away and rest!"
    
    return f"""🛏️ SLEEP REMINDER | {day_name} {current_time}

{urgency}

{sleep_reminder}

{'─' * 30}

{sleep_fact}

{'─' * 30}

⏰ If you sleep now, you can get ~{hours_until_morning} hours of sleep!

{extra}

🌟 Sweet dreams! See you tomorrow! 💤"""


def get_morning_greeting() -> str:
    """Generate morning greeting message."""
    now = get_now_local()
    day_name = now.strftime("%A")
    date_str = now.strftime("%B %d, %Y")
    
    greetings = [
        f"🌅 Good Morning! Happy {day_name}!",
        f"☀️ Rise and Shine! It's {day_name}!",
        f"🌄 Hello {day_name}! Let's make today count!",
    ]
    
    content = get_random_content()
    
    days_to_weekend = get_days_until_weekend()
    weekend_msg = ""
    if days_to_weekend == 0:
        weekend_msg = "🎉 It's the WEEKEND! Enjoy!"
    elif days_to_weekend == 1:
        weekend_msg = "🎊 Almost there! Weekend starts tomorrow!"
    else:
        weekend_msg = f"📅 {days_to_weekend} days until the weekend"
    
    return f"""{random.choice(greetings)}

📆 {date_str}
{weekend_msg}

{'─' * 30}

{content}

{'─' * 30}

💪 Have a productive day!"""


# ============================================================
# INTERVAL & PUBLISH LOGIC
# ============================================================

def get_sleep_interval(minutes_left: int) -> int:
    """
    Dynamic sleep interval.
    """
    now = get_now_local()
    hour = now.hour
    
    # Late night sleep (23h - 5h)
    if hour >= SLEEP_HOUR or hour < 5:
        print(f"  → 😴 SLEEP MODE (Late): Reminding every {SLEEP_MODE_MINS} minutes")
        return SLEEP_MODE_MINS * 60
    
    # Morning pre-work (5h - 8h) - High Frequency as requested
    elif hour < WORK_START_HOUR:
        print(f"  → 🌅 MORNING MODE: Broadcasting every {EVENING_MODE_MINS} minute(s)")
        return EVENING_MODE_MINS * 60
        
    # Evening post-work (17h - 23h) - High Frequency as requested
    elif minutes_left < 0:
        print(f"  → 🌙 EVENING MODE: Broadcasting every {EVENING_MODE_MINS} minute(s)")
        return EVENING_MODE_MINS * 60
        
    # Final countdown (10 mins before 17h)
    elif minutes_left <= 10:
        print(f"  → 🔴 FINAL COUNTDOWN: Sending every {FINAL_COUNTDOWN_MINS} minute(s)")
        return FINAL_COUNTDOWN_MINS * 60
        
    # Active mode
    elif minutes_left <= 40:
        print(f"  → 🟡 ACTIVE MODE: Sending every {ACTIVE_MODE_MINS} minutes")
        return ACTIVE_MODE_MINS * 60
        
    # Normal Work mode
    else:
        print(f"  → 🟢 NORMAL MODE: Sending every {NORMAL_MODE_MINS} minutes")
        return NORMAL_MODE_MINS * 60


def publish_message() -> int:
    """Main publish function."""
    minutes_left = get_minutes_remaining()
    now = get_now_local()
    timestamp = now.strftime('%H:%M:%S')
    hour = now.hour
    
    # Check for sleep mode first (after 23h or before 8h)
    if hour >= SLEEP_HOUR or hour < WORK_START_HOUR:
        message = get_sleep_message()
        mode = "😴 SLEEP"
    elif minutes_left < 0:
        # AFTER 17h - Evening broadcast mode (17h-23h)
        message = get_evening_message()
        mode = "🌙 EVENING"
    elif minutes_left == 0:
        # Exactly 17h
        message = """🎉🎊 IT'S 17:00! 🎊🎉

🏁 Work is DONE! 

✅ You made it through another day!
🌅 Time to relax and enjoy your evening!
🎬 Watch something fun!
🍽️ Treat yourself to good food!

👏 Great job today! You're amazing! ✨"""
        mode = "🎉 FINISH"
    elif hour < WORK_START_HOUR:
        # Before work hours - Morning mode
        message = get_morning_greeting()
        mode = "🌅 MORNING"
    else:
        # BEFORE 17h - Work countdown mode
        message = get_work_message(minutes_left)
        mode = "⏰ COUNTDOWN"
    
    print(f"\n[{timestamp}] {mode}")
    preview = message.replace('\n', ' ')[:120]
    print(f"  {preview}...")
    
    send_mqtt(message)
    return minutes_left


def send_mqtt(message: str) -> bool:
    """Sends message via MQTT with retry, includes system metrics."""
    max_retries = 3
    
    # Append system metrics to message
    system_metrics = get_system_metrics()
    full_message = message + "\n" + system_metrics
    
    for attempt in range(max_retries):
        try:
            client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"{CLIENT_ID}_{random.randint(1000, 9999)}"
            )
            
            # Set username/password if provided
            if MQTT_USERNAME and MQTT_PASSWORD:
                client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
                
            client.connect(MQTT_BROKER, MQTT_PORT, 60)
            result = client.publish(MQTT_TOPIC, full_message)
            result.wait_for_publish(timeout=5)
            client.disconnect()
            print(f"  ✅ Sent to {MQTT_TOPIC} (with system metrics)")
            return True
        except Exception as e:
            print(f"  ⚠️ MQTT Error (attempt {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return False


# --- MAIN LOOP ---
if __name__ == "__main__":
    print("=" * 60)
    print("🚀 SMART BROADCAST TIMER v3.0 - Started!")
    print("=" * 60)
    print(f"📁 Config: {CONFIG_FILE}")
    print(f"📍 Target: {TARGET_HOUR}:00 (UTC+{TIMEZONE_OFFSET})")
    print(f"😴 Bedtime: {SLEEP_HOUR}:00")
    print(f"🌍 Weather City: {WEATHER_CITY}")
    print(f"📡 Broker: {MQTT_BROKER}:{MQTT_PORT}")
    print(f"📨 Topic: {MQTT_TOPIC}")
    print("-" * 60)
    print("⏰ BEFORE 17:00 (Work Mode):")
    print("   • Countdown + Motivation + Drink reminders")
    print("   • Health reminders (eyes, breaks, breathing)")
    print("   • Productivity tips & programming wisdom")
    print("-" * 60)
    print("🌙 17:00-23:00 (Evening Mode):")
    print("   • Weather, quotes, facts, news, jokes")
    print("   • Trivia, riddles, dad jokes & more!")
    print("   • 🎵 Vietnamese song suggestions (API + fallback)!")
    print("   • Mindfulness & wisdom content")
    print("-" * 60)
    print("😴 AFTER 23:00 (Sleep Mode):")
    print("   • Bedtime reminders every 5 minutes")
    print("   • Sleep facts and health tips")
    print("-" * 60)
    # Count content sources
    total_content_types = 25  # All our content fetchers
    print(f"📡 {total_content_types}+ content sources integrated!")
    print(f"🎵 Vietnamese songs from iTunes/ZingMP3/Spotify APIs!")
    print(f"💾 Fallback: {sum(len(s) for s in VIETNAMESE_SONGS_FALLBACK.values())} songs in config")
    print("=" * 60)

    while True:
        try:
            # Publish and get remaining minutes
            minutes_left = publish_message()
            
            # Calculate dynamic sleep interval
            sleep_seconds = get_sleep_interval(minutes_left)
            
            print(f"  💤 Next broadcast in {sleep_seconds // 60} minute(s)...")
            print(f"  📊 Stats: {stats.messages_sent} msgs | {stats.api_calls} API calls | Uptime: {stats.get_uptime()}\n")
            time.sleep(sleep_seconds)
            
        except KeyboardInterrupt:
            print("\n\n" + "=" * 60)
            print("👋 Broadcast stopped by user!")
            print(f"📊 Final Stats:")
            print(f"   • Messages sent: {stats.messages_sent}")
            print(f"   • API calls: {stats.api_calls}")
            print(f"   • API failures: {stats.api_failures}")
            print(f"   • Songs suggested: {len(stats.songs_suggested)}")
            print(f"   • Uptime: {stats.get_uptime()}")
            print("=" * 60)
            print("Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n⚠️ Error: {e}")
            print("  Retrying in 60 seconds...")
            time.sleep(60)
