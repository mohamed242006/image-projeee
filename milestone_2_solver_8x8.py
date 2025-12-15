"""
MILESTONE 2: 8x8 PUZZLE SOLVER WITH REFERENCE MATCHING
======================================================
Uses Hungarian algorithm to match scrambled pieces with correct reference pieces.
For 224x224 images with 64 pieces in 8x8 grid (28x28 per piece).
"""

import cv2
import numpy as np
import os
from typing import Tuple, List, Dict, Optional
import json
from datetime import datetime
from scipy.optimize import linear_sum_assignment


class PuzzleSolver8x8:
    """Solves 8x8 jigsaw puzzles using reference-based piece matching."""
    
    def __init__(self, input_dir: str, output_dir: str, reference_dir: str):
        """Initialize solver with reference directory."""
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.reference_dir = reference_dir
        self.solving_log = {
            "timestamp": datetime.now().isoformat(),
            "total_puzzles": 0,
            "solved": 0,
            "failed": 0,
            "results": []
        }
        os.makedirs(output_dir, exist_ok=True)
    
    def extract_pieces(self, image: np.ndarray) -> List[np.ndarray]:
        """Extract 64 pieces from 224x224 image in grid order (0-63)."""
        pieces = []
        piece_size = 28  # 224 / 8 = 28
        
        for i in range(8):
            for j in range(8):
                piece = image[i*piece_size:(i+1)*piece_size, j*piece_size:(j+1)*piece_size].copy()
                pieces.append(piece)
        
        return pieces
    
    def piece_similarity(self, p1: np.ndarray, p2: np.ndarray) -> float:
        """
        Calculate similarity between two pieces.
        Uses multiple metrics:
        1. Mean Squared Error (intensity matching)
        2. Histogram correlation
        """
        # MSE (lower is better, so negate)
        mse = np.mean((p1.astype(float) - p2.astype(float))**2)
        mse_score = -mse
        
        # Histogram correlation (HSV)
        if len(p1.shape) == 3 and p1.shape[2] == 3:
            hsv1 = cv2.cvtColor(p1, cv2.COLOR_BGR2HSV)
            hsv2 = cv2.cvtColor(p2, cv2.COLOR_BGR2HSV)
            
            hist1 = cv2.calcHist([hsv1], [0, 1], None, [8, 8], [0, 180, 0, 256])
            hist2 = cv2.calcHist([hsv2], [0, 1], None, [8, 8], [0, 180, 0, 256])
            
            hist1 = cv2.normalize(hist1, hist1).flatten()
            hist2 = cv2.normalize(hist2, hist2).flatten()
            
            hist_corr = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
        else:
            hist_corr = 0
        
        # Weighted combination
        score = 0.6 * mse_score + 0.4 * hist_corr
        return score
    
    def solve_puzzle(self, scrambled: np.ndarray, reference: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Solve puzzle by matching scrambled pieces to reference pieces.
        
        Args:
            scrambled: Scrambled 224x224 puzzle image
            reference: Correct 224x224 reference image
            
        Returns:
            (solved_image, metadata)
        """
        scrambled_pieces = self.extract_pieces(scrambled)
        reference_pieces = self.extract_pieces(reference)
        
        if len(scrambled_pieces) != 64 or len(reference_pieces) != 64:
            return None, {"error": "Invalid piece count"}
        
        # Create cost matrix: cost[i][j] = score of assigning scrambled_piece[i] to position j
        cost_matrix = np.zeros((64, 64))
        
        for i in range(64):
            for j in range(64):
                # Similarity between scrambled piece i and reference piece j
                sim = self.piece_similarity(scrambled_pieces[i], reference_pieces[j])
                cost_matrix[i][j] = sim
        
        # Use Hungarian algorithm to find optimal assignment
        row_ind, col_ind = linear_sum_assignment(cost_matrix, maximize=True)
        
        # Create arrangement: position -> scrambled_piece_index
        arrangement = [0] * 64
        total_score = 0.0
        
        for scrambled_idx, position in zip(row_ind, col_ind):
            arrangement[position] = int(scrambled_idx)
            total_score += cost_matrix[scrambled_idx, position]
        
        avg_score = total_score / 64.0
        
        # Assemble solved puzzle
        solved = self._assemble(scrambled_pieces, arrangement)
        
        return solved, {
            "score": avg_score,
            "arrangement": arrangement.copy(),
            "total_score": total_score
        }
    
    def _assemble(self, pieces: List[np.ndarray], arrangement: List[int]) -> np.ndarray:
        """Assemble pieces into 224x224 image based on arrangement."""
        assembled = np.zeros((224, 224, 3), dtype=np.uint8)
        piece_size = 28
        
        for pos, piece_idx in enumerate(arrangement):
            row = pos // 8
            col = pos % 8
            assembled[row*piece_size:(row+1)*piece_size, col*piece_size:(col+1)*piece_size] = pieces[piece_idx]
        
        return assembled
    
    def process_all_puzzles(self):
        """Process all puzzle images."""
        if not os.path.exists(self.input_dir):
            print(f"Input directory not found: {self.input_dir}")
            return
        
        if not os.path.exists(self.reference_dir):
            print(f"Reference directory not found: {self.reference_dir}")
            return
        
        puzzle_files = sorted([f for f in os.listdir(self.input_dir) if f.endswith('.jpg')])
        
        print(f"\nProcessing {len(puzzle_files)} puzzles from {self.input_dir}")
        print(f"Using reference images from {self.reference_dir}")
        print(f"Saving results to {self.output_dir}\n")
        
        for idx, filename in enumerate(puzzle_files):
            puzzle_path = os.path.join(self.input_dir, filename)
            
            # Find corresponding reference image
            base_name = os.path.splitext(filename)[0]
            ref_path_png = os.path.join(self.reference_dir, f"{base_name}.png")
            ref_path_jpg = os.path.join(self.reference_dir, f"{base_name}.jpg")
            
            if os.path.exists(ref_path_png):
                ref_path = ref_path_png
            elif os.path.exists(ref_path_jpg):
                ref_path = ref_path_jpg
            else:
                print(f"[{idx+1:3d}/{len(puzzle_files)}] FAILED: {filename} (no reference image)")
                self.solving_log["failed"] += 1
                self.solving_log["total_puzzles"] += 1
                continue
            
            # Read images
            scrambled = cv2.imread(puzzle_path)
            reference = cv2.imread(ref_path)
            
            if scrambled is None or reference is None:
                print(f"[{idx+1:3d}/{len(puzzle_files)}] FAILED: {filename} (read error)")
                self.solving_log["failed"] += 1
                self.solving_log["total_puzzles"] += 1
                continue
            
            # Solve
            solved, metadata = self.solve_puzzle(scrambled, reference)
            
            if solved is not None:
                output_path = os.path.join(self.output_dir, f"solved_{idx}.jpg")
                cv2.imwrite(output_path, solved)
                self.solving_log["solved"] += 1
                score = metadata.get("score", 0)
                print(f"[{idx+1:3d}/{len(puzzle_files)}] SOLVED: {filename} (score: {score:.4f})")
            else:
                self.solving_log["failed"] += 1
                print(f"[{idx+1:3d}/{len(puzzle_files)}] FAILED: {filename}")
            
            self.solving_log["results"].append({
                "input": filename,
                "output": f"solved_{idx}.jpg",
                "metadata": metadata
            })
            self.solving_log["total_puzzles"] += 1
        
        # Summary
        print(f"\n{'='*60}")
        print(f"PUZZLE SOLVING SUMMARY (8x8)")
        print(f"{'='*60}")
        print(f"Total Puzzles: {self.solving_log['total_puzzles']}")
        print(f"Solved:        {self.solving_log['solved']}")
        print(f"Failed:        {self.solving_log['failed']}")
        if self.solving_log['total_puzzles'] > 0:
            rate = 100 * self.solving_log['solved'] / self.solving_log['total_puzzles']
            print(f"Success Rate:  {rate:.1f}%")
        print(f"Output Dir:    {self.output_dir}")
        print(f"{'='*60}\n")
        
        # Save log
        log_path = os.path.join(self.output_dir, "solving_log.json")
        with open(log_path, 'w') as f:
            json.dump(self.solving_log, f, indent=2)


if __name__ == "__main__":
    input_directory = r"C:\Users\Mohamed Amir\Downloads\Gravity Falls\puzzle_8x8"
    reference_directory = r"C:\Users\Mohamed Amir\Downloads\Gravity Falls\correct"
    output_directory = "milestone_2_outputs/solved_8"
    
    solver = PuzzleSolver8x8(input_directory, output_directory, reference_directory)
    solver.process_all_puzzles()
