#!/usr/bin/env python3
"""Score Core 8 answers and pick the top 3 MITs per area.

Usage: python3 score.py answers.json results.json

answers.json:
{
  "name": "Client Name",
  "date": "2026-12-21",            # optional, defaults to today
  "ratings": {"sa1": 7, ...},       # all 40 item ids, 1-10
  "reflections": {"self_awareness": "text", ...}
}
"""
import json, sys, datetime, pathlib

HERE = pathlib.Path(__file__).resolve().parent
QUESTIONS = json.loads((HERE.parent / "references" / "questions.json").read_text())


def band(score):
    if score < 5:
        return "Focus"
    if score < 8:
        return "Building"
    return "Strength"


def main(src, dst):
    ans = json.loads(pathlib.Path(src).read_text())
    ratings = ans.get("ratings", {})
    refl = ans.get("reflections", {})
    missing = [it["id"] for a in QUESTIONS["areas"] for it in a["items"] if it["id"] not in ratings]
    if missing:
        sys.exit(f"Missing ratings: {', '.join(missing)}")

    areas = []
    for a in QUESTIONS["areas"]:
        items = []
        for order, it in enumerate(a["items"]):
            raw = int(ratings[it["id"]])
            if not 1 <= raw <= 10:
                sys.exit(f"Rating for {it['id']} must be 1-10, got {raw}")
            adj = 11 - raw if it["reverse"] else raw
            items.append({**it, "raw": raw, "score": adj, "order": order})
        score = round(sum(i["score"] for i in items) / len(items), 1)
        # Top 3 MITs = the 3 lowest-scoring items (ties keep question order)
        lowest = sorted(items, key=lambda i: (i["score"], i["order"]))[:3]
        mits = [{"item_id": i["id"], "statement": i["text"], "item_score": i["score"],
                 "action": i["mit"], "why": ""} for i in lowest]
        areas.append({
            "id": a["id"], "name": a["name"], "score": score, "band": band(score),
            "reflection_q": a["reflection"], "reflection": refl.get(a["id"], "").strip(),
            "coach_note": "", "mits": mits,
            "items": [{"id": i["id"], "text": i["text"], "raw": i["raw"], "score": i["score"],
                       "reverse": i["reverse"]} for i in items],
        })

    ranked = sorted(areas, key=lambda x: x["score"])
    result = {
        "name": ans.get("name", "").strip() or "Client",
        "date": ans.get("date") or datetime.date.today().isoformat(),
        "overall": round(sum(a["score"] for a in areas) / len(areas), 1),
        "priority_areas": [a["id"] for a in ranked[:3]],
        "strongest_area": ranked[-1]["id"],
        "summary": "",
        "areas": areas,
    }
    pathlib.Path(dst).write_text(json.dumps(result, indent=2))
    print(f"Overall {result['overall']}/10")
    for a in areas:
        print(f"  {a['name']:<24} {a['score']:>4}  {a['band']}")
    print("Priority areas:", ", ".join(a["name"] for a in ranked[:3]))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
