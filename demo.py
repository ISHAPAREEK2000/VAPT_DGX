import os
# Force Demo mode for the test
os.environ["MOCK_DEMO_MODE"] = "true"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print("--- SIMULATED VAPT DEMO ---")
print("1. Attempting to scan without authentication...")
response = client.post("/vapt/scan", json={
    "context": "Frontend UI",
    "code_snippet": "console.log('test')"
})
print(f"Status Code: {response.status_code} - {response.json().get('detail')}")

print("\n2. Logging in with AD (Mock AD)...")
login_response = client.post("/login", data={
    "username": "admin",
    "password": "secret"
})
token = login_response.json()["access_token"]
print("Success! Got JWT.")

print("\n3. Sending Vulnerable Code for VAPT analysis...")
vuln_code = '''
app.get("/user", (req, res) => {
  const query = "SELECT * FROM users WHERE id = " + req.query.id;
  db.execute(query);
});
'''
headers = {"Authorization": f"Bearer {token}"}
scan_response = client.post("/vapt/scan", json={
    "context": "Node.js Express Backend",
    "code_snippet": vuln_code
}, headers=headers)

print("\n--- AGENT REPORT RECEIVED ---")
print(scan_response.json()["report"])
