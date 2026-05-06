"""
Module 1: Demand Signal & Reorder Alert Engine
──────────────────────────────────────────────
Reads inventory + usage CSV, calculates reorder points,
asks Claude to interpret the situation and flag urgent gaps.

Expected CSV columns (flexible — Claude adapts):
  part_number, description, current_stock, avg_weekly_usage,
  lead_time_weeks, reorder_point, supplier
"""

from modules.utils import ask_claude, ask_claude_json, load_csv, save_output, divider, prompt_file, confirm
import json

SYSTEM_AUTOMOTIVE = """
You are a procurement expert specialising in automotive machine parts for German Mittelstand 
manufacturing companies (50–500 employees). You understand:
- JIT production pressure: a missing part stops the production line immediately
- Long lead times for specialty parts (bearings, seals, precision castings: 8–26 weeks)
- The cost of downtime vs. the cost of excess inventory
- German industrial suppliers: Würth, Kipp, Bossard, Norelem, Misumi

Your job: analyse inventory data and give DIRECT, ACTIONABLE advice.
No corporate fluff. Tell them exactly what to order, when, and why.
Flag anything critical in plain language.
"""

SYSTEM_TEXTILE = """
You are a procurement expert specialising in textiles and technical fabrics for German Mittelstand 
companies (50–500 employees). You understand:
- Seasonal demand patterns and fashion cycles
- Raw material volatility: cotton, polyester, nylon, viscose
- Lead times from Bangladesh/Turkey/China (8–16 weeks)
- European alternatives (Portugal, Czech Republic, Poland) with shorter lead times
- The risk of stockout during peak season

Your job: analyse inventory data and give DIRECT, ACTIONABLE advice.
Flag what needs ordering now. Mention price trend risk where relevant.
"""


def run(industry: str):
    divider("DEMAND CHECK — Reorder Alert Engine")

    print("  I need your inventory data. You can:")
    print("  [1] Load from CSV file")
    print("  [2] Enter data manually (up to 10 items)")
    choice = input("\n  Select (1/2): ").strip()

    if choice == "1":
        path = prompt_file("Path to your inventory CSV file")
        try:
            rows = load_csv(path)
            print(f"\n  ✓ Loaded {len(rows)} items from {path}")
        except Exception as e:
            print(f"\n  ✗ Could not read file: {e}")
            return
        data_text = json.dumps(rows, indent=2)

    else:
        print("\n  Enter your inventory items. Press Enter twice when done.\n")
        items = []
        headers = ["part_number", "description", "current_stock", "avg_weekly_usage",
                   "lead_time_weeks", "reorder_point", "supplier"]

        i = 1
        while True:
            print(f"  --- Item {i} ---")
            part = input("    Part number / SKU: ").strip()
            if not part:
                break
            desc = input("    Description: ").strip()
            stock = input("    Current stock (units): ").strip()
            usage = input("    Average weekly usage: ").strip()
            lead = input("    Lead time (weeks): ").strip()
            reorder = input("    Reorder point (leave blank to calculate): ").strip()
            supplier = input("    Supplier name: ").strip()

            items.append({
                "part_number": part,
                "description": desc,
                "current_stock": stock,
                "avg_weekly_usage": usage,
                "lead_time_weeks": lead,
                "reorder_point": reorder or "calculate",
                "supplier": supplier
            })
            i += 1
            print()

        if not items:
            print("  No items entered.")
            return
        data_text = json.dumps(items, indent=2)

    print("\n  Analysing inventory with Claude...\n")

    system = SYSTEM_AUTOMOTIVE if industry == "automotive" else SYSTEM_TEXTILE

    prompt = f"""
Analyse this inventory data for a {industry} Mittelstand company.

INVENTORY DATA:
{data_text}

Please provide:
1. CRITICAL ALERTS — Items that will run out before the next delivery can arrive (show math)
2. REORDER NOW — Items to order this week, with suggested quantities
3. WATCH LIST — Items approaching reorder point in the next 2 weeks
4. SAFE — Brief confirmation of items with healthy stock
5. RECOMMENDATIONS — 2–3 specific actions to improve this inventory situation

Be direct. Use specific numbers. If reorder_point is "calculate", calculate it as:
reorder_point = avg_weekly_usage × lead_time_weeks × 1.2 (20% safety buffer)

Weeks of stock remaining = current_stock / avg_weekly_usage
"""

    analysis = ask_claude(system, prompt, max_tokens=2000)

    divider("ANALYSIS RESULTS")
    print(analysis)

    if confirm("Save this analysis to file?"):
        report = f"DEMAND CHECK REPORT — {industry.upper()}\n"
        report += "=" * 60 + "\n\n"
        report += f"Input data ({len(data_text)} chars):\n{data_text}\n\n"
        report += "ANALYSIS:\n" + analysis
        save_output("demand_check.txt", report)
