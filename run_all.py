#!/usr/bin/env python
"""
Master Control: Run Any Puzzle Size
===================================
Menu-driven script to run puzzle solving for 2×2, 4×4, or 8×8 puzzles.

Usage:
    python run_all.py
"""

import subprocess
import sys
import os

def print_menu():
    print("\n" + "="*70)
    print("🧩 JIGSAW PUZZLE SOLVER - MASTER CONTROL")
    print("="*70)
    print("\nSelect puzzle size to solve:")
    print("  1 - puzzle_2x2 (4 pieces, 2×2 grid)")
    print("  2 - puzzle_4x4 (16 pieces, 4×4 grid)")
    print("  3 - puzzle_8x8 (64 pieces, 8×8 grid)")
    print("  4 - Run all (2x2, 4x4, 8x8)")
    print("  0 - Exit")
    print("\n" + "="*70)

def run_2x2():
    print("\n[1/1] Running puzzle_2x2 complete pipeline...")
    print("      This includes Milestone 1 (Preprocessing) + Milestone 2 (Solving)")
    return subprocess.run([sys.executable, "run_complete_project.py"])

def run_4x4():
    print("\n[2/3] Running puzzle_4x4 solver...")
    print("      Milestone 2: Hungarian algorithm solving")
    return subprocess.run([sys.executable, "milestone_2_solver_4x4.py"])

def run_8x8():
    print("\n[3/3] Running puzzle_8x8 complete pipeline...")
    print("      Step 1: Milestone 1 (Preprocessing)")
    result1 = subprocess.run([sys.executable, "milestone_1_8x8.py"])
    if result1.returncode != 0:
        return result1
    print("\n      Step 2: Milestone 2 (Solving)")
    result2 = subprocess.run([sys.executable, "milestone_2_solver_8x8.py"])
    return result2

def run_all():
    print("\n" + "="*70)
    print("Running ALL puzzle sizes (2×2, 4×4, 8×8)")
    print("="*70)
    
    results = {}
    
    print("\n[1/3] puzzle_2x2...")
    results['2x2'] = run_2x2()
    
    print("\n[2/3] puzzle_4x4...")
    results['4x4'] = run_4x4()
    
    print("\n[3/3] puzzle_8x8...")
    results['8x8'] = run_8x8()
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    for size, result in results.items():
        status = "✅ SUCCESS" if result.returncode == 0 else "❌ FAILED"
        print(f"puzzle_{size}: {status}")
    
    return all(r.returncode == 0 for r in results.values())

def main():
    while True:
        print_menu()
        choice = input("Enter your choice (0-4): ").strip()
        
        if choice == "0":
            print("\nExiting. Goodbye!")
            sys.exit(0)
        elif choice == "1":
            result = run_2x2()
            if result.returncode == 0:
                print("\n✅ puzzle_2x2 complete!")
                print("   Output: milestone_2_outputs/solved_puzzles/")
        elif choice == "2":
            result = run_4x4()
            if result.returncode == 0:
                print("\n✅ puzzle_4x4 complete!")
                print("   Output: milestone_2_outputs/solved_4/")
        elif choice == "3":
            result = run_8x8()
            if result.returncode == 0:
                print("\n✅ puzzle_8x8 complete!")
                print("   Output: milestone_2_outputs/solved_8/")
        elif choice == "4":
            success = run_all()
            if success:
                print("\n✅ All puzzles solved!")
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
