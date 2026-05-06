"""
Module 4: Spend Visibility & Analysis
──────────────────────────────────────
Upload invoice/PO data as CSV. Claude categorises spend,
identifies top suppliers, flags anomalies, and gives
actionable cost-reduction recommendations.

Expected CSV columns (flexible):
  date, supplier, description, amount_eur, category (optional)
"""

from modules.utils import ask_claude, load_csv, save_output, divider, prompt_file, confirm
import json


SYSTEM_AUTOMOTIVE = """
You are a spend analytics expert for German Mittelstand automotive suppliers.
You understand:
- Direct vs indirect spend in manufacturing
- Category management: MRO, raw materials, tooling, packaging, services
- Where Mittelstand companies typically overspend (maverick buying, no contracts, 
  too many small suppliers)
- German procurement best practices and negotiation leverage
- How to consolidate spend without disrupting operations

Analyse spend data and give concrete, actionable recommendations.
Focus on what can actually be done with limited procurement resources.
"""

SYSTEM_TEXTILE = """
You are a spend analytics expert for German Mittelstand textile companies.
You understand:
- Raw material spend (fibres, yarn, dyes, chemicals) vs. operational spend
- Category management in textile manufacturing
- Typical waste: too many small fabric orders, no volume contracts, 
  spot buying at peak prices
- European vs. Asian sourcing cost trade-offs
- Seasonal spend patterns and how to plan for them

Analyse spend data and give concrete, actionable recommendations.
Focus on what a lean procurement team can actually implement.
"""


def run(industry: str):
    divider("SPEND ANALYSIS — Where Is Your Money Going?")

    print("  I'll analyse your procurement spend.")
    print("  [1] Load from CSV file (invoices or purchase orders)")
    print("  [2] Enter spend data manually")
    choice = input("\n  Select (1/2): ").strip()

    transactions = []

    if choice == "1":
        path = prompt_file("Path to invoices/PO CSV file")
        try:
            transactions = load_csv(path)
            print(f"\n  ✓ Loaded {len(transactions)} transactions")
        except Exception as e:
            print(f"\n  ✗ Could not read file: {e}")
            return
    else:
        print("\n  Enter your transactions. Press Enter on 'Supplier' to finish.\n")
        print("  Tip: Enter your last 3–6 months of invoices for best results.\n")
        i = 1
        while True:
            print(f"  --- Transaction {i} ---")
            supplier = input("    Supplier name (Enter to finish): ").strip()
            if not supplier:
                break
            desc = input("    What was purchased: ").strip()
            amount = input("    Amount (EUR): ").strip()
            date = input("    Date (MM/YYYY or leave blank): ").strip()

            transactions.append({
                "supplier": supplier,
                "description": desc,
                "amount_eur": amount,
                "date": date or "unknown"
            })
            i += 1
            print()

    if not transactions:
        print("  No data entered.")
        return

    # Calculate total if amounts are numeric
    total = 0.0
    for t in transactions:
        try:
            amt = str(t.get("amount_eur") or t.get("amount") or t.get("betrag") or "0")
            amt = amt.replace(",", ".").replace("€", "").strip()
            total += float(amt)
        except Exception:
            pass

    print(f"\n  Total spend in dataset: €{total:,.2f}" if total > 0 else "")
    print("\n  Analysing spend with Claude...\n")

    system = SYSTEM_AUTOMOTIVE if industry == "automotive" else SYSTEM_TEXTILE

    prompt = f"""
Analyse this procurement spend data for a {industry} Mittelstand company.

SPEND DATA ({len(transactions)} transactions):
{json.dumps(transactions, indent=2)}

Please provide:

1. SPEND SUMMARY
   - Total spend (sum all amounts)
   - Top 5 suppliers by spend (with % of total)
   - Spend by category (group logically, show amounts and percentages)

2. RED FLAGS — Anything that looks wrong or wasteful:
   - Maverick spend (one-off purchases that should be contracted)
   - Too many suppliers in same category (consolidation opportunity)
   - Any suspiciously high single transactions
   - Gaps (things they should be tracking but aren't)

3. SAVINGS OPPORTUNITIES — Ranked by estimated impact:
   - Where could volume consolidation save money?
   - Where should they negotiate a framework contract?
   - What could be sourced cheaper without quality risk?
   
4. SUPPLIER CONSOLIDATION — Which suppliers could be merged/reduced?

5. NEXT STEPS — The 3 highest-impact actions this company should take in the next 30 days

Use real numbers from the data. Be specific. Avoid generic advice.
"""

    analysis = ask_claude(system, prompt, max_tokens=2500)

    divider("SPEND ANALYSIS RESULTS")
    print(analysis)

    if confirm("Save spend analysis to file?"):
        report = f"SPEND ANALYSIS REPORT — {industry.upper()}\n"
        report += "=" * 60 + "\n\n"
        report += f"Transactions analysed: {len(transactions)}\n"
        if total > 0:
            report += f"Total spend in dataset: €{total:,.2f}\n\n"
        report += analysis
        save_output("spend_analysis.txt", report)
