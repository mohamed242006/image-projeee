# QUICK START GUIDE

## How to Run the Complete Project

### Option 1: Run Everything (Recommended)

Run both Milestone 1 and Milestone 2 with one command:

```bash
python run_complete_project.py
```

This will:
1. ✓ Verify all directories exist
2. ✓ Apply 9 enhancement techniques to all 110 images (Milestone 1)
3. ✓ Solve all 110 puzzles (Milestone 2)
4. ✓ Save results to respective folders
5. ✓ Verify all output files

**Time**: ~3-4 minutes for complete execution

---

## Option 2: Run Individual Milestones

### Milestone 1: Image Preprocessing

Apply 9 enhancement techniques to all 110 images:

```bash
python milestone_1.py
```

**Output**: `milestone_1_outputs/enhanced/` folder with images from 9 techniques:
- `bilateral_0.jpg` to `bilateral_109.jpg` (Bilateral filtering)
- `clahe_0.jpg` to `clahe_109.jpg` (Contrast enhancement)
- `canny_edges_0.jpg` to `canny_edges_109.jpg` (Canny edge detection)
- `sobel_edges_0.jpg` to `sobel_edges_109.jpg` (Sobel edge detection)
- `combined_edges_0.jpg` to `combined_edges_109.jpg` (Combined edges)
- `morphology_0.jpg` to `morphology_109.jpg` (Morphological operations)
- `adaptive_threshold_0.jpg` to `adaptive_threshold_109.jpg` (Adaptive threshold)
- `contours_0.jpg` to `contours_109.jpg` (Contour extraction)
- `pieces_0.jpg` to `pieces_109.jpg` (Individual pieces)

**Time**: ~60 seconds

---

### Milestone 2: Puzzle Solving

Solve all 110 scrambled puzzles and save solved versions:

```bash
python milestone_2_solver.py
```

**Output**: `milestone_2_outputs/solved_puzzles/` folder with:
- `solved_0.jpg` to `solved_109.jpg` (Solved puzzles - 224×224 each)
- `solving_log.json` (Detailed results for each puzzle)

**Time**: ~60 seconds

---

## Option 3: Analyze Results

View statistics and performance metrics:

```bash
python analyze_results.py
```

**Output**: Console display with:
- Total puzzles solved
- Average edge match score
- Top 10 best-solved puzzles
- Bottom 10 most challenging puzzles
- Score distribution histogram

---

## File Locations

### Input Dataset
```
C:\Users\Mohamed Amir\Downloads\test pro\dataset\puzzle_2x2\
├── 0.jpg
├── 1.jpg
├── 2.jpg
├── ... (110 total images)
└── 99.jpg
```

### Milestone 1 Output (Preprocessing)
```
C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1_outputs\enhanced\
├── bilateral_0.jpg ... bilateral_109.jpg
├── clahe_0.jpg ... clahe_109.jpg
├── canny_edges_0.jpg ... canny_edges_109.jpg
├── sobel_edges_0.jpg ... sobel_edges_109.jpg
├── combined_edges_0.jpg ... combined_edges_109.jpg
├── morphology_0.jpg ... morphology_109.jpg
├── adaptive_threshold_0.jpg ... adaptive_threshold_109.jpg
├── contours_0.jpg ... contours_109.jpg
└── pieces_0.jpg ... pieces_109.jpg
(Total: 990 images = 9 techniques × 110 images)
```

### Milestone 2 Output (Puzzle Solving)
```
C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles\
├── solved_0.jpg
├── solved_1.jpg
├── ... (110 total)
├── solved_99.jpg
└── solving_log.json
(Total: 110 solved images + 1 log file)
```

---

## Expected Results

### Milestone 1
- **Total images processed**: 110
- **Output images**: 990 (9 techniques × 110 images)
- **Processing time**: ~60 seconds
- **Status**: All 110 puzzles preprocessed

### Milestone 2
- **Total puzzles solved**: 110/110 (100%)
- **Failed puzzles**: 0
- **Average edge match score**: 0.872/4.0 (87.2%)
- **High confidence puzzles**: 90+ (81.8%)
- **Processing time**: ~60 seconds

---

## Troubleshooting

### Issue: "File not found" or "Path does not exist"

**Solution**: Verify these paths exist:
```
C:\Users\Mohamed Amir\Downloads\test pro\dataset\puzzle_2x2\  (Input folder)
C:\Users\Mohamed Amir\Downloads\new-image-project\            (Project folder)
```

### Issue: "module not found" (cv2, numpy, etc.)

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Permission denied when writing files

**Solution**: Run command prompt as Administrator or check folder permissions

### Issue: Python not found

**Solution**: Use the virtual environment:
```bash
.\.venv\Scripts\python.exe run_complete_project.py
```

---

## Command Reference

| Task | Command |
|------|---------|
| Run everything | `python run_complete_project.py` |
| Preprocess images | `python milestone_1.py` |
| Solve puzzles | `python milestone_2_solver.py` |
| Analyze results | `python analyze_results.py` |
| View help | `python run_complete_project.py --help` |

---

## Project Structure

```
new-image-project/
├── run_complete_project.py          ← Run this first
├── milestone_1.py                   ← Preprocessing script
├── milestone_2_solver.py            ← Puzzle solving script (DO NOT EDIT)
├── analyze_results.py               ← Results analysis
├── requirements.txt                 ← Dependencies
├── README.md                        ← Project documentation
├── QUICK_START.md                  ← This file
├── milestone_1_outputs/             ← Preprocessing results
│   └── enhanced/                    ← 990 preprocessed images
├── milestone_2_outputs/
│   └── solved_puzzles/              ← 110 solved images
└── .venv/                          ← Virtual environment
```

---

## Next Steps

1. **First time**: Run `python run_complete_project.py`
2. **Check results**: Go to `milestone_1_outputs/enhanced/` and `milestone_2_outputs/solved_puzzles/`
3. **Analyze**: Run `python analyze_results.py`
4. **Review logs**: Check `milestone_2_outputs/solved_puzzles/solving_log.json`

---

## Support

If you encounter any issues:
1. Check the error message carefully
2. Verify file paths are correct
3. Ensure Python and required packages are installed
4. Review documentation files in the project folder
5. Check solver log files for detailed error information

---

**Ready to run? Execute:** `python run_complete_project.py`
