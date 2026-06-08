from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a data generator. Always respond with valid JSON only. No explanation, no markdown, no code blocks. Just raw JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )
    return response.choices[0].message.content

# --- Generate Sanctions List ---
print("Generating sanctions list...")
sanctions_prompt = """
Generate a JSON array of 50 fake sanctioned individuals and entities for a KYC testing system.
Each entry must have these fields:
- record_id: string like "SAN-001"
- full_name: string (realistic fake name)
- aliases: array of 1-3 alternate name spellings
- date_of_birth: string "YYYY-MM-DD" (null for entities)
- nationality: string (country name)
- entity_type: "INDIVIDUAL" or "BUSINESS"
- reason: string (brief reason for sanctions e.g. "Arms trafficking")
- listed_date: string "YYYY-MM-DD"

Include a mix of individuals and businesses from various countries.
Return ONLY a JSON array, nothing else.
"""

sanctions_data = generate(sanctions_prompt)
with open("data/watchlists/sanctions.json", "w") as f:
    f.write(sanctions_data)
print("✓ sanctions.json created")

# --- Generate PEP List ---
print("Generating PEP list...")
pep_prompt = """
Generate a JSON array of 30 fake Politically Exposed Persons (PEPs) for a KYC testing system.
Each entry must have these fields:
- record_id: string like "PEP-001"
- full_name: string (realistic fake name)
- aliases: array of 1-2 alternate name spellings
- date_of_birth: string "YYYY-MM-DD"
- nationality: string (country name)
- position: string (political position e.g. "Minister of Finance")
- country: string (country where they hold position)
- listed_date: string "YYYY-MM-DD"

Include politicians, ministers, judges, military officials from various countries.
Return ONLY a JSON array, nothing else.
"""

pep_data = generate(pep_prompt)
with open("data/watchlists/pep.json", "w") as f:
    f.write(pep_data)
print("✓ pep.json created")

# --- Generate Adverse Media List ---
print("Generating adverse media list...")
adverse_prompt = """
Generate a JSON array of 20 fake adverse media entries for a KYC testing system.
Each entry must have these fields:
- record_id: string like "ADV-001"
- subject_name: string (realistic fake name)
- aliases: array of 1-2 alternate spellings
- nationality: string (country name)
- allegation: string (e.g. "Money laundering allegations")
- source: string (fake news source name)
- date: string "YYYY-MM-DD"
- summary: string (2-3 sentence summary of the allegation)

Return ONLY a JSON array, nothing else.
"""

adverse_data = generate(adverse_prompt)
with open("data/watchlists/adverse_media.json", "w") as f:
    f.write(adverse_data)
print("✓ adverse_media.json created")

# --- Generate Applicants ---
print("Generating applicants...")
applicants_prompt = """
Generate a JSON array of 25 fake onboarding applicants for a KYC testing system.
Each entry must have these fields:
- application_id: string like "APP-001"
- full_name: string
- date_of_birth: string "YYYY-MM-DD"
- nationality: string
- country_of_residence: string
- entity_type: "INDIVIDUAL" or "BUSINESS"
- occupation: string
- expected_monthly_activity: string (e.g. "USD 5,000 - 10,000 in transfers")
- id_number: string (fake passport or business reg number)
- email: string (fake email)
- phone: string (fake phone number)
- test_scenario: string (one of: "CLEAN", "SANCTIONS_MATCH", "FALSE_POSITIVE", "PEP_MATCH", "MISSING_FIELDS", "HIGH_RISK_COUNTRY", "ADVERSE_MEDIA")
- expected_disposition: string (one of: "AUTO_APPROVE", "ESCALATE_EDD", "BLOCK_PENDING_REVIEW", "REQUEST_INFO")
- notes: string (brief note about this test case)

Make sure to include at least:
- 8 CLEAN cases (AUTO_APPROVE)
- 2 SANCTIONS_MATCH cases (BLOCK_PENDING_REVIEW)
- 3 FALSE_POSITIVE cases (AUTO_APPROVE - same name different person)
- 3 PEP_MATCH cases (ESCALATE_EDD)
- 2 MISSING_FIELDS cases (REQUEST_INFO - leave some fields as null)
- 4 HIGH_RISK_COUNTRY cases (ESCALATE_EDD or BLOCK_PENDING_REVIEW)
- 3 ADVERSE_MEDIA cases (ESCALATE_EDD)

Return ONLY a JSON array, nothing else.
"""

applicants_data = generate(applicants_prompt)
with open("data/applicants/applicants.json", "w") as f:
    f.write(applicants_data)
print("✓ applicants.json created")

print("\n✅ All synthetic data generated successfully!")
print("Check data/watchlists/ and data/applicants/ folders")