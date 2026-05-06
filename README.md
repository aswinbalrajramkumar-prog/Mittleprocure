# MittelProcure 🏭

**Open-source procurement tool for German Mittelstand companies.**  
Built for automotive machine parts and textile businesses with no dedicated procurement team and no budget for enterprise software.

---

## What it does

| Module | What it solves |
|--------|---------------|
| **Demand Check** | Calculates real reorder points from your data. Tells you exactly what to order this week. |
| **RFQ Generator** | Describe what you need in plain language → get a professional German/English RFQ ready to send. |
| **Supplier Risk Radar** | Assess your supplier base for geographic, concentration, and contract risks. Get specific mitigation actions. |
| **Spend Analysis** | Upload your invoices → Claude finds where you're overspending, who to consolidate, what to contract. |

---

## Who this is for

- Mittelstand manufacturers (50–500 employees) in **automotive machine parts** or **textile**
- Companies where procurement is handled by 1–2 people alongside other responsibilities
- Anyone tired of paying €50k/year for procurement software that does more than they need

---

## Requirements

- Python 3.11+
- An [Anthropic API key](https://console.anthropic.com/) — you pay per use, typically a few cents per analysis

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/your-org/mittelprocure.git
cd mittelprocure

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your API key
export ANTHROPIC_API_KEY=your_key_here

# 4. Run
python main.py
```

---

## Input formats

All modules accept **CSV files** or **manual input**.

### Demand Check CSV columns
```
part_number, description, current_stock, avg_weekly_usage, lead_time_weeks, reorder_point, supplier
```

### Supplier Risk CSV columns
```
supplier_name, supplier_country, part_material, annual_spend_eur, single_source, lead_time_weeks, contract
```

### Spend Analysis CSV columns
```
date, supplier, description, amount_eur
```

Column names are flexible — Claude adapts to your actual headers.  
Sample files are in the `data/` folder.

---

## Example output

### Demand Check
```
🔴 CRITICAL — Pneumatic cylinder DSN 32-100 (AUT-5001)
   Current stock: 2 units | Weekly usage: 1 | Lead time: 16 weeks
   Weeks of stock remaining: 2 weeks
   Reorder point: 19 units | ACTION: Order 20 units TODAY
   Supplier: Festo

🟡 REORDER NOW — Shaft seal 35x52x7 NBR (AUT-1042)  
   Current stock: 12 | Weekly usage: 8 | Lead time: 8 weeks
   Weeks remaining: 1.5 weeks — will run out before next delivery
   ACTION: Order 80 units this week
```

### RFQ Generator
```
ANFRAGE / REQUEST FOR QUOTATION
RFQ-2026-0042 | Datum: 07.05.2026

Sehr geehrte Damen und Herren,

wir bitten Sie um ein Angebot für folgende Artikel...
[Full professional document in DE + EN]
```

---

## Privacy

Your data never leaves your machine except for the Claude API call.  
No database, no cloud storage, no analytics.  
Output files are saved locally to `/output`.

---

## Roadmap

- [ ] DATEV invoice export integration
- [ ] Email delivery of RFQs directly from the tool
- [ ] Commodity price feed integration (cotton, steel, aluminium)
- [ ] Multi-user mode with shared supplier database
- [ ] Web UI (optional, for non-technical users)

---

## Contributing

PRs welcome. Please open an issue first to discuss major changes.  
All contributions must keep the tool free, lean, and Mittelstand-appropriate.

---

## License

MIT — free to use, modify, and distribute.
