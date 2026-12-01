# Multi-Agent Travel Planner

A Python project where 8 small "agents" work together to plan a trip. Each agent has one job and shares data through a common context; a Planner (orchestrator) runs them in order. Works offline, and becomes AI-powered when you add an API key.

## Agents
| Agent | Job |
|---|---|
| Destination Agent | Finds places for the chosen city |
| Itinerary Agent | Builds a day-wise plan matching your interests |
| Weather Agent | Fetches a live forecast (Open-Meteo, no key needed) |
| Packing Agent | Makes a packing list from weather or climate |
| Food Agent | Suggests must-try local dishes |
| Tips Agent | Gives best season and a local tip |
| Budget Agent | Calculates cost and checks your budget |
| AI Guide Agent | Writes a personalised intro using the Claude API (optional) |

## Features
- 6 cities: Goa, Jaipur, Manali, Hyderabad, Kerala, Delhi
- Interest-based planning (beach, history, food, adventure...)
- Travel styles: budget, standard, luxury
- Live weather forecast, smart packing list
- Optional AI-written trip intro
- Input validation, saves plan to a text file

## Tech Used
Python 3 (built-in libraries only, nothing to install)

## How to Run
```
python travel_planner.py
```
##sample output
<img width="351" height="97" alt="Screenshot 2026-12-01 at 8 18 57 PM" src="https://github.com/user-attachments/assets/7bbcf4a4-5c7d-49f0-956c-850705bc19db" />



## Optional: Enable the AI Guide
1. Get an API key from the Anthropic Console (console.anthropic.com).
2. Set it as an environment variable (never write it in the code):
   - Windows (PowerShell): `$env:ANTHROPIC_API_KEY="your-key"`
   - Mac/Linux: `export ANTHROPIC_API_KEY="your-key"`
3. Run the program again.

## Future Improvements
- Web interface with HTML and CSS
- Real hotel and place data from a Places API
- Currency conversion agent
