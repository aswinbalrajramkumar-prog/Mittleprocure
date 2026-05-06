"""
Module 3: Supplier Risk Radar
──────────────────────────────
User enters their supplier list (manually or via CSV).
Claude assesses risk across: geography, concentration, 
financial stability signals, lead time vulnerability, 
and suggests mitigations and alternative sources.
"""

from modules.utils import ask_claude, load_csv, save_output, divider, prompt_file, confirm
import json


SYSTEM_AUTOMOTIVE = """
You are a supply chain risk expert specialising in automotive Tier-2/Tier-3 suppliers 
for German Mittelstand manufacturers. You know:

- Which regions carry high procurement risk (geopolitical, logistics, tariff)
- Common single-source dependency risks in machine parts
- German and European alternative supplier ecosystems
- The impact of JIT disruption on automotive production
- Current risk factors in 2026: EU tariffs, energy costs, reshoring trends

Assess risks honestly. Don't sugarcoat. Mittelstand companies need direct answers
to protect their production lines.
"""

SYSTEM_TEXTILE = """
You are a supply chain risk expert specialising in textile sourcing for German Mittelstand 
companies. You know:

- Geopolitical risks in Bangladesh, China, Turkey, India sourcing
- Commodity price volatility for cotton, polyester, viscose
- Nearshoring alternatives in Portugal, Czech Republic, Poland, Romania
- REACH, Oeko-Tex, GOTS compliance risks by country
- Seasonal vulnerability and the cost of stockout during peak periods
- Current 2026 risk factors: tariff uncertainty, rising shipping costs

Be direct. Rank risks clearly. Suggest specific alternative supplier regions.
"""


RISK_QUESTIONS = {
    "part_name": "Part/material name",
    "supplier_name": "Supplier name",
    "supplier_country": "Supplier country",
    "annual_spend_eur": "Annual spend (EUR)",
    "is_single_source": "Only supplier for this item? (yes/no)",
    "lead_time_weeks": "Current lead time (weeks)",
    "contract_in_place": "Do you have a contract? (yes/no)",
}


def run(industry: str):
    divider("SUPPLIER RISK RADAR")

    print("  I'll assess the risk in your supplier base.")
    print("  [1] Load suppliers from CSV file")
    print("  [2] Enter suppliers manually")
    choice = input("\n  Select (1/2): ").strip()

    suppliers = []

    if choice == "1":
        path = prompt_file("Path to suppliers CSV file")
        try:
            suppliers = load_csv(path)
            print(f"\n  ✓ Loaded {len(suppliers)} suppliers")
        except Exception as e:
            print(f"\n  ✗ Could not read file: {e}")
            return
    else:
        print("\n  Enter your suppliers. Press Enter on 'Supplier name' to finish.\n")
        i = 1
        while True:
            print(f"  --- Supplier {i} ---")
            name = input("    Supplier name (Enter to finish): ").strip()
            if not name:
                break
            country = input("    Country: ").strip()
            part = input("    What do they supply?: ").strip()
            spend = input("    Annual spend in EUR (approx): ").strip()
            single = input("    Only supplier for this item? (y/n): ").strip()
            lead = input("    Lead time in weeks: ").strip()
            contract = input("    Contract in place? (y/n): ").strip()

            suppliers.append({
                "supplier_name": name,
                "supplier_country": country,
                "part_material": part,
                "annual_spend_eur": spend,
                "single_source": "yes" if single.lower() == "y" else "no",
                "lead_time_weeks": lead,
                "contract": "yes" if contract.lower() == "y" else "no"
            })
            i += 1
            print()

    if not suppliers:
        print("  No suppliers entered.")
        return

    # Optional: add current concern
    concern = input("\n  Any specific concern right now? (tariffs, supplier delay, etc.) — Enter to skip:\n  > ").strip()

    print("\n  Assessing supplier risk with Claude...\n")

    system = SYSTEM_AUTOMOTIVE if industry == "automotive" else SYSTEM_TEXTILE

    prompt = f"""
Assess the supply chain risk for this {industry} Mittelstand company.

SUPPLIER DATA:
{json.dumps(suppliers, indent=2)}

{"CURRENT CONCERN FROM BUYER: " + concern if concern else ""}

Please provide:

1. RISK SCORECARD — For each supplier, give:
   - Risk level: 🔴 HIGH / 🟡 MEDIUM / 🟢 LOW
   - Key risk factors (1–2 sentences max)
   - One immediate action

2. TOP 3 CRITICAL RISKS — The most dangerous situations in this supply base, explained

3. CONCENTRATION RISKS — Any dangerous dependencies (single source, single country, single region)

4. ALTERNATIVE SOURCES — For high-risk suppliers, name specific alternative countries/regions 
   or supplier types to investigate (be concrete, not generic)

5. QUICK WINS — 3 things this company can do THIS MONTH to reduce supply chain risk

Keep it practical. This is a small company with limited resources.
"""

    analysis = ask_claude(system, prompt, max_tokens=2500)

    divider("RISK ASSESSMENT")
    print(analysis)

    if confirm("Save risk assessment to file?"):
        report = f"SUPPLIER RISK REPORT — {industry.upper()}\n"
        report += "=" * 60 + "\n\n"
        report += f"Suppliers assessed: {len(suppliers)}\n\n"
        report += analysis
        save_output("supplier_risk.txt", report)
