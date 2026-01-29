# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2026-01-29

### 🤪 The Chaos Update - Because Work Should Be Fun!

### Added

- **🔥 Roast Messages**: The bot now roasts you occasionally. You're welcome.
- **🌪️ Chaos Mode**: Random chaotic suggestions to spice up your day
- **🤔 Existential Thoughts**: Deep (and ridiculous) philosophical musings
- **🎬 Dramatic Countdowns**: Because "{mins} minutes left" was too boring
- **👏 Sarcastic Motivations**: Motivation, but make it passive-aggressive
- **🦑 Weird Facts**: Useless but entertaining animal facts
- **📧 Passive Aggressive Reminders**: "Per my last email..." energy
- **🔥 HYPE Mode**: EXTREME MOTIVATION when you need it
- **🔺 Conspiracy Theories**: What if meetings ARE a simulation?
- **🎮 Mini Games**: Rock Paper Scissors, word scrambles, quick math
- **📺 Plot Twists**: Unexpected narrative moments in your workday
- **🎯 Vibe Check**: Random vibe status with chaos index
- **🥠 Fortune Cookies**: Silly developer fortunes
- **🏆 Fake Achievements**: Unlockable achievements for surviving work

### Changed

- Work messages now have 30% chance for crazy content
- Evening messages now have 25% chance for chaos
- Added vibe checks (15% chance)
- Added fortune cookies (10% chance)
- Added achievement unlocks (8% chance)

---

## [2.0.0] - 2026-01-29

### 🚀 Major Release - January 2026 Update

This release brings significant improvements including randomized intervals, Pomodoro timer, focus mode, and updated dependencies to January 2026 versions.

### Added

- **🎲 Random Send Intervals**: Messages now send with ±30% variance from base intervals, making the timing feel more natural and less predictable
  - Configurable variance percentage (default 30%)
  - Min/max bounds to prevent extreme intervals
  - Logged variance applied for each send

- **🍅 Pomodoro Timer**: Built-in Pomodoro technique support
  - 25-minute work sessions (configurable)
  - 5-minute short breaks
  - 15-minute long breaks every 4 sessions
  - Session tracking and progress messages

- **🎯 Focus Mode**: Quiet hours for deep work
  - Configurable quiet hours (default 9:00-12:00)
  - Reduced message frequency during focus time
  - 2x interval multiplier (configurable)

- **📊 Daily Summary**: End-of-day statistics
  - Automatic summary at 17:00
  - Message count, API stats, Pomodoro sessions
  - Top content types breakdown
  - Uptime and performance metrics

- **📝 Logging**: Proper Python logging module
  - Timestamped log entries
  - Configurable log levels
  - Cleaner console output

- **🏥 Docker Health Check**: Container health monitoring
  - 5-minute interval checks
  - Automatic restart on failure
  - Graceful startup period

- **📦 New Dependencies**:
  - `pydantic>=2.10.0` - Configuration validation
  - `aiohttp>=3.11.0` - Async HTTP support
  - `python-dateutil>=2.9.0` - Better date handling
  - `ratelimit>=2.2.1` - API rate limiting

### Changed

- **⚡ Decreased Base Intervals** (faster updates):
  - Normal mode: 10 → 7 minutes
  - Active mode: 10 → 7 minutes
  - Evening mode: 5 → 3 minutes
  - Morning mode: 5 → 3 minutes (new separate setting)
  - Sleep mode: 15 → 10 minutes
  - Final countdown: 1 → 0.5 minutes (30 seconds)

- **🐳 Docker Base Image**: Changed from `python:3.14-slim` (alpha) to `python:3.15-slim` (latest)

- **📦 Updated Dependencies** to January 2026 versions:
  - `paho-mqtt>=2.2.0` (was ≥2.1.0)
  - `requests>=2.32.3` (unchanged, already latest)
  - `psutil>=6.1.1` (unchanged, already latest)

- **🔧 SessionStats Class**: Enhanced with dataclasses
  - Added `PomodoroState` dataclass
  - Added content type tracking
  - Added interval history tracking
  - Added daily reset functionality

- **📄 Version Info**: Added `__version__` and `__updated__` module variables

### Fixed

- **🕐 Morning Mode**: Now uses dedicated `MORNING_MODE_MINS` instead of sharing with evening
- **📊 Content History**: Increased from 10 to 20 items for better duplicate detection

### Configuration

New `config.json` sections:

```json
{
  "randomization": {
    "enabled": true,
    "variance_percent": 0.3,
    "min_interval_seconds": 30,
    "max_interval_seconds": 1800
  },
  "pomodoro": {
    "enabled": true,
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "sessions_before_long_break": 4
  },
  "focus_mode": {
    "enabled": false,
    "quiet_hours_start": 9,
    "quiet_hours_end": 12,
    "reduced_frequency_multiplier": 2.0
  },
  "daily_summary": {
    "enabled": true,
    "summary_hour": 17,
    "include_stats": true
  },
  "intervals": {
    "morning_mode_minutes": 3
  }
}
```

---

## [1.0.0] - 2026-01-24

### Added

- **🚀 Initial Release** - Smart Monitor and Reminder System
- Vietnamese song suggestions via iTunes/ZingMP3/Spotify APIs
- 30+ content sources integration
- AI-generated content via Pollinations API
- System metrics monitoring (CPU, RAM, Temperature)
- Health reminders (20-20-20 eye rule, breaks, hydration, breathing)
- Smart scheduling based on time of day
- MQTT message publishing
- Configuration via JSON files
- Multiple content types (weather, quotes, facts, jokes)

### Features

- Work countdown mode (8:00-17:00)
- Evening relaxation mode (17:00-23:00)
- Sleep reminder mode (23:00-05:00)
- Morning greeting mode (05:00-08:00)
