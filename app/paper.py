import json
from pathlib import Path
from datetime import date

STATE = Path("paper_state.json")

class PaperPortfolio:
    def __init__(self, starting_eur):
        self.starting_eur = starting_eur
        self.state = self._load(starting_eur)

    def _load(self, starting):
        if STATE.exists():
            try:
                return json.loads(STATE.read_text())
            except Exception:
                pass
        return {"eur": starting, "asset": 0.0, "cost_eur": 0.0,
                "day": str(date.today()), "day_start_value": starting,
                "paused": False, "last_action": "Nessuna operazione"}

    def save(self):
        STATE.write_text(json.dumps(self.state, indent=2))

    def reset_day_if_needed(self, price):
        today = str(date.today())
        if self.state.get("day") != today:
            self.state["day"] = today
            self.state["day_start_value"] = self.value(price)
            self.save()

    def value(self, price):
        return float(self.state["eur"]) + float(self.state["asset"]) * price

    def buy(self, eur, price, max_position):
        if self.state["paused"]:
            return "Trading in pausa."
        current_value = self.state["asset"] * price
        amount = min(eur, self.state["eur"], max(0, max_position - current_value))
        if amount < 1:
            return "Acquisto saltato: fondi o limite posizione insufficienti."
        qty = amount / price
        self.state["eur"] -= amount
        self.state["asset"] += qty
        self.state["cost_eur"] += amount
        self.state["last_action"] = f"BUY simulato: {amount:.2f} EUR"
        self.save()
        return self.state["last_action"]

    def sell_all(self, price):
        if self.state["paused"]:
            return "Trading in pausa."
        qty = self.state["asset"]
        if qty <= 0:
            return "Nessuna posizione da vendere."
        amount = qty * price
        self.state["eur"] += amount
        self.state["asset"] = 0.0
        self.state["cost_eur"] = 0.0
        self.state["last_action"] = f"SELL simulato: {amount:.2f} EUR"
        self.save()
        return self.state["last_action"]
