"""Shared helpers for the kit idea modules (g01.py ... g10.py)."""


def F(time, date, weather, today, upcoming, week, energy):
    """Frame data. The code fills the frame, not the LLM."""
    return {"time": time, "date": date, "weather": weather, "today": today, "next": upcoming, "week": week, "energy": f"Energy {energy}"}


RUN = lambda time, energy=62: F(time, "Friday, 20 November", "6°, overcast, dry from 15:00", "Today: 8 km easy", "Best between 15:00 and 17:00", "Week 18 / 25 km", energy)
BIKE = lambda time, energy=55: F(time, "Saturday, 6 June", "19°, sunny, wind from the west", "Today: 3 h endurance", "Start 10:00", "Week 5.5 / 9 h", energy)
TRI = lambda time, energy=48: F(time, "Tuesday, 18 August", "24°, sunny, dry", "Today: swim 2.5 km", "18:30 at the pool", "Week 3.2 / 11 h", energy)
