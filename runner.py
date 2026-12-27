import os, httpx

def run(code, tests):
    for i, (stdin, expected) in enumerate(tests, 1):
        r = httpx.post(os.environ["JUDGE0_URL"] + "/submissions?base64_encoded=false&wait=true",
            json={"source_code": code, "language_id": 71, "stdin": stdin,
                  "expected_output": expected, "cpu_time_limit": 2}, timeout=30)
        r.raise_for_status()
        d = r.json()
        if d["status"]["id"] != 3:  # 3 = Accepted
            return {"passed": False, "test": i, "status": d["status"]["description"],
                    "output": (d.get("stdout") or d.get("stderr") or "")[:500]}
    return {"passed": True, "status": "All tests passed"}
