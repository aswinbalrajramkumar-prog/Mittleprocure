"""
Module 2: RFQ Generator (Request for Quotation)
────────────────────────────────────────────────
User describes what they need in plain language.
Claude generates a professional, industry-appropriate RFQ
in German and English, ready to send to suppliers.
"""

from modules.utils import ask_claude, save_output, divider, confirm
from datetime import datetime, timedelta


SYSTEM_AUTOMOTIVE = """
You are a senior procurement manager at a German Mittelstand automotive supplier.
You write professional, technically precise RFQs (Anfragen / Angebotsanforderungen).

Your RFQs:
- Are written in professional German (with English translation below)
- Include all technical specifications required for machine parts
- Specify DIN/ISO norms where relevant
- Include clear commercial terms (Lieferbedingungen, Zahlungsziel)
- Are concise but complete — suppliers know exactly what is needed
- Request delivery timeline, unit price, minimum order quantity, and validity period

Format: structured document, clearly sectioned.
"""

SYSTEM_TEXTILE = """
You are a senior procurement manager at a German Mittelstand textile company.
You write professional, precise RFQs (Anfragen / Angebotsanforderungen) for textile materials.

Your RFQs:
- Are written in professional German (with English translation below)
- Include fabric specifications: composition, weight (g/m²), width, finish, colour
- Reference Oeko-Tex / GOTS / REACH compliance where relevant
- Specify wash/care test requirements if applicable
- Include commercial terms and incoterms
- Request samples, lead time, MOQ, price per metre/kg, and certificate availability

Format: structured document, clearly sectioned.
"""


def run(industry: str):
    divider("RFQ GENERATOR — Request for Quotation")

    print("  Describe what you need to purchase.")
    print("  Plain language is fine — be as specific or vague as you like.")
    print("  Claude will ask follow-up questions if needed.\n")

    description = input("  What do you need to buy?\n  > ").strip()
    if not description:
        print("  Nothing entered.")
        return

    quantity = input("\n  Quantity needed (e.g. '500 units', '200 metres', '50 kg'): ").strip()
    urgency = input("  When do you need it? (e.g. 'within 4 weeks', 'Q3 2026'): ").strip()
    special = input("  Any special requirements or certifications needed? (Enter to skip): ").strip()
    supplier_name = input("  Supplier name (Enter to leave blank): ").strip()

    print("\n  Generating RFQ...\n")

    today = datetime.now().strftime("%d.%m.%Y")
    deadline = (datetime.now() + timedelta(days=10)).strftime("%d.%m.%Y")

    system = SYSTEM_AUTOMOTIVE if industry == "automotive" else SYSTEM_TEXTILE

    prompt = f"""
Generate a complete, professional RFQ for the following procurement need.

DETAILS:
- Industry: {industry}
- Item needed: {description}
- Quantity: {quantity or 'not specified — include a placeholder'}
- Required delivery: {urgency or 'as soon as possible'}
- Special requirements: {special or 'none stated'}
- Supplier: {supplier_name or '[Supplier Name]'}
- Date: {today}
- Quote deadline: {deadline}

Write the full RFQ document:
1. First in GERMAN (complete professional document)
2. Then in ENGLISH (complete translation)

Include these sections in both languages:
- Header with company placeholder, date, RFQ number
- Subject line
- Introduction paragraph
- Technical specifications (infer from context, mark assumptions with *)  
- Requested information from supplier (price, MOQ, lead time, validity, certifications)
- Commercial terms (payment: 30 days net, delivery: DDP)
- Submission deadline and contact placeholder
- Professional closing

Make it ready to send. Use real structure, not a template skeleton.
"""

    rfq_document = ask_claude(system, prompt, max_tokens=3000)

    divider("YOUR RFQ")
    print(rfq_document)

    if confirm("Save this RFQ to file?"):
        save_output(f"rfq_{description[:30].replace(' ','_')}.txt", rfq_document)

    if confirm("Generate a follow-up email to send this RFQ?"):
        email_prompt = f"""
Write a short, professional email in German (3–4 sentences) to accompany this RFQ.
The sender is a Mittelstand procurement manager. Tone: friendly but businesslike.
Reference that the RFQ is attached and request confirmation of receipt.
Then provide the English version below.

The RFQ is for: {description}
Supplier: {supplier_name or 'the supplier'}
"""
        email = ask_claude(system, email_prompt, max_tokens=400)
        divider("COVER EMAIL")
        print(email)
        if confirm("Save email to file?"):
            save_output("rfq_cover_email.txt", email)
