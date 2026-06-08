import time
import requests

BASE = "http://127.0.0.1:8000"

def check_case(case_id):
    time.sleep(30)
    return requests.get(f"{BASE}/cases/{case_id}").json()

def confirm(case_id):
    requests.post(f"{BASE}/cases/{case_id}/decision", json={
        "decision": "CONFIRM",
        "notes": "Reviewed and confirmed by analyst"
    })

def run(app_id, label):
    print(f"\n--- {label} ---")
    case_id = requests.post(f"{BASE}/cases", json={"application_id": app_id}).json()["case_id"]
    print(f"Investigating {app_id}... please wait")
    result = check_case(case_id)
    print(f"Disposition : {result['disposition']}")
    print(f"Risk Band   : {result['risk_assessment']['band']}")
    print(f"Risk Score  : {result['risk_assessment']['score']}")
    if result["status"] == "PENDING_HUMAN_REVIEW":
        confirm(case_id)
        print(f"Human Decision: CONFIRMED")

print("\n========= KYC AGENT DEMO =========")
run("APP-001", "Case 1 - Clean Applicant")
run("APP-006", "Case 2 - Sanctions Match")
run("APP-014", "Case 3 - PEP Match")
print("\n========= DEMO COMPLETE =========")