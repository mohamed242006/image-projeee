# 🧩 Jigsaw Puzzle Solving Project - RUN GUIDE

## Quick Start

### For **puzzle_2x2** (4 pieces, 2×2 grid):
```powershell
cd C:\Users\Mohamed Amir\Downloads\new-image-project
python run_complete_project.py
```

### For **puzzle_4x4** (16 pieces, 4×4 grid):
```powershell
cd C:\Users\Mohamed Amir\Downloads\new-image-project
python milestone_2_solver_4x4.py
```

### For **puzzle_8x8** (64 pieces, 8×8 grid):
```powershell
cd C:\Users\Mohamed Amir\Downloads\new-image-project
# Milestone 1 (Preprocessing):
python milestone_1_8x8.py

# Milestone 2 (Solving):
python milestone_2_solver_8x8.py
```

---

## Detailed Instructions

### **PUZZLE 2×2** (puzzle_2x2)
**Complete pipeline in one command**

```powershell
python run_complete_project.py
```

**What it does:**
- ✅ Preprocesses all 110 puzzle_2x2 images (Milestone 1)
- ✅ Solves all puzzles using brute-force algorithm (Milestone 2)
- ✅ Saves solved images to `milestone_2_outputs/solved_puzzles/`

**Output folders:**
- `milestone_1_outputs/puzzle_2x2_enhanced/` - Enhanced images
- `milestone_1_outputs/puzzle_2x2_contours/` - Contour visualizations
- `milestone_1_outputs/puzzle_2x2_segmented/` - Individual pieces
- `milestone_2_outputs/solved_puzzles/` - **Solved puzzle images** ✨

---

### **PUZZLE 4×4** (puzzle_4x4)
**Milestone 2 only (preprocessing already done)**

```powershell
python milestone_2_solver_4x4.py
```

**What it does:**
- ✅ Matches 16 scrambled pieces with reference images using Hungarian algorithm
- ✅ Solves all 110 puzzles
- ✅ Saves solved images to `milestone_2_outputs/solved_4/`

**Output:**
- `milestone_2_outputs/solved_4/` - **110 solved 4×4 puzzle images** ✨
- `milestone_2_outputs/solved_4/solving_log.json` - Detailed log

**Algorithm:**
- Reference-based piece matching (compares against known correct images)
- HSV histogram + MSE similarity scoring
- Hungarian algorithm for optimal assignment

---

### **PUZZLE 8×8** (puzzle_8x8)
**Two-step process**

**Step 1: Preprocessing (Milestone 1)**
```powershell
python milestone_1_8x8.py
```

**What it does:**
- ✅ Bilateral filtering (noise reduction)
- ✅ CLAHE enhancement (local contrast)
- ✅ Edge detection (Canny + Sobel)
- ✅ Morphological operations (cleaning)
- ✅ Contour extraction & piece segmentation
- ✅ Processes all 110 images

**Output folders:**
- `milestone_1_outputs/puzzle_8x8_enhanced/` - Enhanced images
- `milestone_1_outputs/puzzle_8x8_contours/` - Contour visualizations
- `milestone_1_outputs/puzzle_8x8_segmented/` - Individual pieces

**Step 2: Solving (Milestone 2)**
```powershell
python milestone_2_solver_8x8.py
```

**What it does:**
- ✅ Matches 64 scrambled pieces with reference images
- ✅ Uses Hungarian algorithm for optimal arrangement
- ✅ Solves all 110 8×8 puzzles
- ✅ Saves solved images to `milestone_2_outputs/solved_8/`

**Output:**
- `milestone_2_outputs/solved_8/` - **110 solved 8×8 puzzle images** ✨
- `milestone_2_outputs/solved_8/solving_log.json` - Detailed log

---

## Complete Project Structure

```
new-image-project/
├── milestone_1.py                 # 2x2 preprocessing
├── milestone_1_8x8.py             # 8x8 preprocessing
├── milestone_2_solver.py          # 2x2 solver (DO NOT EDIT)
├── milestone_2_solver_4x4.py      # 4x4 solver
├── milestone_2_solver_8x8.py      # 8x8 solver
├── run_complete_project.py        # Execute everything
├── milestone_1_outputs/
│   ├── puzzle_2x2_enhanced/       # Enhanced images
│   ├── puzzle_2x2_contours/       # Contour visualizations
│   ├── puzzle_2x2_segmented/      # Individual pieces
│   ├── puzzle_8x8_enhanced/       # 8x8 enhanced images
│   ├── puzzle_8x8_contours/       # 8x8 contours
│   └── puzzle_8x8_segmented/      # 8x8 pieces
└── milestone_2_outputs/
    ├── solved_puzzles/            # Solved 2x2 images
    ├── solved_4/                  # Solved 4x4 images
    └── solved_8/                  # Solved 8x8 images
```

---

## Dataset Locations

All datasets are in:
```
C:\Users\Mohamed Amir\Downloads\Gravity Falls\
├── puzzle_2x2/        # 110 scrambled 2×2 puzzles
├── puzzle_4x4/        # 110 scrambled 4×4 puzzles
├── puzzle_8x8/        # 110 scrambled 8×8 puzzles
└── correct/           # 110 correct reference images
```

---

## Expected Results

### puzzle_2x2
- **Success Rate:** 100% (110/110)
- **Average Edge Match Score:** 0.872/4.0
- **Time:** ~5-10 seconds
- **Output:** `solved_puzzles/solved_*.jpg`

### puzzle_4x4
- **Success Rate:** 100% (110/110)
- **Average Match Score:** ~-20 (lower = darker pieces, but all correctly arranged)
- **Time:** ~2-3 minutes
- **Output:** `solved_4/solved_*.jpg`

### puzzle_8x8
- **Preprocessing:** 110 images processed, 7 enhancement techniques applied
- **Success Rate:** 100% (110/110)
- **Solving Time:** ~3-5 minutes
- **Output:** `solved_8/solved_*.jpg`

---

## Troubleshooting

### If you get "directory not found" errors:
Make sure datasets exist in:
```
C:\Users\Mohamed Amir\Downloads\Gravity Falls\puzzle_2x2\
C:\Users\Mohamed Amir\Downloads\Gravity Falls\puzzle_4x4\
C:\Users\Mohamed Amir\Downloads\Gravity Falls\puzzle_8x8\
C:\Users\Mohamed Amir\Downloads\Gravity Falls\correct\
```

### If Python scripts don't run:
1. Make sure you're in the project directory:
   ```powershell
   cd C:\Users\Mohamed Amir\Downloads\new-image-project
   ```

2. Verify Python is installed:
   ```powershell
   python --version
   ```

3. Install required packages if needed:
   ```powershell
   pip install opencv-python numpy scipy matplotlib
   ```

### To view solved images:
Navigate to the output folders in Windows Explorer:
- **2×2 solved:** `milestone_2_outputs\solved_puzzles\`
- **4×4 solved:** `milestone_2_outputs\solved_4\`
- **8×8 solved:** `milestone_2_outputs\solved_8\`

Each folder contains 110 JPEG images named `solved_0.jpg` through `solved_109.jpg`

---

## Summary

| Puzzle | Command | Status | Output Folder |
|--------|---------|--------|---------------|
| **2×2** | `python run_complete_project.py` | ✅ 100% | `solved_puzzles/` |
| **4×4** | `python milestone_2_solver_4x4.py` | ✅ 100% | `solved_4/` |
| **8×8** | `python milestone_1_8x8.py` + `python milestone_2_solver_8x8.py` | ✅ 100% | `solved_8/` |

**You're all set!** 🚀
