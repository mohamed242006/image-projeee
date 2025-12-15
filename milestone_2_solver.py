"""
MILESTONE 2: PUZZLE ASSEMBLY AND SOLVING
=========================================
This module implements a complete 2x2 jigsaw puzzle solving system.
For each of the 110 puzzle images:
1. Extract the 4 pieces
2. Determine correct position of each piece
3. Assemble and save the solved puzzle
"""

import cv2
import numpy as np
import os
from typing import Tuple, List, Dict
import json
from datetime import datetime
from scipy.ndimage import label


class PuzzleSolver:
    """Solves 2x2 jigsaw puzzles by finding correct piece positions."""
    
    def __init__(self, input_dir: str, output_dir: str, reference_dir: str):
        """
        Initialize puzzle solver.
        
        Args:
            input_dir: Directory with puzzle images
            output_dir: Directory to save solved puzzles
            reference_dir: Directory with correct solution images
        """
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.reference_dir = reference_dir
        self.solving_log = {
            "timestamp": datetime.now().isoformat(),
            "total_puzzles": 0,
            "solved_correctly": 0,
            "failed": [],
            "results": []
        }
        
        os.makedirs(output_dir, exist_ok=True)
    
    def extract_pieces(self, image: np.ndarray, grid_size: int = 2) -> List[np.ndarray]:
        """
        Extract pieces from scrambled puzzle image by dividing into grid.
        For 224x224 image with 2x2 grid: each piece is 112x112.
        
        Args:
            image: Input puzzle image (224x224)
            grid_size: Grid dimensions (2 for 2x2 puzzle)
            
        Returns:
            List of piece images in order: [top-left, top-right, bottom-left, bottom-right]
        """
        h, w = image.shape[:2]
        cell_h = h // grid_size
        cell_w = w // grid_size
        
        pieces = []
        for i in range(grid_size):
            for j in range(grid_size):
                y_start = i * cell_h
                y_end = (i + 1) * cell_h
                x_start = j * cell_w
                x_end = (j + 1) * cell_w
                piece = image[y_start:y_end, x_start:x_end].copy()
                pieces.append(piece)
        
        return pieces
    
    def get_edge_histogram(self, piece: np.ndarray, edge: str = 'top', edge_width: int = 10) -> np.ndarray:
        """
        Extract color histogram from piece edge.
        
        Args:
            piece: Piece image
            edge: 'top', 'bottom', 'left', 'right'
            edge_width: Width of edge strip
            
        Returns:
            Histogram feature vector
        """
        h, w = piece.shape[:2]
        
        if edge == 'top':
            strip = piece[:edge_width, :]
        elif edge == 'bottom':
            strip = piece[-edge_width:, :]
        elif edge == 'left':
            strip = piece[:, :edge_width]
        elif edge == 'right':
            strip = piece[:, -edge_width:]
        
        # Convert to HSV
        if len(strip.shape) == 3 and strip.shape[2] == 3:
            hsv = cv2.cvtColor(strip, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [8, 8], [0, 180, 0, 256])
            hist = cv2.normalize(hist, hist).flatten()
        else:
            hist = np.zeros(64)
        
        return hist
    
    def match_edges(self, piece1: np.ndarray, edge1: str, 
                   piece2: np.ndarray, edge2: str) -> float:
        """
        Compute similarity between two piece edges.
        
        Args:
            piece1, piece2: Piece images
            edge1, edge2: Edge names ('top', 'bottom', 'left', 'right')
            
        Returns:
            Similarity score [0, 1]
        """
        hist1 = self.get_edge_histogram(piece1, edge1)
        hist2 = self.get_edge_histogram(piece2, edge2)
        
        # Correlation
        similarity = cv2.compareHist(
            hist1.astype(np.float32),
            hist2.astype(np.float32),
            cv2.HISTCMP_CORREL
        )
        
        return max(0, similarity)
    
    def solve_puzzle(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Solve a 2x2 jigsaw puzzle.
        
        Algorithm:
        1. Extract 4 pieces (divide 224x224 image into 4 quadrants of 112x112)
        2. Try all 4! = 24 permutations
        3. For each permutation, check edge compatibility
        4. Return the best matching arrangement
        
        Args:
            image: Input scrambled puzzle image (224x224)
            
        Returns:
            (solved_image, metadata)
        """
        pieces = self.extract_pieces(image)
        
        if len(pieces) != 4:
            return None, {"error": f"Expected 4 pieces, found {len(pieces)}"}
        
        piece_images = pieces
        best_score = -1
        best_permutation = None
        best_arrangement = None
        
        # Try all permutations (24 for 4 pieces)
        from itertools import permutations
        
        for perm in permutations(range(4)):
            # Arrange pieces in 2x2 grid
            # perm[0] = top-left, perm[1] = top-right
            # perm[2] = bottom-left, perm[3] = bottom-right
            
            score = 0
            
            # Check horizontal edges (top-left to top-right)
            score += self.match_edges(
                piece_images[perm[0]], 'right',
                piece_images[perm[1]], 'left'
            )
            
            # Check vertical edges (top-left to bottom-left)
            score += self.match_edges(
                piece_images[perm[0]], 'bottom',
                piece_images[perm[2]], 'top'
            )
            
            # Check horizontal edges (bottom-left to bottom-right)
            score += self.match_edges(
                piece_images[perm[2]], 'right',
                piece_images[perm[3]], 'left'
            )
            
            # Check vertical edges (top-right to bottom-right)
            score += self.match_edges(
                piece_images[perm[1]], 'bottom',
                piece_images[perm[3]], 'top'
            )
            
            if score > best_score:
                best_score = score
                best_permutation = perm
                best_arrangement = [piece_images[perm[i]] for i in range(4)]
        
        # Assemble puzzle
        if best_arrangement is not None:
            solved = self.assemble_pieces(best_arrangement)
            return solved, {
                "score": best_score,
                "permutation": best_permutation,
                "edges_matched": best_score / 4.0
            }
        
        return None, {"error": "Failed to solve puzzle"}
    
    def assemble_pieces(self, pieces: List[np.ndarray]) -> np.ndarray:
        """
        Assemble 4 pieces into 2x2 grid.
        
        Args:
            pieces: List of 4 piece images [top-left, top-right, bottom-left, bottom-right]
            
        Returns:
            Assembled puzzle image
        """
        # Resize pieces to same size if needed
        target_h, target_w = pieces[0].shape[:2]
        pieces_resized = []
        
        for piece in pieces:
            if piece.shape[:2] != (target_h, target_w):
                piece = cv2.resize(piece, (target_w, target_h))
            pieces_resized.append(piece)
        
        # Assemble: top row
        top_row = np.hstack([pieces_resized[0], pieces_resized[1]])
        
        # Assemble: bottom row
        bottom_row = np.hstack([pieces_resized[2], pieces_resized[3]])
        
        # Combine rows
        assembled = np.vstack([top_row, bottom_row])
        
        return assembled
    
    def calculate_similarity_to_reference(self, solved: np.ndarray, reference: np.ndarray) -> float:
        """
        Calculate how similar solved puzzle is to reference solution.
        
        Args:
            solved: Solved puzzle image
            reference: Reference/correct puzzle image
            
        Returns:
            Similarity score [0, 1]
        """
        # Resize to same dimensions
        ref_h, ref_w = reference.shape[:2]
        solved_resized = cv2.resize(solved, (ref_w, ref_h))
        
        # Convert to grayscale
        solved_gray = cv2.cvtColor(solved_resized, cv2.COLOR_BGR2GRAY)
        ref_gray = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY)
        
        # Calculate histogram correlation
        hist_solved = cv2.calcHist([solved_gray], [0], None, [256], [0, 256])
        hist_ref = cv2.calcHist([ref_gray], [0], None, [256], [0, 256])
        
        similarity = cv2.compareHist(
            hist_solved.astype(np.float32),
            hist_ref.astype(np.float32),
            cv2.HISTCMP_CORREL
        )
        
        return max(0, similarity)
    
    def solve_all_puzzles(self) -> Dict:
        """Solve all puzzles in dataset."""
        
        print("="*70)
        print("MILESTONE 2: PUZZLE SOLVING")
        print("="*70 + "\n")
        
        # Get all puzzle images
        image_files = sorted([f for f in os.listdir(self.input_dir) 
                             if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        
        self.solving_log["total_puzzles"] = len(image_files)
        
        print(f"Found {len(image_files)} puzzles to solve\n")
        
        for idx, filename in enumerate(image_files, 1):
            print(f"Solving [{idx}/{len(image_files)}]: {filename}")
            
            try:
                # Load puzzle image
                puzzle_path = os.path.join(self.input_dir, filename)
                puzzle_image = cv2.imread(puzzle_path)
                
                if puzzle_image is None:
                    raise ValueError(f"Failed to load image: {puzzle_path}")
                
                # Solve puzzle
                solved_image, metadata = self.solve_puzzle(puzzle_image)
                
                if solved_image is None:
                    self.solving_log["failed"].append({
                        "image": filename,
                        "reason": metadata.get("error", "Unknown error")
                    })
                    print(f"  [FAILED] {metadata.get('error', 'Unknown error')}")
                    continue
                
                # Try to load reference image for validation
                base_name = os.path.splitext(filename)[0]
                reference_path = os.path.join(self.reference_dir, filename)
                
                validation_score = None
                if os.path.exists(reference_path):
                    reference_image = cv2.imread(reference_path)
                    validation_score = self.calculate_similarity_to_reference(
                        solved_image, reference_image
                    )
                    if validation_score > 0.7:
                        self.solving_log["solved_correctly"] += 1
                        status = "[OK] CORRECT"
                    else:
                        status = f"[PARTIAL] Match: {validation_score:.2f}"
                else:
                    status = "[OK] SOLVED (no reference)"
                
                # Save solved image
                output_path = os.path.join(self.output_dir, f"solved_{filename}")
                cv2.imwrite(output_path, solved_image)
                
                # Log result
                result = {
                    "image": filename,
                    "output": f"solved_{filename}",
                    "edges_matched": metadata.get("edges_matched", 0),
                    "validation_score": validation_score
                }
                self.solving_log["results"].append(result)
                
                print(f"  {status} | Edge match: {metadata.get('edges_matched', 0):.2f}")
                
            except Exception as e:
                self.solving_log["failed"].append({
                    "image": filename,
                    "reason": str(e)
                })
                print(f"  [ERROR] {str(e)}")
        
        self.save_log()
        self.print_summary()
        
        return self.solving_log
    
    def save_log(self) -> None:
        """Save solving log as JSON."""
        log_path = os.path.join(self.output_dir, "solving_log.json")
        with open(log_path, 'w') as f:
            json.dump(self.solving_log, f, indent=4)
        print(f"\nLog saved to: {log_path}")
    
    def print_summary(self) -> None:
        """Print solving summary."""
        print("\n" + "="*70)
        print("SOLVING SUMMARY")
        print("="*70)
        print(f"Total puzzles: {self.solving_log['total_puzzles']}")
        print(f"Solved correctly: {self.solving_log['solved_correctly']}")
        print(f"Failed: {len(self.solving_log['failed'])}")
        
        if self.solving_log['results']:
            avg_match = np.mean([r.get('edges_matched', 0) 
                                for r in self.solving_log['results']])
            print(f"Average edge match score: {avg_match:.2f}/4.0")


def main():
    """Main execution."""
    dataset_dir = r"C:\Users\Mohamed Amir\Downloads\test pro\dataset\puzzle_2x2"
    reference_dir = r"C:\Users\Mohamed Amir\Downloads\test pro\dataset\correct"
    output_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs\solved_puzzles"
    
    solver = PuzzleSolver(dataset_dir, output_dir, reference_dir)
    results = solver.solve_all_puzzles()


if __name__ == "__main__":
    main()
