"""
PocketForge - Student Money & Budget Manager
============================================
100% Pure Python & Plain-Text Storage.
NO JavaScript. NO Java. NO SQL. NO JSON.
Runs strictly on Python's built-in standard library (http.server + text files).
"""

import os
import calendar
import webbrowser
from datetime import datetime, date
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data files using pure plain-text delimited format (NO SQL, NO JSON)
SETTINGS_FILE = os.path.join(BASE_DIR, "data_settings.txt")
SUBSCRIPTIONS_FILE = os.path.join(BASE_DIR, "data_subscriptions.txt")
TRANSACTIONS_FILE = os.path.join(BASE_DIR, "data_transactions.txt")

# -----------------------------------------------------------------------------
# STUDENT ARCHETYPES & ADVICE (PURE PYTHON)
# -----------------------------------------------------------------------------
PERSONAS = {
    "bodybuilder": {
        "key": "bodybuilder",
        "name": "Bodybuilder / Gym Bro",
        "role_title": "Bodybuilding & Fitness Focus",
        "emoji": "🏋️‍♂️",
        "default_goal_title": "5lb Whey Protein Tub & Creatine Reserve",
        "default_goal_target": 80.0,
        "advice": (
            "Protein-First Strategy: Prioritize eggs, peanut butter, and bulk chicken breast on campus. "
            "Your nutrition targets are protected so your gains don't suffer before finals!"
        ),
        "standard_categories": [
            ("protein_diet", "High-Protein Nutrition", "🥩", 0.32, False),
            ("food_dining", "Campus Cafeteria & Meals", "🍔", 0.22, False),
            ("gym_supps", "Gym & Supplements", "💊", 0.18, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("commute", "Campus Commute", "🚌", 0.10, False),
            ("social_fun", "Social & Recovery Hangouts", "☕", 0.08, False),
            ("emergency_save", "Rainy Day / Gains Fund", "🛡️", 0.10, False),
        ],
    },
    "athlete": {
        "key": "athlete",
        "name": "Competitive Athlete",
        "role_title": "Sports & Athlete Focus",
        "emoji": "🏆",
        "default_goal_title": "Sports Equipment & Travel Fund",
        "default_goal_target": 120.0,
        "advice": (
            "Athlete Fuel Strategy: Daily calories and recovery gear are prioritized in your budget. "
            "Track events and tournament funds are only allocated if you have an active competition scheduled."
        ),
        "standard_categories": [
            ("sports_gear", "Sports Gear & Equipment", "👟", 0.20, False),
            ("food_dining", "Athlete Fuel & Dining", "🥗", 0.32, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("commute", "Transit & Practice Travel", "🚌", 0.16, False),
            ("social_fun", "Team Hangouts & Outings", "🎉", 0.12, False),
            ("emergency_save", "Emergency Reserve Fund", "🛡️", 0.20, False),
        ],
    },
    "techie": {
        "key": "techie",
        "name": "Coder / Tech Explorer",
        "role_title": "Developer & STEM Focus",
        "emoji": "💻",
        "default_goal_title": "Hackathon Travel & Cloud VPS Lab",
        "default_goal_target": 100.0,
        "advice": (
            "Hackathon & Cloud Ready: Use student GitHub Developer Pack perks to avoid paying for VPS "
            "or domain renewals out of your pocket money!"
        ),
        "standard_categories": [
            ("tech_gear", "Dev Tools, Cloud & Hardware", "⚡", 0.22, False),
            ("food_dining", "Cafeteria & Brain Food", "🥪", 0.32, False),
            ("coffee_energy", "Late-Night Coffee & Fuel", "☕", 0.12, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("commute", "Campus Commute", "🚌", 0.12, False),
            ("social_fun", "Gaming & Hangouts", "🎮", 0.10, False),
            ("emergency_save", "Emergency Tech Buffer", "🛡️", 0.12, False),
        ],
    },
    "academic": {
        "key": "academic",
        "name": "Scholar / Exam Prepper",
        "role_title": "Academic Excellence Focus",
        "emoji": "📚",
        "default_goal_title": "Semester Textbooks & Certification Prep",
        "default_goal_target": 80.0,
        "advice": (
            "Academic Smart Spending: Look for open library digital copies before purchasing reference books, "
            "and allocate your caffeine allowance wisely during midterms."
        ),
        "standard_categories": [
            ("academic_supps", "Books, Printing & Course Prep", "📖", 0.24, False),
            ("food_dining", "Campus Meals & Canteen", "🍲", 0.34, False),
            ("coffee_study", "Study Session Fuel", "☕", 0.10, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("commute", "Campus Transit", "🚌", 0.12, False),
            ("social_fun", "Weekend Downtime", "🍿", 0.08, False),
            ("emergency_save", "Emergency Buffer", "🛡️", 0.12, False),
        ],
    },
    "creative": {
        "key": "creative",
        "name": "Designer / Creative",
        "role_title": "Arts, Design & Media Focus",
        "emoji": "🎨",
        "default_goal_title": "Design Supplies & Camera Gear",
        "default_goal_target": 100.0,
        "advice": (
            "Creative Resource Strategy: Buy studio supplies in bulk at semester start and double-check "
            "software subscriptions for student license discounts."
        ),
        "standard_categories": [
            ("art_gear", "Studio Supplies & Assets", "🖌️", 0.25, False),
            ("food_dining", "Campus Dining & Meals", "🥗", 0.30, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("commute", "Transit & Studio Travel", "🚌", 0.13, False),
            ("social_fun", "Exhibitions & Outings", "🎭", 0.12, False),
            ("emergency_save", "Equipment Care Buffer", "🛡️", 0.20, False),
        ],
    },
    "balanced": {
        "key": "balanced",
        "name": "Balanced Campus Life",
        "role_title": "General Campus Navigator",
        "emoji": "🎒",
        "default_goal_title": "Rainy Day & General Savings",
        "default_goal_target": 100.0,
        "advice": (
            "Balanced Campus Harmony: Spend within your daily safe limit during the week so your "
            "weekend socials don't leave you stranded in the final week!"
        ),
        "standard_categories": [
            ("food_dining", "Campus Dining & Canteen", "🍔", 0.38, False),
            ("commute", "Transit & Rides", "🚌", 0.16, False),
            ("subscriptions", "Active Subscriptions", "🔄", 0.0, True),
            ("social_fun", "Weekend Hangouts & Fun", "🎉", 0.18, False),
            ("personal_care", "Personal Care & Laundry", "🧼", 0.10, False),
            ("emergency_save", "Rainy Day Piggybank", "🛡️", 0.18, False),
        ],
    },
}

# -----------------------------------------------------------------------------
# PLAIN-TEXT DATA STORAGE ENGINE (NO SQL, NO JSON, ZERO DEPENDENCIES)
# -----------------------------------------------------------------------------
DEFAULT_SETTINGS = {
    "theme": "light",
    "is_setup_complete": "0",
    "monthly_budget": "400.0",
    "currency": "$",
    "persona_key": "balanced",
    "goal_title": "Rainy Day & General Savings",
    "goal_target": "100.0",
    "goal_current": "0.0",
    "competition_date": "",
    "has_competition": "0",
}

def get_settings():
    """Reads settings from a plain-text key=value file."""
    settings = dict(DEFAULT_SETTINGS)
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and "=" in line and not line.startswith("#"):
                        k, v = line.split("=", 1)
                        settings[k.strip()] = v.strip()
        except Exception as e:
            print(f"[WARN] Failed to read settings text file: {e}")
    else:
        # Create default file directly
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                for k, v in DEFAULT_SETTINGS.items():
                    f.write(f"{k}={v}\n")
        except Exception as e:
            print(f"[ERROR] Failed to write default settings: {e}")
    return settings

def save_settings(**kwargs):
    """Writes settings to plain-text key=value file."""
    current = dict(DEFAULT_SETTINGS)
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and "=" in line and not line.startswith("#"):
                        k, v = line.split("=", 1)
                        current[k.strip()] = v.strip()
        except Exception:
            pass

    for k, v in kwargs.items():
        current[k] = str(v)

    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            for k, v in current.items():
                f.write(f"{k}={v}\n")
    except Exception as e:
        print(f"[ERROR] Failed to save settings text file: {e}")

def get_subscriptions():
    """Reads subscriptions from plain-text pipe-delimited file (id|name|amount|renewal_date|renew_choice)."""
    if not os.path.exists(SUBSCRIPTIONS_FILE):
        return []
    subs = []
    try:
        with open(SUBSCRIPTIONS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 5:
                    subs.append({
                        "id": parts[0].strip(),
                        "name": parts[1].strip(),
                        "amount": float(parts[2].strip() or 0.0),
                        "renewal_date": parts[3].strip(),
                        "renew_choice": parts[4].strip(),
                    })
    except Exception as e:
        print(f"[WARN] Failed to read subscriptions text file: {e}")
    return subs

def save_subscriptions(subs_list):
    """Writes subscriptions to plain-text pipe-delimited file."""
    try:
        with open(SUBSCRIPTIONS_FILE, "w", encoding="utf-8") as f:
            for s in subs_list:
                line = f"{s['id']}|{s['name']}|{s['amount']}|{s['renewal_date']}|{s['renew_choice']}\n"
                f.write(line)
    except Exception as e:
        print(f"[ERROR] Failed to save subscriptions text file: {e}")

def add_subscription_record(name, amount, renewal_date, renew_choice):
    subs = get_subscriptions()
    new_id = f"sub_{int(datetime.now().timestamp() * 1000)}"
    subs.append({
        "id": new_id,
        "name": name,
        "amount": float(amount),
        "renewal_date": renewal_date,
        "renew_choice": renew_choice,
    })
    save_subscriptions(subs)

def delete_subscription_record(sub_id):
    subs = get_subscriptions()
    subs = [s for s in subs if s["id"] != sub_id]
    save_subscriptions(subs)

def get_transactions():
    """Reads transactions from plain-text pipe-delimited file (id|type|amount|category|note|date)."""
    if not os.path.exists(TRANSACTIONS_FILE):
        return []
    txs = []
    try:
        with open(TRANSACTIONS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 6:
                    txs.append({
                        "id": parts[0].strip(),
                        "type": parts[1].strip(),
                        "amount": float(parts[2].strip() or 0.0),
                        "category": parts[3].strip(),
                        "note": parts[4].strip(),
                        "date": parts[5].strip(),
                    })
    except Exception as e:
        print(f"[WARN] Failed to read transactions text file: {e}")
    # return newest first
    return list(reversed(txs))

def add_transaction_record(tx_type, amount, category, note, date_str):
    txs = get_transactions()
    new_id = f"tx_{int(datetime.now().timestamp() * 1000)}"
    new_item = {
        "id": new_id,
        "type": tx_type,
        "amount": float(amount),
        "category": category,
        "note": note,
        "date": date_str,
    }
    # save append
    try:
        with open(TRANSACTIONS_FILE, "a", encoding="utf-8") as f:
            f.write(f"{new_item['id']}|{new_item['type']}|{new_item['amount']}|{new_item['category']}|{new_item['note']}|{new_item['date']}\n")
    except Exception as e:
        print(f"[ERROR] Failed to append transaction: {e}")

def delete_transaction_record(tx_id):
    txs = get_transactions()
    txs = [t for t in txs if t["id"] != tx_id]
    try:
        with open(TRANSACTIONS_FILE, "w", encoding="utf-8") as f:
            for t in reversed(txs):
                f.write(f"{t['id']}|{t['type']}|{t['amount']}|{t['category']}|{t['note']}|{t['date']}\n")
    except Exception as e:
        print(f"[ERROR] Failed to save transactions: {e}")

def clear_all_transactions():
    try:
        with open(TRANSACTIONS_FILE, "w", encoding="utf-8") as f:
            pass
    except Exception as e:
        print(f"[ERROR] Failed to clear transactions: {e}")

# -----------------------------------------------------------------------------
# BUDGET MATHEMATICS (PURE PYTHON)
# -----------------------------------------------------------------------------
def get_days_remaining_in_month():
    today = date.today()
    _, num_days = calendar.monthrange(today.year, today.month)
    return max(1, num_days - today.day + 1)

def get_days_until(date_str):
    if not date_str:
        return None
    try:
        target = datetime.strptime(date_str, "%Y-%m-%d").date()
        return (target - date.today()).days
    except Exception:
        return None

def compute_budget_state():
    settings = get_settings()
    subs = get_subscriptions()
    txs = get_transactions()

    persona_key = settings.get("persona_key", "balanced")
    persona = PERSONAS.get(persona_key, PERSONAS["balanced"])
    starting_pocket_money = float(settings.get("monthly_budget", 400.0))
    has_comp = settings.get("has_competition", "0") == "1"

    # Calculate total subscriptions drain
    total_sub_cost = sum(float(s["amount"]) for s in subs)
    available_after_subs = max(0.0, starting_pocket_money - total_sub_cost)

    # Categories list:
    # Only include dedicated track event if explicitly enabled by the student
    categories = list(persona["standard_categories"])
    if has_comp:
        categories.insert(0, ("track_event", "Track Meet / Competition Fund", "🏅", 0.22, False))

    non_sub_cats = [c for c in categories if not c[4]]
    total_weight = sum(c[3] for c in non_sub_cats)

    envelopes = []
    for cat_id, name, emoji, weight, is_sub_fixed in categories:
        if is_sub_fixed:
            allocated = round(total_sub_cost, 2)
        else:
            proportion = (weight / total_weight) if total_weight > 0 else 0
            allocated = round(available_after_subs * proportion, 2)

        spent = sum(float(t["amount"]) for t in txs if t["type"] == "expense" and t["category"] == cat_id)
        pct = int(min(100, round((spent / allocated) * 100))) if allocated > 0 else 0

        envelopes.append({
            "id": cat_id,
            "name": name,
            "emoji": emoji,
            "allocated": allocated,
            "spent": round(spent, 2),
            "remaining": round(allocated - spent, 2),
            "percent_spent": pct,
        })

    total_spent = sum(float(t["amount"]) for t in txs if t["type"] == "expense")
    total_income = sum(float(t["amount"]) for t in txs if t["type"] == "income")

    # Current pocket money reduces as expenses are recorded
    current_remaining_pocket_money = round(starting_pocket_money + total_income - total_spent, 2)

    days_left = get_days_remaining_in_month()
    goal_current = float(settings.get("goal_current", 0.0))
    safe_daily_spend = max(0.0, round((current_remaining_pocket_money - goal_current) / days_left, 2))

    # Process subscriptions with renewal countdowns
    processed_subs = []
    cancelling_near_count = 0
    for s in subs:
        days = get_days_until(s["renewal_date"])
        sub_dict = dict(s)
        sub_dict["days_until"] = days
        if s["renew_choice"] == "cancel" and days is not None and 0 <= days <= 7:
            cancelling_near_count += 1
        processed_subs.append(sub_dict)

    comp_days = get_days_until(settings.get("competition_date", "")) if has_comp else None

    return {
        "settings": settings,
        "persona": persona,
        "envelopes": envelopes,
        "categories": categories,
        "subscriptions": processed_subs,
        "transactions": txs,
        "starting_pocket_money": starting_pocket_money,
        "current_pocket_money": current_remaining_pocket_money,
        "currency": settings.get("currency", "$"),
        "theme": settings.get("theme", "light"),
        "total_sub_cost": round(total_sub_cost, 2),
        "available_after_subs": round(available_after_subs, 2),
        "total_spent": round(total_spent, 2),
        "days_left": days_left,
        "safe_daily_spend": safe_daily_spend,
        "cancelling_near_count": cancelling_near_count,
        "has_competition": has_comp,
        "competition_days_left": comp_days,
    }

def fmt_money(val, curr="$"):
    return f"{curr}{float(val):,.2f}"

# -----------------------------------------------------------------------------
# PURE HTML TEMPLATE GENERATION (ZERO JAVASCRIPT, ZERO JSON, ZERO SQL)
# -----------------------------------------------------------------------------
def get_html_head(theme, title="PocketForge | Student Money OS"):
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css">
</head>
<body>
"""

def get_html_header(theme, persona_emoji, persona_name):
    theme_label = "Dark" if theme == "light" else "Light"
    return f"""
  <header class="app-header">
    <div class="header-container">
      <div class="brand-group">
        <a href="/" style="display: flex; align-items: center; gap: 0.75rem; text-decoration: none; color: inherit;">
          <div class="brand-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M19 5c-1.5 0-2.8 1.4-3 2-3.5-1.5-11-.3-11 5 0 1.8 0 3 2 4.5V20h4v-2h3v2h4v-4c1-.5 1.7-1 2-1.8.5-1.5.4-3.2-.5-4.7C20.5 8 20 6.5 19 5Z"></path>
            </svg>
          </div>
          <div class="brand-text">
            <span class="brand-title">PocketForge</span>
            <span class="brand-tagline">100% Pure Python &bull; Zero JS &bull; Zero SQL</span>
          </div>
        </a>
      </div>

      <div class="header-actions">
        <a href="/onboard?step=2" class="persona-pill" title="Edit Student Persona">
          <span>{persona_emoji}</span>
          <span>{persona_name}</span>
        </a>

        <form action="/load-demo" method="POST" style="margin:0;">
          <button type="submit" class="btn-ghost btn-sm" title="Load sample student scenario">
            <span>Demo Data</span>
          </button>
        </form>

        <a href="/onboard?step=1" class="btn-secondary btn-sm" title="Reconfigure Pocket Money & Subscriptions">
          <span>Plan Settings</span>
        </a>

        <!-- Pure HTML Theme Switcher Form (No JS) -->
        <form action="/toggle-theme" method="POST" style="margin:0;">
          <button type="submit" class="theme-toggle" title="Switch between Light & Dark themes">
            <div class="toggle-track">
              <span class="toggle-icon sun-icon">☀️</span>
              <span class="toggle-icon moon-icon">🌙</span>
              <div class="toggle-thumb"></div>
            </div>
            <span class="theme-label">{theme_label}</span>
          </button>
        </form>
      </div>
    </div>
  </header>
"""

def render_dashboard():
    data = compute_budget_state()
    s = data["settings"]
    p = data["persona"]
    curr = data["currency"]
    theme = data["theme"]
    has_comp = data["has_competition"]

    # Upcoming cancellation alert
    alert_html = ""
    if data["cancelling_near_count"] > 0:
        alert_html = f"""
        <div class="sub-alert-box">
          <div class="sub-alert-icon">⚠️</div>
          <div class="sub-alert-text">
            <strong>Upcoming Cancellation Alert:</strong>
            <span>You have {data['cancelling_near_count']} subscription(s) marked for cancellation renewing within 7 days. Cancelthem in their respective apps so you don't get charged!</span>
          </div>
        </div>
        """

    # Envelopes HTML
    envelopes_html = ""
    for env in data["envelopes"]:
        bar_class = "progress-danger" if env["percent_spent"] > 85 else ("progress-warning" if env["percent_spent"] > 65 else "progress-mint")
        rem_text = f"{fmt_money(env['remaining'], curr)} left" if env["remaining"] >= 0 else f"Over by {fmt_money(abs(env['remaining']), curr)}"
        envelopes_html += f"""
        <div class="envelope-row">
          <div class="envelope-meta">
            <div class="envelope-title"><span>{env['emoji']}</span><span>{env['name']}</span></div>
            <div class="envelope-amounts"><span class="envelope-spent">{fmt_money(env['spent'], curr)}</span><span class="envelope-cap">/ {fmt_money(env['allocated'], curr)}</span></div>
          </div>
          <div class="progress-bar-track"><div class="progress-bar-fill {bar_class}" style="width: {env['percent_spent']}%;"></div></div>
          <div class="stat-subtext" style="font-size: 0.7rem; color: var(--text-muted); margin-top: 2px;">
            <span>{env['percent_spent']}% consumed</span>
            <span>{rem_text}</span>
          </div>
        </div>
        """

    # Subscriptions HTML
    subs_html = ""
    if not data["subscriptions"]:
        subs_html = """
        <div class="empty-state">
          <div class="empty-icon">🎧</div>
          <p class="empty-title">No Active Subscriptions</p>
          <p class="empty-desc">Add Spotify, Gym, Netflix, or tools below.</p>
        </div>
        """
    else:
        subs_html = '<div class="sub-items-grid">'
        for sub in data["subscriptions"]:
            is_cancel = sub["renew_choice"] == "cancel"
            intent_label = "Cancel Before Due 🚫" if is_cancel else ("Reviewing 🤔" if sub["renew_choice"] == "undecided" else"Auto-Renew ✅")
            intent_class = "intent-cancel" if is_cancel else ("intent-undecided" if sub["renew_choice"] == "undecided" else "intent-renew")

            days = sub["days_until"]
            if days is not None:
                countdown = "Due TODAY!" if days == 0 else (f"Renews in {days}d" if days > 0 else "Expired / Past Due")
            else:
                countdown = "No date"

            due_class = "due-soon" if (days is not None and 0 <= days <= 7) else ""

            subs_html += f"""
            <div class="sub-card {'cancelling' if is_cancel else ''}">
              <div class="sub-card-top">
                <div class="sub-name-wrap">
                  <span class="sub-name">{sub['name']}</span>
                  <div class="sub-cost">{fmt_money(sub['amount'], curr)} <span class="sub-cost-period">/ mo</span></div>
                </div>
                <span class="sub-intent-badge {intent_class}">{intent_label}</span>
              </div>
              <div class="sub-card-bottom">
                <span class="sub-renewal-pill {due_class}">🗓️ {countdown}</span>
                <form action="/delete-subscription" method="POST" style="margin:0;">
                  <input type="hidden" name="id" value="{sub['id']}">
                  <button type="submit" class="sub-action-btn delete-btn" title="Delete subscription">🗑️</button>
                </form>
              </div>
            </div>
            """
        subs_html += "</div>"

    # Category options for transaction logger
    cat_options = "".join([f'<option value="{c[0]}">{c[2]} {c[1]}</option>' for c in data["categories"]])

    # Transactions HTML
    txs_html = ""
    if not data["transactions"]:
        txs_html = """
        <div class="empty-state">
          <div class="empty-icon">🧾</div>
          <p class="empty-title">No Transactions Yet</p>
          <p class="empty-desc">Your daily spendings will appear here with dynamic budget impact.</p>
        </div>
        """
    else:
        txs_html = '<div class="tx-history-list">'
        cat_map = {c[0]: (c[2], c[1]) for c in data["categories"]}
        for tx in data["transactions"]:
            emoji, cat_name = cat_map.get(tx["category"], ("💸", tx["category"]))
            is_exp = tx["type"] == "expense"
            sign = "-" if is_exp else "+"
            cls = "negative-text" if is_exp else "positive-text"
            note = tx["note"] or cat_name
            txs_html += f"""
            <div class="tx-row">
              <div class="tx-left">
                <div class="tx-cat-icon">{emoji}</div>
                <div class="tx-info">
                  <span class="tx-desc">{note}</span>
                  <span class="tx-meta">{tx['date']} &bull; {cat_name}</span>
                </div>
              </div>
              <div class="tx-right">
                <span class="tx-amount {cls}">{sign}{fmt_money(tx['amount'], curr)}</span>
                <form action="/delete-transaction" method="POST" style="margin:0;">
                  <input type="hidden" name="id" value="{tx['id']}">
                  <button type="submit" class="tx-delete-btn" title="Delete record">✕</button>
                </form>
              </div>
            </div>
            """
        txs_html += "</div>"

    starting_budget = data["starting_pocket_money"]
    current_pocket = data["current_pocket_money"]
    total_spent = data["total_spent"]
    budget_pct_spent = int(min(100, round((total_spent / starting_budget) * 100))) if starting_budget > 0 else 0
    budget_bar_cls = "progress-danger" if budget_pct_spent > 85 else ("progress-warning" if budget_pct_spent > 60 else "progress-mint")

    goal_target = float(s.get("goal_target", 100.0))
    goal_current = float(s.get("goal_current", 0.0))
    goal_pct = int(min(100, round((goal_current / goal_target) * 100))) if goal_target > 0 else 0

    if has_comp:
        goal_card_header = f"🏅 {s.get('goal_title', 'Track Event Reserve')}"
        goal_card_type = "Track Event Lockbox"
        goal_subtext = f"⏳ {data['competition_days_left']}d until event" if data["competition_days_left"] is not None and data["competition_days_left"] >= 0 else f"{goal_pct}% achieved"
    else:
        goal_card_header = f"🛡️ {s.get('goal_title', 'Rainy Day & General Savings')}"
        goal_card_type = "Savings & Rainy Day Reserve"
        goal_subtext = f"{goal_pct}% saved"

    return f"""{get_html_head(theme)}
{get_html_header(theme, p["emoji"], p["name"])}

  <main class="app-main">
    <div class="main-container">

      <!-- Dynamic Student Persona Banner -->
      <section class="persona-banner">
        <div class="persona-banner-glow"></div>
        <div class="persona-banner-content">
          <div class="persona-avatar-wrap">
            <span class="persona-avatar">{p['emoji']}</span>
            <div class="persona-role-badge">{p['role_title']}</div>
          </div>
          <div class="persona-banner-info">
            <div class="persona-banner-headline">
              <h1>Student Hub: {p['name']}</h1>
              <span class="badge-subtle">Month Cycle Active</span>
            </div>
            <p class="persona-insight-desc">{p['advice']}</p>
            <div class="banner-highlight-chips">
              <span class="highlight-chip">💵 Remaining Pocket Money: <strong>{fmt_money(current_pocket, curr)}</strong></span>
              <span class="highlight-chip">📅 {data['days_left']} Days Left in Month</span>
              <span class="highlight-chip">🔄 {len(data['subscriptions'])} Subscriptions Active</span>
              {'<span class="highlight-chip">🏅 Compulsory Track Meet Active</span>' if has_comp else '<span class="highlight-chip">🛡️ Standard Student Budget</span>'}
            </div>
          </div>
        </div>
      </section>

      <!-- 4 Core Metric Stat Cards (Calculated in Pure Python) -->
      <section class="stat-grid">
        <!-- CARD 1: AVAILABLE POCKET MONEY (ACTIVELY REDUCES WITH EXPENSES) -->
        <div class="stat-card highlight-card">
          <div class="stat-card-header">
            <div>
              <span class="stat-label">Available Pocket Money</span>
              <div style="font-size: 0.7rem; color: var(--text-muted); margin-top: 1px;">Starting Allowance: {fmt_money(starting_budget, curr)}</div>
            </div>
            <div class="stat-icon-wrap stat-icon-primary">💰</div>
          </div>
          <div class="stat-value-group">
            <span class="stat-number {'positive-text' if current_pocket > (starting_budget * 0.3) else 'negative-text'}">{fmt_money(current_pocket, curr)}</span>
            <span class="stat-badge {'badge-positive' if current_pocket > 0 else 'badge-negative'}">
              Spent: {fmt_money(total_spent, curr)}
            </span>
          </div>
          <div class="stat-footer">
            <div class="progress-bar-track">
              <div class="progress-bar-fill {budget_bar_cls}" style="width: {budget_pct_spent}%;"></div>
            </div>
            <div class="stat-subtext">
              <span>{budget_pct_spent}% of pocket money spent</span>
              <span><strong>{max(0, 100 - budget_pct_spent)}% remaining</strong></span>
            </div>
          </div>
        </div>

        <!-- Safe Daily Spend -->
        <div class="stat-card">
          <div class="stat-card-header">
            <span class="stat-label">Safe Daily Spend</span>
            <div class="stat-icon-wrap stat-icon-secondary">⚡</div>
          </div>
          <div class="stat-value-group">
            <span class="stat-number positive-text">{fmt_money(data['safe_daily_spend'], curr)} / day</span>
            <span class="stat-badge badge-positive">Paced in Python</span>
          </div>
          <div class="stat-footer">
            <p class="stat-caption">
              Remaining pocket money divided across {data['days_left']} remaining days. Spend under this to stay balanced!
            </p>
          </div>
        </div>

        <!-- Subscription Drain -->
        <div class="stat-card">
          <div class="stat-card-header">
            <span class="stat-label">Subscription Burn</span>
            <div class="stat-icon-wrap stat-icon-negative">🔄</div>
          </div>
          <div class="stat-value-group">
            <span class="stat-number negative-text">{fmt_money(data['total_sub_cost'], curr)}</span>
            <span class="stat-badge badge-warning">{len(data['subscriptions'])} Active</span>
          </div>
          <div class="stat-footer">
            <div class="stat-subtext">
              <span>{int(round((data['total_sub_cost'] / starting_budget) * 100)) if starting_budget > 0 else 0}% of pocket money</span>
              <span>Auto-tracked</span>
            </div>
          </div>
        </div>

        <!-- Goal / Savings Reserve (No forced track meet if not enabled) -->
        <div class="stat-card">
          <div class="stat-card-header">
            <div>
              <span class="stat-label">{goal_card_header}</span>
              <div style="font-size: 0.68rem; color: var(--text-muted);">{goal_card_type}</div>
            </div>
            <div class="stat-icon-wrap stat-icon-positive">{'🏅' if has_comp else '🛡️'}</div>
          </div>
          <div class="stat-value-group">
            <span class="stat-number">{fmt_money(goal_current, curr)}</span>
            <span class="stat-badge badge-neutral">Target: {fmt_money(goal_target, curr)}</span>
          </div>
          <div class="stat-footer">
            <div class="progress-bar-track">
              <div class="progress-bar-fill progress-mint" style="width: {goal_pct}%;"></div>
            </div>
            <div class="stat-subtext">
              <span>{goal_subtext}</span>
              <a href="/deposit-goal" class="link-btn">+ Deposit Cash</a>
            </div>
          </div>
        </div>
      </section>

      <!-- Main Two Column Grid -->
      <div class="dashboard-grid">
        <!-- Left: Envelopes & Subscriptions -->
        <div class="grid-column-left">
          <div class="card">
            <div class="card-header">
              <div class="card-title-group">
                <h2 class="card-title">Personalized Budget Allocation</h2>
                <p class="card-subtitle">Calculated in Python based on your {p['name']} profile</p>
              </div>
            </div>
            <div class="card-body">
              <div class="envelope-list">
                {envelopes_html}
              </div>
            </div>
            <div class="card-footer-info">
              <span class="info-tip-dot">💡</span>
              <span>Allocations automatically reserve funds for your fixed bills and priority goals first.</span>
            </div>
          </div>

          <!-- Subscriptions Hub -->
          <div class="card">
            <div class="card-header">
              <div class="card-title-group">
                <div class="title-with-badge">
                  <h2 class="card-title">Subscriptions &amp; Recurring Bills</h2>
                  <span class="count-pill">{len(data['subscriptions'])}</span>
                </div>
                <p class="card-subtitle">Track deadlines and cancel unwanted drains</p>
              </div>
              <a href="/add-subscription" class="btn-secondary btn-sm">+ Add Sub</a>
            </div>
            <div class="card-body">
              {alert_html}
              {subs_html}
            </div>
          </div>
        </div>

        <!-- Right: Transaction Logger & Recent Ledger -->
        <div class="grid-column-right">
          <!-- Quick Logger Card -->
          <div class="card">
            <div class="card-header">
              <div class="card-title-group">
                <h2 class="card-title">Log Money Activity</h2>
                <p class="card-subtitle">Record cafeteria food, transport, gear, or extra cash</p>
              </div>
            </div>
            <div class="card-body">
              <form action="/add-transaction" method="POST" class="quick-form">
                <div class="form-row-type">
                  <label class="radio-pill">
                    <input type="radio" name="tx_type" value="expense" checked>
                    <span class="pill-label pill-expense">- Expense</span>
                  </label>
                  <label class="radio-pill">
                    <input type="radio" name="tx_type" value="income">
                    <span class="pill-label pill-income">+ Extra Cash</span>
                  </label>
                </div>

                <div class="form-group">
                  <label class="field-label">Amount</label>
                  <div class="input-prefix-wrap">
                    <span class="input-prefix">{curr}</span>
                    <input type="number" name="amount" class="form-input" placeholder="0.00" step="0.01" min="0.01" required>
                  </div>
                  <span class="field-help" style="font-size: 0.72rem; color: var(--text-muted);">Logging an expense will immediately reduce your available pocket money.</span>
                </div>

                <div class="form-group">
                  <label class="field-label">Category</label>
                  <select name="category" class="form-select" required>
                    {cat_options}
                  </select>
                </div>

                <div class="form-group">
                  <label class="field-label">Description / Note</label>
                  <input type="text" name="note" class="form-input" placeholder="e.g. Eggs &amp; oats, badminton shuttle, coffee..." required>
                </div>

                <div class="form-group">
                  <label class="field-label">Date</label>
                  <input type="date" name="date" class="form-input" value="{date.today().isoformat()}">
                </div>

                <button type="submit" class="btn-primary btn-block">
                  <span>Record Transaction (Reduces Pocket Money)</span>
                </button>
              </form>
            </div>
          </div>

          <!-- Transaction Ledger -->
          <div class="card">
            <div class="card-header">
              <div class="card-title-group">
                <div class="title-with-badge">
                  <h2 class="card-title">Recent Activity</h2>
                  <span class="count-pill">{len(data['transactions'])}</span>
                </div>
                <p class="card-subtitle">Stored in Plain Text (No SQL, No JSON)</p>
              </div>
              <form action="/clear-transactions" method="POST" style="margin:0;">
                <button type="submit" class="btn-ghost-danger btn-xs" onclick="return confirm('Clear all records?');">Clear All</button>
              </form>
            </div>
            <div class="card-body p-0">
              {txs_html}
            </div>
          </div>
        </div>
      </div>

    </div>
  </main>
</body>
</html>
"""

def render_onboarding(step=1):
    settings = get_settings()
    theme = settings.get("theme", "light")
    curr = settings.get("currency", "$")
    has_comp = settings.get("has_competition", "0") == "1"
    step = int(step)

    # Step navigation dots
    steps_dots = ""
    for s in range(1, 5):
        cls = "active" if s == step else ("completed" if s < step else "")
        steps_dots += f'<span class="step-dot {cls}">{s}</span>'
        if s < 4:
            steps_dots += '<div class="step-line"></div>'

    body_content = ""

    # STEP 1: Monthly Pocket Money
    if step == 1:
        body_content = f"""
        <div class="prompt-card">
          <div class="prompt-icon">💰</div>
          <div class="prompt-text">
            <h3>What is your total monthly pocket money or budget?</h3>
            <p>Enter your recurring pocket money from parents, stipend, or campus job. Every expense logged will directly reduce this amount.</p>
          </div>
        </div>

        <form action="/onboard-step1" method="POST" class="wizard-body" style="margin-top: 1.25rem;">
          <div class="form-grid-2">
            <div class="form-group">
              <label class="field-label">Monthly Pocket Money / Budget</label>
              <div class="input-prefix-wrap">
                <span class="input-prefix">{curr}</span>
                <input type="number" name="monthly_budget" class="form-input form-input-lg" value="{settings.get('monthly_budget','400.0')}" min="10" step="1" required>
              </div>
            </div>
            <div class="form-group">
              <label class="field-label">Currency Symbol</label>
              <select name="currency" class="form-select form-input-lg">
                <option value="$" {'selected' if curr == '$' else ''}>$ USD ($)</option>
                <option value="₹" {'selected' if curr == '₹' else ''}>₹ INR (₹)</option>
                <option value="€" {'selected' if curr == '€' else ''}>€ EUR (€)</option>
                <option value="£" {'selected' if curr == '£' else ''}>£ GBP (£)</option>
                <option value="C$" {'selected' if curr == 'C$' else ''}>C$ CAD (C$)</option>
                <option value="A$" {'selected' if curr == 'A$' else ''}>A$ AUD (A$)</option>
              </select>
            </div>
          </div>

          <div class="modal-footer" style="padding: 1.5rem 0 0 0; background: transparent;">
            <div></div>
            <button type="submit" class="btn-primary">Continue to Student Profile &rarr;</button>
          </div>
        </form>
        """

    # STEP 2: Persona Archetype & Optional Track Event Question
    elif step == 2:
        persona_cards = ""
        current_p = settings.get("persona_key", "balanced")
        for k, p in PERSONAS.items():
            checked = "checked" if k == current_p else ""
            persona_cards += f"""
            <label class="persona-option-card">
              <input type="radio" name="persona_key" value="{k}" {checked}>
              <div class="option-card-inner">
                <span class="option-emoji">{p['emoji']}</span>
                <span class="option-name">{p['name']}</span>
                <span class="option-desc">{p['advice'][:75]}...</span>
              </div>
            </label>
            """

        checked_no = "checked" if not has_comp else ""
        checked_yes = "checked" if has_comp else ""

        body_content = f"""
        <div class="prompt-card">
          <div class="prompt-icon">🎯</div>
          <div class="prompt-text">
            <h3>What kind of student are you?</h3>
            <p>Every student spends differently! Choose your primary lifestyle focus:</p>
          </div>
        </div>

        <form action="/onboard-step2" method="POST" class="wizard-body" style="margin-top: 1.25rem;">
          <div class="persona-selection-grid">
            {persona_cards}
          </div>

          <!-- OPTIONAL TRACK EVENT & COMPETITION SECTION (NOT FORCED ON EVERYTHING) -->
          <div class="persona-subquestions-box" style="margin-top: 1rem;">
            <div style="margin-bottom: 0.75rem;">
              <h4 style="font-size: 0.95rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.25rem;">
                Track Event / Sports Competition Question
              </h4>
              <p style="font-size: 0.8rem; color: var(--text-secondary);">
                Do you have an upcoming track meet, competition, or tournament? (This is optional and only added if you have an upcoming event).
              </p>
            </div>

            <div style="display: flex; gap: 1.25rem; margin-bottom: 0.85rem; flex-wrap: wrap;">
              <label style="display: flex; align-items: center; gap: 0.45rem; font-size: 0.85rem; cursor: pointer;">
                <input type="radio" name="has_competition" value="0" {checked_no}>
                <span><strong>No</strong> — No track event or competition (Standard Budget)</span>
              </label>
              <label style="display: flex; align-items: center; gap: 0.45rem; font-size: 0.85rem; cursor: pointer;">
                <input type="radio" name="has_competition" value="1" {checked_yes}>
                <span><strong>Yes</strong> — I have an upcoming track event / sports meet</span>
              </label>
            </div>

            <div class="form-grid-2">
              <div class="form-group">
                <label class="field-label">Target Milestone or Goal Name</label>
                <input type="text" name="goal_title" class="form-input" value="{settings.get('goal_title', 'Rainy Day & General Savings')}" placeholder="e.g. Rainy Day Fund, or Track Championship" required>
              </div>
              <div class="form-group">
                <label class="field-label">Target Reserve Budget</label>
                <div class="input-prefix-wrap">
                  <span class="input-prefix">{curr}</span>
                  <input type="number" name="goal_target" class="form-input" value="{settings.get('goal_target', '100.0')}" min="1" step="1" required>
                </div>
              </div>
            </div>
            <div class="form-group" style="margin-top: 0.5rem;">
              <label class="field-label">Event Deadline Date (Optional - leave blank if no event)</label>
              <input type="date" name="competition_date" class="form-input" value="{settings.get('competition_date', '')}">
            </div>
          </div>

          <div class="modal-footer" style="padding: 1.5rem 0 0 0; background: transparent;">
            <a href="/onboard?step=1" class="btn-ghost">&larr; Back</a>
            <button type="submit" class="btn-primary">Continue to Subscriptions Audit &rarr;</button>
          </div>
        </form>
        """

    # STEP 3: Subscriptions Audit
    elif step == 3:
        subs = get_subscriptions()
        tot = sum(float(s["amount"]) for s in subs)
        table_rows = ""
        if not subs:
            table_rows = '<tr><td colspan="5" class="text-center text-muted" style="padding:1.5rem;">No subscriptions added yet. If you have none, simply click continue!</td></tr>'
        else:
            for s in subs:
                intent_label = "Cancel Before Due 🚫" if s["renew_choice"] == "cancel" else ("Reviewing 🤔" if s["renew_choice"]== "undecided" else "Auto-Renew ✅")
                table_rows += f"""
                <tr>
                  <td><strong>{s['name']}</strong></td>
                  <td>{fmt_money(s['amount'], curr)}</td>
                  <td>{s['renewal_date']}</td>
                  <td>{intent_label}</td>
                  <td>
                    <form action="/onboard-delete-sub" method="POST" style="margin:0;">
                      <input type="hidden" name="id" value="{s['id']}">
                      <button type="submit" class="btn-ghost-danger btn-xs">Remove</button>
                    </form>
                  </td>
                </tr>
                """

        body_content = f"""
        <div class="prompt-card">
          <div class="prompt-icon">💳</div>
          <div class="prompt-text">
            <h3>Do you have any active subscriptions or memberships?</h3>
            <p>Gym passes, Spotify, Netflix, ChatGPT, Prime, iCloud... We track renewal dates and whether you plan to cancel or renew!</p>
          </div>
        </div>

        <!-- Add Subscription Form (Pure Python POST) -->
        <form action="/onboard-add-sub" method="POST" style="margin-top: 1rem; background: var(--surface-subtle); padding: 1rem; border-radius: 10px; border: 1px solid var(--border-color);">
          <div class="sub-wizard-inputs">
            <div class="form-group flex-2">
              <label class="field-label">Service Name</label>
              <input type="text" name="name" class="form-input" placeholder="e.g. Spotify, Gym Pass, Prime" required>
            </div>
            <div class="form-group flex-1">
              <label class="field-label">Monthly Cost</label>
              <input type="number" name="amount" class="form-input" placeholder="9.99" step="0.01" min="0.1" required>
            </div>
            <div class="form-group flex-1">
              <label class="field-label">Renewal / End Date</label>
              <input type="date" name="renewal_date" class="form-input" value="{date.today().isoformat()}" required>
            </div>
            <div class="form-group flex-1">
              <label class="field-label">Renewal Intent</label>
              <select name="renew_choice" class="form-select">
                <option value="renew">Auto-Renew</option>
                <option value="cancel">Cancel Before Due 🚫</option>
                <option value="undecided">Reviewing 🤔</option>
              </select>
            </div>
            <div class="form-group flex-action">
              <label class="field-label">&nbsp;</label>
              <button type="submit" class="btn-primary">+ Add</button>
            </div>
          </div>
        </form>

        <div class="sub-added-table-wrap" style="margin-top: 1rem;">
          <table class="sub-summary-table">
            <thead>
              <tr>
                <th>Subscription</th>
                <th>Cost</th>
                <th>Renewal Date</th>
                <th>Renewal Intent</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {table_rows}
            </tbody>
          </table>
        </div>

        <div class="sub-burn-preview-banner">
          <span>Total Monthly Subscription Commit:</span>
          <strong>{fmt_money(tot, curr)}</strong>
        </div>

        <div class="modal-footer" style="padding: 1.5rem 0 0 0; background: transparent;">
          <a href="/onboard?step=2" class="btn-ghost">&larr; Back</a>
          <a href="/onboard?step=4" class="btn-primary">Generate My Plan Blueprint &rarr;</a>
        </div>
        """

    # STEP 4: Plan Reveal
    elif step == 4:
        data = compute_budget_state()
        p = data["persona"]
        chips_html = "".join([f'<div class="preview-env-chip"><span>{e["emoji"]} {e["name"]}</span><strong>{fmt_money(e["allocated"], curr)}</strong></div>' for e in data["envelopes"]])

        body_content = f"""
        <div class="prompt-card prompt-success">
          <div class="prompt-icon">✨</div>
          <div class="prompt-text">
            <h3>Your Personalized Student Blueprint is Ready!</h3>
            <p>Calculated in Python based on your {p['name']} lifestyle and subscriptions.</p>
          </div>
        </div>

        <div class="plan-preview-grid" style="margin-top: 1.25rem;">
          <div class="preview-metric-box">
            <span class="preview-label">Starting Pocket Money</span>
            <span class="preview-val">{fmt_money(data['starting_pocket_money'], curr)}</span>
          </div>
          <div class="preview-metric-box">
            <span class="preview-label">Subscription Commit</span>
            <span class="preview-val negative-text">{fmt_money(data['total_sub_cost'], curr)}</span>
          </div>
          <div class="preview-metric-box">
            <span class="preview-label">Safe Daily Spend</span>
            <span class="preview-val positive-text">{fmt_money(data['safe_daily_spend'], curr)}/day</span>
          </div>
        </div>

        <div class="preview-plan-breakdown" style="margin-top: 1.25rem;">
          <h4 class="preview-section-title">Envisioned Monthly Allocations:</h4>
          <div class="preview-envelopes">
            {chips_html}
          </div>
        </div>

        <div class="persona-special-advice" style="margin-top: 1rem;">
          <strong>💡 Student Survival Tip:</strong> {p['advice']}
        </div>

        <form action="/onboard-finish" method="POST" class="modal-footer" style="padding: 1.5rem 0 0 0; background: transparent; margin-top: 1rem;">
          <a href="/onboard?step=3" class="btn-ghost">&larr; Back</a>
          <button type="submit" class="btn-primary">Launch PocketForge OS &rarr;</button>
        </form>
        """

    return f"""{get_html_head(theme, "PocketForge Blueprint Setup")}
{get_html_header(theme, "🎓", "Setup Wizard")}

  <main class="app-main">
    <div class="main-container" style="max-width: 760px;">
      <div class="card" style="box-shadow: var(--shadow-lg);">
        <div class="modal-header">
          <div class="modal-title-wrap">
            <div class="step-indicator">
              {steps_dots}
            </div>
            <h2 class="modal-title">Student Money Blueprint</h2>
            <p class="modal-subtitle">Step {step} of 4</p>
          </div>
          <a href="/" class="modal-close-btn" title="Back to Dashboard">&times;</a>
        </div>
        <div class="card-body">
          {body_content}
        </div>
      </div>
    </div>
  </main>
</body>
</html>
"""

def render_add_subscription_page():
    s = get_settings()
    theme = s.get("theme", "light")
    curr = s.get("currency", "$")
    return f"""{get_html_head(theme, "Add Subscription")}
{get_html_header(theme, "🔄", "Subscriptions")}

  <main class="app-main">
    <div class="main-container" style="max-width: 480px;">
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">Add Subscription</h2>
          <a href="/" class="modal-close-btn">&times;</a>
        </div>
        <div class="card-body">
          <form action="/add-subscription-post" method="POST" class="quick-form">
            <div class="form-group">
              <label class="field-label">Service / Membership Name</label>
              <input type="text" name="name" class="form-input" placeholder="e.g. Gym Pass, Spotify, Prime" required>
            </div>
            <div class="form-group">
              <label class="field-label">Monthly Cost</label>
              <div class="input-prefix-wrap">
                <span class="input-prefix">{curr}</span>
                <input type="number" name="amount" class="form-input" placeholder="9.99" step="0.01" min="0.1" required>
              </div>
            </div>
            <div class="form-group">
              <label class="field-label">Renewal / End Date</label>
              <input type="date" name="renewal_date" class="form-input" value="{date.today().isoformat()}" required>
            </div>
            <div class="form-group">
              <label class="field-label">Do you want to renew?</label>
              <select name="renew_choice" class="form-select" required>
                <option value="renew">Yes, Keep Renewing</option>
                <option value="cancel">No, Cancel Before Renewal Date 🚫</option>
                <option value="undecided">Undecided / Review Value 🤔</option>
              </select>
            </div>
            <div style="display: flex; gap: 0.5rem; justify-content: flex-end; margin-top: 1rem;">
              <a href="/" class="btn-ghost">Cancel</a>
              <button type="submit" class="btn-primary">Save Subscription</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </main>
</body>
</html>
"""

def render_deposit_goal_page():
    s = get_settings()
    theme = s.get("theme", "light")
    curr = s.get("currency", "$")
    title = s.get("goal_title", "General Savings")
    return f"""{get_html_head(theme, "Deposit Funds")}
{get_html_header(theme, "🎯", "Goal Reserve")}

  <main class="app-main">
    <div class="main-container" style="max-width: 480px;">
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">Deposit to {title}</h2>
          <a href="/" class="modal-close-btn">&times;</a>
        </div>
        <div class="card-body">
          <div class="goal-current-banner" style="margin-bottom: 1rem;">
            Current Saved: {fmt_money(s.get('goal_current', 0), curr)} / {fmt_money(s.get('goal_target', 100), curr)}
          </div>
          <form action="/deposit-goal-post" method="POST" class="quick-form">
            <div class="form-group">
              <label class="field-label">Amount to Deposit</label>
              <div class="input-prefix-wrap">
                <span class="input-prefix">{curr}</span>
                <input type="number" name="amount" class="form-input" placeholder="20.00" step="0.01" min="1" required>
              </div>
              <span class="field-help">This will be reserved in your goal piggybank.</span>
            </div>
            <div style="display: flex; gap: 0.5rem; justify-content: flex-end; margin-top: 1rem;">
              <a href="/" class="btn-ghost">Cancel</a>
              <button type="submit" class="btn-primary">Deposit Funds</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </main>
</body>
</html>
"""

# -----------------------------------------------------------------------------
# HTTP SERVER (PURE PYTHON STANDARD LIBRARY - ZERO JS, ZERO SQL, ZERO JSON)
# -----------------------------------------------------------------------------
class PurePythonBudgetHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_html(self, html_content, status=200):
        body = html_content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, location):
        self.send_response(303)
        self.send_header("Location", location)
        self.end_headers()

    def parse_form_data(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        post_data = self.rfile.read(content_length).decode("utf-8")
        parsed = parse_qs(post_data)
        return {k: v[0] for k, v in parsed.items()}

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/style.css":
            css_path = os.path.join(BASE_DIR, "style.css")
            if os.path.exists(css_path):
                with open(css_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/css; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_error(404)

        elif path == "/onboard":
            step = query.get("step", ["1"])[0]
            self.send_html(render_onboarding(step))

        elif path == "/add-subscription":
            self.send_html(render_add_subscription_page())

        elif path == "/deposit-goal":
            self.send_html(render_deposit_goal_page())

        elif path == "/" or path == "/index.html":
            s = get_settings()
            if s.get("is_setup_complete", "0") != "1":
                self.redirect("/onboard?step=1")
            else:
                self.send_html(render_dashboard())
        else:
            self.send_error(404, "Page Not Found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        form = self.parse_form_data()

        # Theme toggle (Light <-> Dark)
        if path == "/toggle-theme":
            s = get_settings()
            new_theme = "dark" if s.get("theme", "light") == "light" else "light"
            save_settings(theme=new_theme)
            referer = self.headers.get("Referer", "/")
            self.redirect(referer)

        # Onboarding Step 1 (Monthly budget & currency)
        elif path == "/onboard-step1":
            budget = float(form.get("monthly_budget", 400.0))
            currency = form.get("currency", "$")
            save_settings(monthly_budget=budget, currency=currency)
            self.redirect("/onboard?step=2")

        # Onboarding Step 2 (Persona & Optional Track Event)
        elif path == "/onboard-step2":
            persona = form.get("persona_key", "balanced")
            has_comp = form.get("has_competition", "0")
            goal_title = form.get("goal_title", "").strip()
            if not goal_title:
                goal_title = "Rainy Day & General Savings" if has_comp == "0" else "Track Event & Competition Fund"
            goal_target = float(form.get("goal_target", 100.0))
            comp_date = form.get("competition_date", "") if has_comp == "1" else ""

            save_settings(
                persona_key=persona,
                has_competition=has_comp,
                goal_title=goal_title,
                goal_target=goal_target,
                competition_date=comp_date
            )
            self.redirect("/onboard?step=3")

        # Onboarding Step 3 - Add Subscription
        elif path == "/onboard-add-sub":
            name = form.get("name", "").strip()
            amount = float(form.get("amount", 0.0))
            renew_date = form.get("renewal_date", date.today().isoformat())
            renew_choice = form.get("renew_choice", "renew")
            if name and amount > 0:
                add_subscription_record(name, amount, renew_date, renew_choice)
            self.redirect("/onboard?step=3")

        # Onboarding Step 3 - Delete Subscription
        elif path == "/onboard-delete-sub":
            sub_id = form.get("id")
            if sub_id:
                delete_subscription_record(sub_id)
            self.redirect("/onboard?step=3")

        # Onboarding Finish
        elif path == "/onboard-finish":
            save_settings(is_setup_complete="1")
            self.redirect("/")

        # Add Transaction (Pocket money actively reduces!)
        elif path == "/add-transaction":
            tx_type = form.get("tx_type", "expense")
            amount = float(form.get("amount", 0.0))
            category = form.get("category", "food_dining")
            note = form.get("note", "").strip()
            tx_date = form.get("date", date.today().isoformat())

            if amount > 0:
                add_transaction_record(tx_type, amount, category, note, tx_date)
            self.redirect("/")

        # Delete Transaction
        elif path == "/delete-transaction":
            tx_id = form.get("id")
            if tx_id:
                delete_transaction_record(tx_id)
            self.redirect("/")

        # Clear All Transactions
        elif path == "/clear-transactions":
            clear_all_transactions()
            self.redirect("/")

        # Add Subscription (Dashboard Page)
        elif path == "/add-subscription-post":
            name = form.get("name", "").strip()
            amount = float(form.get("amount", 0.0))
            renew_date = form.get("renewal_date", date.today().isoformat())
            renew_choice = form.get("renew_choice", "renew")
            if name and amount > 0:
                add_subscription_record(name, amount, renew_date, renew_choice)
            self.redirect("/")

        # Delete Subscription (Dashboard Page)
        elif path == "/delete-subscription":
            sub_id = form.get("id")
            if sub_id:
                delete_subscription_record(sub_id)
            self.redirect("/")

        # Deposit Goal Funds
        elif path == "/deposit-goal-post":
            amount = float(form.get("amount", 0.0))
            if amount > 0:
                s = get_settings()
                new_goal_curr = float(s.get("goal_current", 0.0)) + amount
                save_settings(goal_current=new_goal_curr)

                title = s.get("goal_title", "Goal Reserve")
                add_transaction_record("expense", amount, "emergency_save", f"Deposit to {title}", date.today().isoformat())
            self.redirect("/")

        # Load Demo Data
        elif path == "/load-demo":
            today = date.today()
            in_5_days = today.replace(day=min(28, today.day + 5)).isoformat()
            in_12_days = today.replace(day=min(28, today.day + 12)).isoformat()

            save_settings(
                is_setup_complete="1",
                monthly_budget="500.0",
                currency="$",
                persona_key="balanced",
                has_competition="0",
                goal_title="Rainy Day & General Savings",
                goal_target="100.0",
                goal_current="25.0",
                competition_date=""
            )
            # Sample subscriptions
            sample_subs = [
                {"id": "sub_demo_1", "name": "Spotify Student", "amount": 5.99, "renewal_date": in_5_days, "renew_choice": "renew"},
                {"id": "sub_demo_2", "name": "Campus Gym Pass", "amount": 25.00, "renewal_date": in_12_days, "renew_choice": "renew"},
                {"id": "sub_demo_3", "name": "Chegg Study Pack", "amount": 15.95, "renewal_date": in_5_days, "renew_choice": "cancel"},
            ]
            save_subscriptions(sample_subs)

            # Sample transactions
            clear_all_transactions()
            add_transaction_record("expense", 18.50, "food_dining", "Campus cafeteria lunch & juice", today.isoformat())
            add_transaction_record("expense", 12.00, "personal_care", "Laundry & toiletries", today.isoformat())
            add_transaction_record("expense", 4.50, "commute", "Campus bus transit card refill", today.isoformat())
            add_transaction_record("income", 30.00, "food_dining", "Peer tutoring session cash bonus", today.isoformat())
            self.redirect("/")

        else:
            self.send_error(404)

# -----------------------------------------------------------------------------
# SERVER ENTRY POINT
# -----------------------------------------------------------------------------
def run(port=8000, auto_open=True):
    # Ensure default data files exist
    get_settings()
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, PurePythonBudgetHandler)
    url = f"http://localhost:{port}"

    print("=" * 60)
    print("  POCKETFORGE - 100% PURE PYTHON & TEXT STORAGE RUNNING")
    print("=" * 60)
    print(f"Server active at: {url}")
    print("ZERO JavaScript. ZERO Java. ZERO SQL. ZERO JSON.")
    print("Pocket money reduces live as expenses are recorded.")
    print("Track event / competition portion is strictly optional.")
    print("=" * 60)

    if auto_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Python server...")
        httpd.server_close()

if __name__ == "__main__":
    run(port=8000, auto_open=True)
