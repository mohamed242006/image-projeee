#!/usr/bin/env python
"""
Quick Start: Run puzzle_4x4 Solver
==================================
Solves all 110 puzzle_4x4 images using the Hungarian algorithm
with reference-based piece matching.

Usage:
    python run_puzzle_4x4_solver.py

This will:
  - Load all 110 scrambled 4×4 puzzle images
  - Match each piece against reference images
  - Find optimal arrangement using Hungarian algorithm
  - Save solved images to milestone_2_outputs/solved_4/
"""

import subprocess
import os
import sys

def main():
    print("\n" + "="*70)
    print("PUZZLE 4×4 - SOLVER")
    print("="*70)
    print("\nProcessing 110 puzzle_4x4 images...")
    print("Algorithm: Hungarian Algorithm with Reference Matching")
    print("Pieces per puzzle: 16")
    print("\nEstimated time: 2-3 minutes\n")
    
    # Run the 4x4 solver
    result = subprocess.run([sys.executable, "milestone_2_solver_4x4.py"], cwd=os.getcwd())
    
    if result.returncode == 0:
        print("\n" + "="*70)
        print("✅ SUCCESS! All 110 puzzle_4x4 images solved!")
        print("="*70)
        print("\nOutput folder: milestone_2_outputs/solved_4/")
        print("\nYour solved images:")
        solved_dir = os.path.join(os.getcwd(), "milestone_2_outputs", "solved_4")
        if os.path.exists(solved_dir):
            count = len([f for f in os.listdir(solved_dir) if f.endswith('.jpg')])
            print(f"  - {count} solved puzzle images (solved_0.jpg - solved_{count-1}.jpg)")
    else:
        print("\n❌ Error running solver")
        sys.exit(1)

if __name__ == "__main__":
    main()
