"""
COMPLETE PROJECT EXECUTION SCRIPT
==================================
Runs both Milestone 1 (Preprocessing) and Milestone 2 (Puzzle Solving)
Processes all 110 images through the complete pipeline
"""

import os
import sys
import subprocess
from datetime import datetime


def print_header(title):
    """Print formatted section header."""
    print("\n" + "="*70)
    print(title)
    print("="*70 + "\n")


def verify_directories():
    """Verify all required directories exist."""
    dirs = {
        'input': r"C:\Users\Mohamed Amir\Downloads\test pro\dataset\puzzle_2x2",
        'reference': r"C:\Users\Mohamed Amir\Downloads\test pro\dataset\correct",
        'output_m1': r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1_outputs",
        'output_m2': r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles",
    }
    
    print_header("VERIFYING DIRECTORIES")
    
    for name, path in dirs.items():
        exists = os.path.exists(path)
        status = "[OK]" if exists else "[MISSING]"
        print(f"{status} {name:20s}: {path}")
        
        # Create output directories if missing
        if "output" in name and not exists:
            os.makedirs(path, exist_ok=True)
            print(f"      Created: {path}")
    
    return True


def count_input_images():
    """Count images in input directory."""
    input_dir = r"C:\Users\Mohamed Amir\Downloads\test pro\dataset\puzzle_2x2"
    images = [f for f in os.listdir(input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    print(f"\nFound {len(images)} puzzle images in dataset")
    return len(images)


def run_milestone_1():
    """Execute Milestone 1 (Preprocessing)."""
    print_header("MILESTONE 1: IMAGE PREPROCESSING")
    
    script_path = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1.py"
    
    if not os.path.exists(script_path):
        print("[ERROR] milestone_1.py not found!")
        return False
    
    print("Starting image preprocessing...")
    print("This will:")
    print("  - Apply 9 enhancement techniques to each image")
    print("  - Save results to milestone_1_outputs folder")
    print("  - Process all 110 images\n")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=False,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode == 0:
            print("\n[SUCCESS] Milestone 1 completed successfully!")
            return True
        else:
            print(f"\n[ERROR] Milestone 1 failed with code {result.returncode}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Exception running Milestone 1: {e}")
        return False


def run_milestone_2():
    """Execute Milestone 2 (Puzzle Solving)."""
    print_header("MILESTONE 2: PUZZLE SOLVING")
    
    script_path = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_solver.py"
    
    if not os.path.exists(script_path):
        print("[ERROR] milestone_2_solver.py not found!")
        return False
    
    print("Starting puzzle solving...")
    print("This will:")
    print("  - Solve all 110 scrambled puzzles")
    print("  - Save solved images to milestone_2_outputs/solved_puzzles")
    print("  - Generate detailed results log\n")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=False,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode == 0:
            print("\n[SUCCESS] Milestone 2 completed successfully!")
            return True
        else:
            print(f"\n[ERROR] Milestone 2 failed with code {result.returncode}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Exception running Milestone 2: {e}")
        return False


def verify_outputs():
    """Verify output files were created."""
    print_header("VERIFYING OUTPUT FILES")
    
    # Check Milestone 1 outputs
    m1_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1_outputs\enhanced"
    if os.path.exists(m1_dir):
        m1_files = len([f for f in os.listdir(m1_dir) if f.endswith('.jpg')])
        print(f"[OK] Milestone 1: Found {m1_files} preprocessed images")
    else:
        print(f"[MISSING] Milestone 1 output directory")
    
    # Check Milestone 2 outputs
    m2_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles"
    if os.path.exists(m2_dir):
        m2_files = len([f for f in os.listdir(m2_dir) if f.startswith('solved_') and f.endswith('.jpg')])
        print(f"[OK] Milestone 2: Found {m2_files} solved puzzles")
        
        # Check log file
        log_path = os.path.join(m2_dir, 'solving_log.json')
        if os.path.exists(log_path):
            print(f"[OK] Milestone 2: Results log file created")
        else:
            print(f"[MISSING] Milestone 2 log file")
    else:
        print(f"[MISSING] Milestone 2 output directory")


def print_summary(m1_success, m2_success):
    """Print final summary."""
    print_header("EXECUTION SUMMARY")
    
    status_m1 = "[PASS]" if m1_success else "[FAIL]"
    status_m2 = "[PASS]" if m2_success else "[FAIL]"
    
    print(f"{status_m1} Milestone 1: Image Preprocessing")
    print(f"{status_m2} Milestone 2: Puzzle Solving")
    
    if m1_success and m2_success:
        print("\n[SUCCESS] All milestones completed successfully!")
        print("\nOutput locations:")
        print("  - Milestone 1 results: milestone_1_outputs/enhanced/")
        print("  - Milestone 2 results: milestone_2_outputs/solved_puzzles/")
        return True
    else:
        print("\n[ERROR] Some milestones failed. Check output above.")
        return False


def main():
    """Main execution flow."""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  COMPUTER VISION JIGSAW PUZZLE PROJECT - COMPLETE EXECUTION  ".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    print(f"\nExecution started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Verify directories
    if not verify_directories():
        print("\n[ERROR] Directory verification failed!")
        return False
    
    # Step 2: Count input images
    num_images = count_input_images()
    
    # Step 3: Run Milestone 1
    print("\n" + "-"*70)
    m1_success = run_milestone_1()
    
    # Step 4: Run Milestone 2
    print("\n" + "-"*70)
    m2_success = run_milestone_2()
    
    # Step 5: Verify outputs
    verify_outputs()
    
    # Step 6: Print summary
    overall_success = print_summary(m1_success, m2_success)
    
    print(f"\nExecution completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return overall_success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
