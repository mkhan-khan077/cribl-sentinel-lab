"""Generate SYNTHETIC authentication logs (JSON lines) with planted attacks and debug noise.
Usage: python3 gen_auth_logs.py [seed]  ->  data/auth_logs.jsonl and data/expected.json
All data is made up. Results show how a pipeline and detections behave on synthetic traffic, not real traffic."""
import json, random, sys, os
from datetime import datetime, timedelta

rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
START = datetime(2026, 11, 20, 9, 0, 0)
USERS = [f"user{i:02d}@example.com" for i in range(1, 21)]
IPS = {u: f"198.51.100.{i+10}" for i, u in enumerate(USERS)}
events = []

def ev(ts, user, ip, outcome, level="INFO"):
    events.append({"ts": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "level": level, "app": "portal", "user": user,
                   "src_ip": ip, "outcome": outcome, "auth_token": "tok_" + "".join(rnd.choice("abcdef0123456789") for _ in range(24)),
                   "user_agent": rnd.choice(["Mozilla/5.0", "curl/8.4", "python-requests/2.31"]) if outcome == "failure" else "Mozilla/5.0"})

# Normal traffic: 2 hours, mostly successes with occasional typos
for m in range(120):
    for u in USERS:
        if rnd.random() < 0.25:
            ts = START + timedelta(minutes=m, seconds=rnd.randint(0, 59))
            ev(ts, u, IPS[u], "failure" if rnd.random() < 0.04 else "success")
# Debug noise (should be dropped by the pipeline)
for i in range(400):
    ts = START + timedelta(seconds=rnd.randint(0, 7199))
    ev(ts, rnd.choice(USERS), IPS[rnd.choice(USERS)], "success", level="DEBUG")
# Planted 1: brute force, one IP against one user: 30 failures in 5 min, then a success
t0 = START + timedelta(minutes=60)
for i in range(30):
    ev(t0 + timedelta(seconds=i * 10), "user05@example.com", "203.0.113.50", "failure")
ev(t0 + timedelta(seconds=310), "user05@example.com", "203.0.113.50", "success")
# Planted 2: password spray, one IP, 15 different users, 2 failures each over 20 min
t1 = START + timedelta(minutes=90)
for k, u in enumerate(USERS[:15]):
    for j in range(2):
        ev(t1 + timedelta(seconds=k * 80 + j * 20), u, "203.0.113.77", "failure")

events.sort(key=lambda e: e["ts"])
os.makedirs("data", exist_ok=True)
with open("data/auth_logs.jsonl", "w") as f:
    for e in events: f.write(json.dumps(e) + "\n")
non_debug = [e for e in events if e["level"] != "DEBUG"]
exp = {
    "total_events": len(events),
    "debug_events_to_drop": sum(e["level"] == "DEBUG" for e in events),
    "events_after_drop": len(non_debug),
    "brute_force": {"src_ip": "203.0.113.50", "user": "user05@example.com", "failures": 30, "then_success": True},
    "password_spray": {"src_ip": "203.0.113.77", "distinct_users": 15, "failures": 30},
}
json.dump(exp, open("data/expected.json", "w"), indent=2)
print(json.dumps(exp, indent=2))
