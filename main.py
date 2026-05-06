"""
MittelProcure — Open Source Procurement Tool for Mittelstand Businesses
Automotive Machine Parts & Textile Industries
"""

import os
import sys
from modules import demand, rfq, risk, spend

BANNER = """
╔══════════════════════════════════════════════════════════╗
║          MittelProcure — Mittelstand Procurement         ║
║     Automotive Machine Parts  |  Textile                 ║
║               Free & Open Source                         ║
╚══════════════════════════════════════════════════════════╝
"""

MENU = """
What do you need?

  [1]  Demand Check      — Am I about to run out of anything?
  [2]  RFQ Generator     — Write a professional Request for Quotation
  [3]  Supplier Risk     — Check risks in my supply chain right now
  [4]  Spend Analysis    — Where is my money actually going?
  [5]  Full Report       — Run all four and export a summary
  [q]  Quit

"""

def check_api_key():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        print("\n⚠  No ANTHROPIC_API_KEY found in environment.")
        print("   Set it with:  export ANTHROPIC_API_KEY=your_key_here\n")
        sys.exit(1)

def get_industry():
    print("  Industry profile:")
    print("    [1] Automotive machine parts")
    print("    [2] Textile")
    choice = input("\n  Select (1/2): ").strip()
    return "automotive" if choice == "1" else "textile"

def main():
    check_api_key()
    print(BANNER)
    industry = get_industry()
    print(f"\n  ✓ Industry set to: {industry.upper()}\n")

    while True:
        print(MENU)
        choice = input("  Your choice: ").strip().lower()

        if choice == "1":
            demand.run(industry)
        elif choice == "2":
            rfq.run(industry)
        elif choice == "3":
            risk.run(industry)
        elif choice == "4":
            spend.run(industry)
        elif choice == "5":
            print("\n  Running full report...\n")
            demand.run(industry)
            risk.run(industry)
            spend.run(industry)
            print("\n  ✓ Full report complete. Check /output folder.\n")
        elif choice == "q":
            print("\n  Goodbye.\n")
            break
        else:
            print("\n  Invalid choice. Try again.\n")

if __name__ == "__main__":
    main()
