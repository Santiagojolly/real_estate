import requests
import time
import sys

BASE_URL = "http://localhost:8000"

endpoints = [
    "/",
    "/api/health",
    "/api/properties",
    "/api/infrastructure",
    "/api/reports",
    "/api/dashboard/stats",
]

def run_tests():
    print("Running API Stress Tests...")
    errors = 0
    for endpoint in endpoints:
        url = f"{BASE_URL}{endpoint}"
        try:
            start = time.time()
            resp = requests.get(url, timeout=10)
            dur = time.time() - start
            
            if resp.status_code >= 500:
                print(f"FAIL (500) {endpoint} in {dur:.2f}s - {resp.text}")
                errors += 1
            elif resp.status_code == 404:
                print(f"WARN (404) {endpoint} in {dur:.2f}s")
            elif resp.status_code in [401, 403]:
                print(f"AUTH ({resp.status_code}) {endpoint} in {dur:.2f}s")
            else:
                print(f"PASS ({resp.status_code}) {endpoint} in {dur:.2f}s")
        except Exception as e:
            print(f"ERROR {endpoint}: {e}")
            errors += 1
            
    if errors > 0:
        print(f"\nCompleted with {errors} errors.")
        sys.exit(1)
    else:
        print("\nAll endpoints returned successfully.")
        sys.exit(0)

if __name__ == "__main__":
    run_tests()
