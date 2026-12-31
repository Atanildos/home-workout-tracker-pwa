# Home Workout Pro (PWA)

A mobile-first **Progressive Web App (PWA)** designed to organize home workouts, cardio activities, and daily fitness consistency without requiring app store downloads.

## Key Features

- **Weekly Routine Planner:** Organize exercises across all 7 days of the week categorized by muscle groups and cardio modalities (Walking, Stationary Bike, Boxing, Strength Training).
- **Session & Rest Timers:** Built-in workout duration tracker (logging start time and total duration) paired with a quick-access rest countdown timer featuring Web Audio API sound alerts.
- **Daily Streak & Motivation:** Automatic consecutive-day streak counter and daily motivational quotes to reinforce habit consistency.
- **Smartwatch Calorie & Weight Analytics:** Log calories burned per session (compatible with smartwatch tracking) and body weight over time with native interactive charts.
- **Offline-First & Portable:** Powered by a Service Worker and `localStorage` with one-click JSON backup and restore functionality.

## Tech Stack

- **HTML5 & CSS3** (Custom dark UI, responsive mobile layout)
- **Vanilla JavaScript (ES6+)** (State management, native SVG/Canvas data visualization, Web Audio API)
- **PWA Architecture** (`manifest.json` + Service Worker caching)

## Installation (Mobile)

1. Open the live GitHub Pages URL on your mobile browser (Chrome or Samsung Internet).
2. Tap **Add to Home Screen** / **Install App** from the browser menu.
3. Launch directly from your home screen in standalone mode.

## Backend API (Python / FastAPI)

In addition to the PWA frontend hosted on GitHub Pages with Firebase authentication and cross-device sync, this repository includes a REST API built with **FastAPI** to manage workout sessions, body weight progression, calorie tracking, and consecutive-day streak analytics.

## Project Structure

```text
home-workout-tracker-pwa/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── index.html
├── manifest.json
└── sw.js
