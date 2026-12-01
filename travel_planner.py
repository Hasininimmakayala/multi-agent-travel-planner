"""
Multi-Agent Travel Planner  (v3 - AI powered)

Each agent has ONE job and shares a common `context` dictionary.
The Planner (orchestrator) runs the agents one after another.

Flow:
Destination -> Itinerary -> Weather -> Packing -> Food -> Tips
            -> Budget -> AI Guide -> Report

Works fully OFFLINE. If you set an API key, the AI Guide agent
switches on automatically. Live weather needs only internet (no key).
"""
import os
import json
import urllib.request
import urllib.error

# ---------- Settings ----------
ANTHROPIC_MODEL = "claude-sonnet-5-5"     # change if your key uses another model
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")   # never hard-code keys!

# ---------- Sample data (add your own cities!) ----------
# Each place is (name, interest tag)
CITY_DATA = {
    "goa": {
        "lat": 15.50, "lon": 73.83, "climate": "hot",
        "places": [("Baga Beach", "beach"), ("Fort Aguada", "history"),
                   ("Basilica of Bom Jesus", "culture"), ("Dudhsagar Falls", "adventure"),
                   ("Anjuna Flea Market", "shopping"), ("Palolem Beach", "beach")],
        "dishes": ["Fish curry rice", "Bebinca", "Pork vindaloo"],
        "best_season": "November to February",
        "tip": "Rent a scooter for easy travel between beaches.",
        "hotel_per_night": 2500, "food_per_day": 800, "local_travel_per_day": 500,
    },
    "jaipur": {
        "lat": 26.91, "lon": 75.79, "climate": "hot",
        "places": [("Amber Fort", "history"), ("City Palace", "culture"),
                   ("Hawa Mahal", "history"), ("Jantar Mantar", "culture"),
                   ("Nahargarh Fort", "adventure"), ("Johari Bazaar", "shopping")],
        "dishes": ["Dal baati churma", "Pyaaz kachori", "Ghewar"],
        "best_season": "October to March",
        "tip": "Start forts early in the morning to avoid heat and crowds.",
        "hotel_per_night": 2000, "food_per_day": 700, "local_travel_per_day": 400,
    },
    "manali": {
        "lat": 32.24, "lon": 77.19, "climate": "cold",
        "places": [("Hadimba Temple", "culture"), ("Solang Valley", "adventure"),
                   ("Old Manali", "food"), ("Rohtang Pass", "adventure"),
                   ("Jogini Falls", "nature"), ("Mall Road", "shopping")],
        "dishes": ["Siddu", "Trout fish", "Thukpa"],
        "best_season": "March to June, December for snow",
        "tip": "Rohtang Pass needs a permit and is closed in winter.",
        "hotel_per_night": 2200, "food_per_day": 700, "local_travel_per_day": 800,
    },
    "hyderabad": {
        "lat": 17.38, "lon": 78.48, "climate": "hot",
        "places": [("Charminar", "history"), ("Golconda Fort", "history"),
                   ("Ramoji Film City", "adventure"), ("Hussain Sagar Lake", "nature"),
                   ("Chowmahalla Palace", "culture"), ("Paradise Biryani & Irani cafes", "food")],
        "dishes": ["Hyderabadi biryani", "Haleem", "Irani chai with Osmania biscuit"],
        "best_season": "October to February",
        "tip": "Use the metro to avoid heavy traffic in the city.",
        "hotel_per_night": 2200, "food_per_day": 700, "local_travel_per_day": 400,
    },
    "kerala": {
        "lat": 9.93, "lon": 76.27, "climate": "humid",
        "places": [("Alleppey Backwaters", "nature"), ("Munnar Tea Gardens", "nature"),
                   ("Fort Kochi", "history"), ("Athirappilly Falls", "adventure"),
                   ("Kovalam Beach", "beach"), ("Kerala Sadya lunch", "food")],
        "dishes": ["Appam with stew", "Karimeen pollichathu", "Sadya"],
        "best_season": "September to March",
        "tip": "Book a houseboat in Alleppey a few days in advance.",
        "hotel_per_night": 2800, "food_per_day": 800, "local_travel_per_day": 700,
    },
    "delhi": {
        "lat": 28.61, "lon": 77.21, "climate": "hot",
        "places": [("India Gate", "culture"), ("Red Fort", "history"),
                   ("Qutub Minar", "history"), ("Humayun's Tomb", "history"),
                   ("Lotus Temple", "culture"), ("Chandni Chowk food walk", "food")],
        "dishes": ["Chole bhature", "Paratha at Paranthe Wali Gali", "Daulat ki chaat"],
        "best_season": "October to March",
        "tip": "The metro is the fastest and cheapest way to move around.",
        "hotel_per_night": 2400, "food_per_day": 750, "local_travel_per_day": 450,
    },
}

STYLE_MULTIPLIER = {"budget": 0.6, "standard": 1.0, "luxury": 2.0}
INTERESTS = ["beach", "history", "culture", "adventure", "nature", "food", "shopping"]


def http_json(url, data=None, headers=None, timeout=15):
    """Small helper: send a request and return JSON (uses only built-in libraries)."""
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(url, data=body, headers=headers or {})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode())


# ---------- Base class ----------
class Agent:
    name = "Agent"

    def run(self, context):
        raise NotImplementedError("Each agent must implement run()")

    def log(self, context, message):
        context["log"].append(f"{self.name}: {message}")


# ---------- Agent 1: finds the destination info ----------
class DestinationAgent(Agent):
    name = "Destination Agent"

    def run(self, context):
        city = context["city"].lower().strip()
        if city not in CITY_DATA:
            context["error"] = f"No data for '{city}'. Try: {', '.join(CITY_DATA)}"
            return
        context["city"] = city
        context["info"] = CITY_DATA[city]
        self.log(context, f"found {len(context['info']['places'])} places in {city.title()}")


# ---------- Agent 2: builds a plan that matches your interests ----------
class ItineraryAgent(Agent):
    name = "Itinerary Agent"

    def run(self, context):
        interests = context["interests"]
        # Places matching your interests come first
        places = sorted(context["info"]["places"],
                        key=lambda p: p[1] not in interests)
        days = context["days"]
        plan = {day: [] for day in range(1, days + 1)}
        for i, (place, tag) in enumerate(places):
            plan[(i % days) + 1].append(f"{place} [{tag}]")
        context["itinerary"] = plan
        matched = sum(1 for _, tag in places if tag in interests)
        self.log(context, f"{days}-day plan, {matched} places match your interests")


# ---------- Agent 3: live weather (free API, no key needed) ----------
class WeatherAgent(Agent):
    name = "Weather Agent"

    def run(self, context):
        info = context["info"]
        days = min(context["days"], 7)
        url = ("https://api.open-meteo.com/v1/forecast"
               f"?latitude={info['lat']}&longitude={info['lon']}"
               "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
               f"&forecast_days={days}&timezone=auto")
        try:
            daily = http_json(url)["daily"]
            context["weather"] = [
                {"date": daily["time"][i],
                 "max": daily["temperature_2m_max"][i],
                 "min": daily["temperature_2m_min"][i],
                 "rain": daily["precipitation_probability_max"][i]}
                for i in range(len(daily["time"]))]
            self.log(context, f"got live forecast for {len(context['weather'])} days")
        except Exception:
            context["weather"] = None
            self.log(context, "live forecast unavailable (offline mode)")


# ---------- Agent 4: packing list from weather or climate ----------
class PackingAgent(Agent):
    name = "Packing Agent"

    def run(self, context):
        items = ["ID proof", "Phone charger", "Power bank", "Water bottle"]
        weather = context.get("weather")
        if weather:
            hottest = max(d["max"] for d in weather)
            coldest = min(d["min"] for d in weather)
            rainy = max(d["rain"] or 0 for d in weather) >= 50
        else:
            climate = context["info"]["climate"]
            hottest = 35 if climate == "hot" else 28
            coldest = 3 if climate == "cold" else 22
            rainy = climate == "humid"

        if hottest >= 30:
            items += ["Sunscreen", "Sunglasses", "Cotton clothes", "Cap"]
        if coldest <= 12:
            items += ["Jacket", "Woolen cap", "Gloves", "Thermals"]
        if rainy:
            items += ["Umbrella or raincoat", "Waterproof bag cover"]
        context["packing"] = items
        self.log(context, f"made a list of {len(items)} items")


# ---------- Agent 5: suggests local food ----------
class FoodAgent(Agent):
    name = "Food Agent"

    def run(self, context):
        context["dishes"] = context["info"]["dishes"]
        self.log(context, f"picked {len(context['dishes'])} must-try dishes")


# ---------- Agent 6: season and travel tips ----------
class TipsAgent(Agent):
    name = "Tips Agent"

    def run(self, context):
        context["best_season"] = context["info"]["best_season"]
        context["tip"] = context["info"]["tip"]
        self.log(context, "added season and local tip")


# ---------- Agent 7: cost and budget check ----------
class BudgetAgent(Agent):
    name = "Budget Agent"

    def run(self, context):
        info = context["info"]
        days, people = context["days"], context["people"]
        multiplier = STYLE_MULTIPLIER[context["style"]]

        nights = max(days - 1, 1)
        rooms = (people + 1) // 2                    # 2 people share a room
        hotel = int(info["hotel_per_night"] * multiplier * nights * rooms)
        food = info["food_per_day"] * days * people
        travel = info["local_travel_per_day"] * days
        total = hotel + food + travel

        context["cost"] = {"Hotel": hotel, "Food": food,
                           "Local travel": travel, "Total": total}
        context["per_person"] = total // people
        if total <= context["budget"]:
            context["budget_note"] = f"Within budget! You save Rs {context['budget'] - total}."
        else:
            context["budget_note"] = (f"Over budget by Rs {total - context['budget']}. "
                                      "Try the 'budget' style or fewer days.")
        self.log(context, f"total cost is Rs {total}")


# ---------- Agent 8: AI guide (needs an API key) ----------
class AIGuideAgent(Agent):
    name = "AI Guide Agent"

    def run(self, context):
        if not ANTHROPIC_API_KEY:
            context["ai_note"] = None
            self.log(context, "skipped (no API key set) - running offline")
            return

        plan_text = "; ".join(f"Day {d}: {', '.join(p)}" for d, p in context["itinerary"].items())
        weather = context.get("weather")
        weather_text = ("Forecast max temps: " + ", ".join(str(d["max"]) for d in weather)
                        if weather else "Forecast not available.")
        prompt = (f"I am planning a {context['days']}-day {context['style']} trip to "
                  f"{context['city'].title()} for {context['people']} people. "
                  f"Interests: {', '.join(context['interests']) or 'general sightseeing'}. "
                  f"Plan: {plan_text}. {weather_text} "
                  "Write a friendly 100-word trip intro, then one hidden-gem suggestion "
                  "and one safety tip. Keep it simple.")
        try:
            reply = http_json(
                "https://api.anthropic.com/v1/messages",
                data={"model": ANTHROPIC_MODEL, "max_tokens": 500,
                      "messages": [{"role": "user", "content": prompt}]},
                headers={"x-api-key": ANTHROPIC_API_KEY,
                         "anthropic-version": "2023-06-01",
                         "content-type": "application/json"})
            context["ai_note"] = "".join(b.get("text", "") for b in reply["content"])
            self.log(context, "wrote a personalised intro with AI")
        except urllib.error.HTTPError as e:
            context["ai_note"] = None
            self.log(context, f"AI call failed (HTTP {e.code}) - check your key/model")
        except Exception:
            context["ai_note"] = None
            self.log(context, "AI call failed (network issue)")


# ---------- Orchestrator ----------
class Planner:
    def __init__(self):
        self.agents = [DestinationAgent(), ItineraryAgent(), WeatherAgent(),
                       PackingAgent(), FoodAgent(), TipsAgent(),
                       BudgetAgent(), AIGuideAgent()]

    def plan_trip(self, city, days, people, budget, style, interests):
        context = {"city": city, "days": days, "people": people, "budget": budget,
                   "style": style, "interests": interests, "log": []}
        for agent in self.agents:
            agent.run(context)
            if "error" in context:
                break
        return context


# ---------- Report ----------
def build_report(c):
    lines = [f"=== {c['city'].upper()} TRIP PLAN "
             f"({c['days']} days, {c['people']} people, {c['style']}) ===", ""]
    if c.get("ai_note"):
        lines += ["--- AI Guide ---", c["ai_note"].strip(), ""]

    for day, places in c["itinerary"].items():
        lines.append(f"Day {day}: {', '.join(places) if places else 'Free day / rest'}")

    if c.get("weather"):
        lines += ["", "--- Live weather forecast ---"]
        for d in c["weather"]:
            lines.append(f"{d['date']}: {d['min']}-{d['max']} C, rain chance {d['rain']}%")

    lines += ["", "Packing list : " + ", ".join(c["packing"]),
              "Must-try food: " + ", ".join(c["dishes"]),
              "Best season  : " + c["best_season"],
              "Local tip    : " + c["tip"], "", "--- Cost estimate (Rs) ---"]
    for item, amount in c["cost"].items():
        lines.append(f"{item:<13}: {amount}")
    lines += [f"Per person   : {c['per_person']}", "", c["budget_note"]]
    return "\n".join(lines)


def save_report(text, city):
    filename = f"trip_plan_{city}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
    return filename


# ---------- Safe input helpers ----------
def ask_int(prompt, minimum=1):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum:
                return value
            print(f"  Please enter a number {minimum} or more.")
        except ValueError:
            print("  Please enter a valid number.")


def ask_choice(prompt, options):
    while True:
        value = input(prompt).lower().strip()
        if value in options:
            return value
        print(f"  Choose one of: {', '.join(options)}")


def ask_interests():
    while True:
        raw = input(f"Interests, comma separated ({', '.join(INTERESTS)}) or press Enter to skip: ")
        chosen = [x.strip().lower() for x in raw.split(",") if x.strip()]
        if all(x in INTERESTS for x in chosen):
            return chosen
        print("  Use only the listed interests.")


if __name__ == "__main__":
    print("Multi-Agent Travel Planner")
    city = ask_choice(f"Destination ({', '.join(CITY_DATA)}): ", CITY_DATA)
    days = ask_int("Number of days: ")
    people = ask_int("Number of people: ")
    budget = ask_int("Total budget (Rs): ")
    style = ask_choice("Style (budget/standard/luxury): ", STYLE_MULTIPLIER)
    interests = ask_interests()

    result = Planner().plan_trip(city, days, people, budget, style, interests)

    if "error" in result:
        print(result["error"])
    else:
        print("\n=== AGENT LOG ===")
        for line in result["log"]:
            print(" -", line)
        print()
        report = build_report(result)
        print(report)
        print(f"\nPlan saved to {save_report(report, city)}")
