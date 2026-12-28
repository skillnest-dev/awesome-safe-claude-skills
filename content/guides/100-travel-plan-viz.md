---
url: https://skillnest.dev/skills/travel-plan-viz/
title: "travel-plan-viz: Trip Planner Skill That Builds an HTML Page"
description: "travel-plan-viz turns a trip into one offline-readable, mobile-first HTML page: map, daily timeline, booking reminders, flights and hotels. Install for Claude Code."
h1: "travel-plan-viz: Turn a Trip Plan into a Mobile HTML Page"
repo: "zexuanw958-svg/travel-plan-viz"
---

# travel-plan-viz: Turn a Trip Plan into a Mobile HTML Page

## What it does
travel-plan-viz ("Migo", by zexuanw958-svg) is a Claude Code and Codex skill that turns a trip into one good-looking HTML file that works on a phone and reads offline. Say "plan me a 4-day trip to Hong Kong" and it researches online, builds the itinerary and writes the page. Or hand it a plan you already have and it renders that, with a few optional suggestions.

## What the page has
* **Interactive map:** Leaflet with free map tiles (no API key), numbered stops, the route in order and one-tap navigation (Apple Maps on iOS, geo links on Android, Amap in China, Google Maps elsewhere). Coordinates from Chinese map services are corrected so pins don't drift.
* **Daily timeline:** morning, afternoon and evening, each stop with a photo, rating and one-line note.
* **Booking reminders:** works back from your departure date to "book X before day Y", shown as a to-do list.
* **Before you go:** weather, clothing and typhoon notes for the season, payment methods, apps to install and when to buy tickets.
* **Flights and hotels:** 3 to 5 real flight options if you have not booked, and hotel areas with budget, mid and high-end picks.
* **Food:** suggestions for each meal with dishes to order and rough prices.

## Built-in checks
A `validate.js` script checks the page after it is generated: missing fields, coordinates out of range or far from the rest (a sign of swapped latitude and longitude or the wrong city), and required sections. The trip data is embedded as JSON, so you can hand the HTML back and say "move X from day 3 to day 4".

## Install
```bash
git clone https://github.com/zexuanw958-svg/travel-plan-viz.git
cd travel-plan-viz
ln -sfn "$(pwd)/travel-plan-viz" ~/.claude/skills/travel-plan-viz
```
A step-by-step beginner guide for Windows and Mac is in the repo's INSTALL.md. The README is mainly in Chinese with an English section.

## Check before you travel
Flight times, prices and opening hours come from web research and change; confirm them with the airline, hotel or venue before you book.
