#!/usr/bin/env python
"""
Quick Start: Run puzzle_2x2 Complete Pipeline
==============================================
Executes both Milestone 1 (Preprocessing) and Milestone 2 (Solving)
for all 110 puzzle_2x2 images in one command.

Usage:
    python run_puzzle_2x2.py
"""

import subprocess
import os
import sys

def main():
    print("\n" + "="*70)
    print("PUZZLE 2×2 - COMPLETE PIPELINE")
    print("="*70)
    print("\nProcessing 110 puzzle_2x2 images...")
    print("This will execute:")
    print("  1. Milestone 1: Image Preprocessing & Enhancement")
    print("  2. Milestone 2: Puzzle Solving")
    print("\nEstimated time: 30-60 seconds\n")
    
    # Run the complete project
    result = subprocess.run([sys.executable, "run_complete_project.py"], cwd=os.getcwd())
    
    if result.returncode == 0:
        print("\n" + "="*70)
        print("✅ SUCCESS! All 110 puzzle_2x2 images solved!")
        print("="*70)
        print("\nOutput folders:")
        print("  - Solved images: milestone_2_outputs/solved_puzzles/")
        print("  - Preprocessed: milestone_1_outputs/puzzle_2x2_enhanced/")
        print("  - Contours: milestone_1_outputs/puzzle_2x2_contours/")
        print("  - Pieces: milestone_1_outputs/puzzle_2x2_segmented/")
    else:
        print("\n❌ Error running pipeline")
        sys.exit(1)

if __name__ == "__main__":
    main()
