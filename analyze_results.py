"""Analyze puzzle solving results."""
import json
import os

log_path = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles\solving_log.json"

with open(log_path, 'r') as f:
    log = json.load(f)

results = log['results']
scores = [r['edges_matched'] for r in results]

print("="*70)
print("PUZZLE SOLVING ANALYSIS")
print("="*70)
print(f"\nTotal puzzles solved: {len(results)}")
print(f"Average edge match score: {sum(scores)/len(scores):.3f}/4.0")
print(f"Min score: {min(scores):.3f}/4.0")
print(f"Max score: {max(scores):.3f}/4.0")
print(f"Median score: {sorted(scores)[len(scores)//2]:.3f}/4.0")

print(f"\n--- Top 10 Performers (Highest Score) ---")
for i, r in enumerate(sorted(results, key=lambda x: x['edges_matched'], reverse=True)[:10], 1):
    img = r.get('image', 'N/A')
    score = r.get('edges_matched', 0)
    print(f"{i:2d}. {img:15s} | Score: {score:.3f}")

print(f"\n--- Bottom 10 Performers (Lowest Score) ---")
for i, r in enumerate(sorted(results, key=lambda x: x['edges_matched'])[:10], 1):
    img = r.get('image', 'N/A')
    score = r.get('edges_matched', 0)
    print(f"{i:2d}. {img:15s} | Score: {score:.3f}")

# Score distribution
print(f"\n--- Score Distribution ---")
ranges = [(0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01)]
for low, high in ranges:
    count = sum(1 for s in scores if low <= s < high)
    pct = 100 * count / len(scores)
    print(f"  {low:.1f}-{high:.1f}: {count:3d} puzzles ({pct:5.1f}%)")

# Verify output files
output_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles"
solved_files = [f for f in os.listdir(output_dir) if f.startswith('solved_') and f.endswith('.jpg')]
print(f"\n--- File Verification ---")
print(f"Solved puzzle images created: {len(solved_files)}")
print(f"Expected: 110")
print(f"Status: {'PASS' if len(solved_files) == 110 else 'FAIL'}")
