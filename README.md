# Smart Monitor and Reminder 🚀 v2.1.0

A Docker-containerized MQTT broadcast service that sends machine monitoring data, motivational messages, weather updates, quotes, Vietnamese song suggestions, **AI-generated content**, **crazy/funny features**, and much more!

## 🆕 What's New in v2.1.0 - The Chaos Update! 🤪

- **🎲 Random Send Intervals** - Messages now send with ±30% variance for natural timing
- **🍅 Pomodoro Timer** - Built-in 25/5/15 minute work/break cycles
- **🎯 Focus Mode** - Quiet hours with reduced message frequency
- **📊 Daily Summary** - End-of-day statistics at 17:00
- **⚡ Faster Intervals** - Reduced from 10min to 7min for more updates
- **🤪 CRAZY FEATURES** - Roasts, chaos mode, achievements, and more!

## ✨ Features

### 🤪 Crazy & Funny Features (NEW in v2.1!)

| Feature | Description |
|---------|-------------|
| 🔥 **Roast Messages** | The bot roasts you about your work habits |
| 🌪️ **Chaos Mode** | Unhinged suggestions like "quack at your screen" |
| 🤔 **Existential Thoughts** | "If you fix a bug but no one reviews your PR..." |
| 👏 **Sarcastic Motivation** | "WOW, you're still here? That's... commitment?" |
| 🦑 **Weird Facts** | "Octopuses have three hearts. Your code has zero." |
| 📧 **Passive Aggressive** | "Per my last reminder... DRINK WATER." |
| 🔥 **HYPE Mode** | EXTREME MOTIVATION with lots of emojis |
| 🔺 **Conspiracy Theories** | "What if meetings ARE a simulation?" |
| 🎮 **Mini Games** | Rock Paper Scissors, word scrambles |
| 📺 **Plot Twists** | "The bug was YOU all along!" |
| 🎯 **Vibe Check** | Random vibe status with chaos index |
| 🥠 **Fortune Cookies** | Silly developer fortunes |
| 🏆 **Achievements** | Fake achievements like "Bug Whisperer" |
| 🎬 **Dramatic Countdowns** | "DEFCON 1: {mins} minutes to go-home-o'clock!" |

### 🤖 AI-Generated Content

- **Pollinations AI** - Completely FREE, no API key needed!
- **DeepInfra** - Optional (free tier with API key)
- **HuggingFace** - Optional (free tier with API key)
- **AI Content Types:**
  - 🔥 AI Motivation - Unique motivational messages
  - ⚡ AI Productivity Tips - Custom work advice
  - 🧘 AI Mindfulness - Breathing exercises
  - 🧠 AI Fun Facts - Interesting trivia
  - 💻 AI Coding Tips - Programming advice
  - 😄 AI Jokes - Fresh humor
  - 🇻🇳 AI Vietnamese Music - Song recommendations

### �️ System Monitoring (NEW!)

- **Real-time Metrics** - CPU, RAM, Disk, Temperature
- **Automatic Reporting** - Included with every MQTT message
- **Comprehensive Data** - Network I/O, battery, load average, uptime
- **Cross-platform** - Works on Linux, macOS, Windows (with feature detection)

### �📡 30+ Content Sources

- **Weather Updates** - Real-time weather from OpenMeteo (More reliable)
- **Inspirational Quotes** - ZenQuotes, Stoic wisdom
- **Random Facts** - Useless facts, number facts, year facts, math facts
- **Jokes** - Regular jokes, dad jokes, Chuck Norris jokes
- **Trivia & Riddles** - Test your knowledge!
- **News Headlines** - Vietnamese news updates
- **Today in History** - Historical events
- **Animal Facts** - Cat facts, dog facts
- **Activity Suggestions** - Bored API ideas
- **Affirmations** - Daily positive affirmations
- **Celebrity Quotes** - Kanye West quotes
- **Programming Wisdom** - Coding tips & quotes
- **Vietnam Facts** - Learn about Vietnam!
- **Mindfulness** - Breathing exercises & meditation tips
- **Productivity Tips** - Work smarter!
- **Fun Challenges** - Daily micro-challenges

### 🎵 Vietnamese Song Suggestions (NEW!)

- **iTunes Vietnam API** - Top songs from iTunes Vietnam charts
- **ZingMP3 Integration** - Trending Vietnamese music
- **Spotify Vietnam** - Curated top 50 playlist
- **Fallback Library** - 60+ pre-configured songs in 6 genres

### ⚕️ Health Reminders

- **Eye Care** - 20-20-20 rule reminders
- **Break Reminders** - Stretch & movement prompts
- **Hydration** - Water drinking reminders
- **Breathing Exercises** - Box breathing, 4-7-8 technique
- **Posture Checks** - Sit up straight!
- **Sleep Reminders** - Bedtime notifications after 23:00

### 🖥️ System Monitoring (NEW!)

- **Compact Summary** - `CPU: 25% (2.4GHz) | RAM: 40% | Temp: 45°C`
- **Overload Detection** - Automatically warns if usage > 90% or Temp > 85°C

### ⏰ Smart Scheduling

- **Morning Mode (05:00-08:00)** - 3 min intervals to start the day
- **Work Mode (08:00-17:00)** - 7 min intervals (with ±30% random variance)
- **Active Mode (Last 40 min)** - 7 min intervals
- **Final Countdown (Last 10 min)** - 30 second intervals!
- **Evening Mode (17:00-23:00)** - 3 min intervals for relaxation
- **Sleep Mode (23:00-05:00)** - 10 min reminders

### 🍅 Pomodoro Timer (NEW in v2.0!)

- **25 min work sessions** (configurable)
- **5 min short breaks**
- **15 min long breaks** every 4 sessions
- **Session tracking** and progress messages

### 🎯 Focus Mode (NEW in v2.0!)

- **Quiet hours** (default 9:00-12:00)
- **2x interval multiplier** during focus time
- **Reduced distractions** for deep work

## 🚀 Quick Start

### With Docker Compose (Recommended)

```bash
cd smart-broadcast
docker compose up -d --build
```

### With Makefile

```bash
make up        # Build and run
make logs      # View logs
make stop      # Stop container
make rebuild   # Rebuild and restart
```

### View Logs

```bash
docker logs -f smart-broadcast
```

## 🛠️ Configuration

All settings are now in `config.json` - no code changes needed!

### MQTT Settings

Sensitive MQTT settings (broker, credentials) are now in `mqtt-info.json` (not committed to git). Create this file manually if deployment.

**mqtt-info.json template:**

```json
{
  "mqtt": {
    "broker": "127.0.0.1",
    "port": 1883,
    "topic": "office/reminder",
    "client_id": "TimeAnnouncer_AI-Bot",
    "username": "your_username",
    "password": "your_password"
  }
}
}
```

### Time Settings

```json
"time_settings": {
  "target_hour": 17,
  "work_start_hour": 8,
  "sleep_hour": 23,
  "timezone_offset": 7
}
```

### Broadcast Intervals (in minutes)

```json
"intervals": {
  "normal_mode_minutes": 7,
  "active_mode_minutes": 7,
  "final_countdown_minutes": 0.5,
  "evening_mode_minutes": 3,
  "morning_mode_minutes": 3,
  "sleep_mode_minutes": 10,
  "break_reminder_minutes": 45,
  "eye_reminder_minutes": 20,
  "breathing_reminder_minutes": 60,
  "water_reminder_minutes": 30
}
```

### 🎲 Randomization Settings (NEW!)

```json
"randomization": {
  "enabled": true,
  "variance_percent": 0.3,
  "min_interval_seconds": 30,
  "max_interval_seconds": 1800
}
```

### 🍅 Pomodoro Settings (NEW!)

```json
"pomodoro": {
  "enabled": true,
  "work_minutes": 25,
  "short_break_minutes": 5,
  "long_break_minutes": 15,
  "sessions_before_long_break": 4
}
```

### 🎯 Focus Mode Settings (NEW!)

```json
"focus_mode": {
  "enabled": false,
  "quiet_hours_start": 9,
  "quiet_hours_end": 12,
  "reduced_frequency_multiplier": 2.0
}
```

### 📊 Daily Summary Settings (NEW!)

```json
"daily_summary": {
  "enabled": true,
  "summary_hour": 17,
  "include_stats": true
}
```

### Content Weights

Control how often each content type appears:

```json
"content_weights": {
  "weather": 12,
  "quote": 10,
  "viet_song": 15,
  "productivity_tip": 10,
  "mindfulness": 8,
  "ai_content": 10,
  "ai_motivation": 8,
  "ai_joke": 6,
  ...
}
```

### 🤖 AI Generation Settings

```json
"ai_generation": {
  "enabled": true,
  "provider": "pollinations",
  "deepinfra_api_key": "",
  "huggingface_api_key": "",
  "ai_content_weight": 10,
  "custom_prompts": {
    "motivation": "Your custom prompt...",
    "productivity": "Your custom prompt...",
    "mindfulness": "Your custom prompt...",
    "fun_fact": "Your custom prompt...",
    "coding_tip": "Your custom prompt...",
    "health_reminder": "Your custom prompt...",
    "vietnamese_greeting": "Your custom prompt..."
  }
}
```

**Available AI Providers:**
| Provider | Free? | API Key? | Notes |
|----------|-------|----------|-------|
| Pollinations | ✅ Completely FREE | ❌ None needed | Default, recommended |
| DeepInfra | ✅ Free tier | ✅ Required | Better quality |
| HuggingFace | ✅ Free tier | ✅ Required | Many models |

### Customizable Messages

All messages can be customized in `config.json`:

- `motivation` - Motivational messages (25+)
- `drink_water` - Hydration reminders (16+)
- `evening` - Evening messages (16+)
- `break_reminders` - Stretch/break prompts (15+)
- `eye_care` - Eye care reminders (12+)
- `sleep_reminders` - Bedtime messages (14+)
- `sleep_facts` - Sleep health facts (14+)
- `breathing_exercises` - Breathing techniques (10+)
- `mindfulness` - Mindfulness prompts (12+)
- `productivity_tips` - Work tips (18+)
- `vietnam_facts` - Vietnam trivia (15+)
- `programming_wisdom` - Coding wisdom (15+)
- `morning_greetings` - Morning messages (10+)
- `fun_challenges` - Daily challenges (10+)
- `random_wisdom` - Wise quotes (10+)

## 📁 Project Structure

```
smart-monitor-and-reminder/
├── app.py              # Main application (v2.1.0)
├── config.json         # All configuration (editable!)
├── mqtt-info.json      # MQTT credentials (not in git)
├── Dockerfile          # Docker image (Python 3.15)
├── docker-compose.yml  # Docker compose config
├── Makefile            # Convenient commands
├── requirements.txt    # Python dependencies
├── CHANGELOG.md        # Version history
└── README.md           # This file
```

## 🔧 Dependencies

The application uses the following Python packages:

- **paho-mqtt** (>=2.1.0) - MQTT client for message publishing
- **requests** (>=2.32.3) - HTTP library for API calls
- **psutil** (>=6.1.1) - System and process utilities for monitoring
- **python-dateutil** (>=2.9.0) - Better date/time handling
- **ratelimit** (>=2.2.1) - API rate limiting

All dependencies are automatically installed in the Docker container.

## 🔧 API Endpoints Used

All FREE APIs - no API keys required!

| API                              | Purpose                     |
| -------------------------------- | --------------------------- |
| OpenMeteo                        | Weather data (Free, No Key) |
| zenquotes.io                     | Inspirational quotes        |
| uselessfacts.jsph.pl             | Random facts                |
| adviceslip.com                   | Life advice                 |
| opentdb.com                      | Trivia questions            |
| official-joke-api                | Jokes                       |
| newsdata.io                      | Vietnamese news             |
| history.muffinlabs.com           | Historical events           |
| catfact.ninja                    | Cat facts                   |
| dog-api.kinduff.com              | Dog facts                   |
| boredapi.com                     | Activity suggestions        |
| affirmations.dev                 | Positive affirmations       |
| api.kanye.rest                   | Kanye quotes                |
| api.chucknorris.io               | Chuck Norris jokes          |
| icanhazdadjoke.com               | Dad jokes                   |
| riddles-api.vercel.app           | Riddles                     |
| numbersapi.com                   | Number/math/year facts      |
| programming-quotesapi.vercel.app | Programming quotes          |
| stoic.tekloon.net                | Stoic philosophy            |
| itunes.apple.com/vn              | Vietnamese music charts     |

## 🎵 Vietnamese Music Sources

1. **iTunes Vietnam RSS** - Top songs chart (most reliable)
2. **ZingMP3 API** - Trending Vietnamese music
3. **Spotify Vietnam** - Top 50 Vietnam playlist (curated)
4. **Config Fallback** - 60+ songs in 6 genres if APIs fail

### Song Genres in Fallback

- Ballad
- Energetic
- Indie/Lofi
- Classic VPop
- Rap/Hip-hop
- Trending 2024

## 📊 Broadcast Modes

| Time        | Mode    | Interval | Variance | Content               |
| ----------- | ------- | -------- | -------- | --------------------- |
| 05:00-08:00 | Morning | 3 min    | ±30%     | Greeting + Weather    |
| 08:00-16:50 | Normal  | 7 min    | ±30%     | Countdown + Content + Crazy |
| 16:50-17:00 | Final   | 30 sec   | ±30%     | Urgent countdown      |
| 17:00-23:00 | Evening | 3 min    | ±30%     | Entertainment + Songs + Chaos |
| 23:00-05:00 | Sleep   | 10 min   | ±30%     | Sleep reminders       |

## 🎨 Sample Messages

### Countdown Mode (with Crazy Features!)

```
🔥 You're doing amazing! Keep that momentum going strong!

⏰ 2h 30m remaining until 17:00
📅 3 days until weekend!

──────────────────────────────
🎯 VIBE CHECK
━━━━━━━━━━━━━━━━━━━
Current Vibe: caffeinated disaster
Energy Level: 🤩 ████████░░░
Chaos Index: 73%
━━━━━━━━━━━━━━━━━━━

──────────────────────────────
🏆 ACHIEVEMENT UNLOCKED!
╔════════════════════════════╗
║  🦆 Rubber Duck Therapist
║  ────────────────────────
║  Explained problems to inanimate objects
║  
║  +4521 XP  ⭐⭐⭐⭐
╚════════════════════════════╝
```

### Roast Message

```
🔥 ROAST: You've been staring at that screen so long, your eyes filed a complaint!
```

### Fortune Cookie

```
🥠 FORTUNE COOKIE
━━━━━━━━━━━━━━━━━━━
🎲 Your next commit will have zero bugs. Just kidding. LOL.

Lucky emoji: 🦆
Lucky color: #FF69B4
━━━━━━━━━━━━━━━━━━━
```

### Vietnamese Song

```
🎵 GỢI Ý NHẠC VIỆT

🎧 Bài hát: Đừng Làm Trái Tim Anh Đau
🎤 Ca sĩ: Sơn Tùng M-TP
📅 Năm: 2024
💫 Mood: Emotional
📡 Nguồn: iTunes Vietnam

🎶 Mở Spotify/YouTube và thưởng thức!
🔍 Search: "Đừng Làm Trái Tim Anh Đau Sơn Tùng M-TP"
```

### Sleep Reminder

```
🛏️ SLEEP REMINDER | Monday 23:45

🚨 IT'S VERY LATE!

😴 TIME TO SLEEP! Your body needs 7-8 hours of rest!

💡 Sleep helps consolidate memories and learning!

⏰ If you sleep now, you can get ~7 hours of sleep!

📵 Put your phone away and rest!

🌟 Sweet dreams! See you tomorrow! 💤
```

=== SYSTEM METRICS ===
🖥️ CPU: 25.2% (2.0GHz) | RAM: 59.99% | Temp: 48.25°C ⚠️ OVERLOAD: RAM
====================

## 🔄 Updating

To update messages or settings:

1. Edit `config.json` for general settings
2. Edit `mqtt-info.json` for MQTT settings
3. Edit `app.py` for advanced customizations
4. Run `make rebuild`

No code changes needed for most customizations!

## 📝 License

MIT License - Feel free to use and modify!

## 🙏 Credits

Built with ❤️ using Python 3.15, Docker, and many awesome free APIs!

## 📜 Changelog

See [CHANGELOG.md](CHANGELOG.md) for full version history.

### Recent Updates

- **v2.1.0** (2026-01-29) - The Chaos Update! 🤪 Roasts, achievements, vibe checks
- **v2.0.0** (2026-01-29) - Random intervals, Pomodoro, Focus mode, Daily summary
- **v1.0.0** (2026-01-24) - Initial release with 30+ content sources
