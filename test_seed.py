import requests
import json
import time

BASE_URL = "http://localhost:8000"
CLIENT_ID = "acme_corp"

print("🚀 Starting Data Injection...")

# 1. Onboard Client
print("\n📝 1. Onboarding Client...")
onboard_payload = {
  "client_id": CLIENT_ID,
  "company_name": "Acme Corp",
  "icp": {
    "industries": ["B2B SaaS", "Fintech"],
    "company_size": "50-500",
    "geographies": ["US", "UK"],
    "titles": ["VP Sales", "Head of Growth", "RevOps Lead"],
    "pain_points": ["manual prospecting", "low reply rates", "poor data quality"],
    "disqualifiers": ["B2C", "under 20 employees", "no outbound motion"]
  },
  "personas": [
    {
      "name": "Scaling Sales Leader",
      "title_patterns": ["VP Sales", "Director of Sales"],
      "pain": "Can't hit quota without better pipeline",
      "hook": "We help you fill pipeline without adding headcount"
    }
  ],
  "messaging": {
    "value_prop": "AI-driven outbound pipeline generation that actually works.",
    "proof_points": ["40 meetings booked in 60 days for TechSaaS"],
    "tone": "direct and consultative",
    "avoid": ["I hope this finds you well", "Just checking in"]
  },
  "case_studies": [
    {
      "client_type": "B2B SaaS 100-300 employees",
      "result": "40 meetings booked in 60 days",
      "method": "signal-based outreach targeting SDR hiring surge"
    }
  ],
  "objection_handling": [
    {
      "objection": "We already have an SDR team",
      "response": "Great — we work alongside your SDRs, not instead of them"
    }
  ],
  "signal_config": {
    "funding_stages": ["Series A", "Series B"],
    "hiring_roles": ["SDR", "BDR", "Sales Development", "RevOps"],
    "tech_stack_triggers": ["HubSpot", "Salesforce", "Outreach"],
    "news_keywords": ["pipeline", "outbound", "sales hiring", "growth"]
  }
}

r1 = requests.post(f"{BASE_URL}/clients/{CLIENT_ID}/onboard", json=onboard_payload)
print(r1.json())

# 2. Add Prospects
print("\n👥 2. Ingesting Prospects...")
prospects_payload = [
  {
    "prospect_id": "prospect_001",
    "first_name": "Sarah",
    "last_name": "Chen",
    "title": "VP Sales",
    "company": "TechCorp",
    "company_size": "200",
    "industry": "B2B SaaS",
    "linkedin_url": "https://linkedin.com/in/sarahchen",
    "recent_posts": ["Just scaled our sales team by 50%!"],
    "tech_stack": ["HubSpot", "Salesforce"],
    "location": "San Francisco, CA",
    "email": "sarah@techcorp.com"
  }
]
r2 = requests.post(f"{BASE_URL}/clients/{CLIENT_ID}/prospects/bulk", json=prospects_payload)
print(r2.json())

# Give Qdrant a second to index the vectors
time.sleep(2)

# 3. Generate Message
print("\n🤖 3. Generating AI Message...")
generate_payload = {
  "client_id": CLIENT_ID,
  "prospect_id": "prospect_001",
  "channel": "email",
  "output_type": "full_email"
}
r3 = requests.post(f"{BASE_URL}/generate", json=generate_payload)
print(r3.json())

print("\n✅ Done! Check http://localhost:8000/dashboard")
