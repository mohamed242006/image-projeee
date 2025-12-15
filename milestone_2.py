"""
MILESTONE 2: Edge Matching and Puzzle Assembly
===============================================
This module implements edge matching and puzzle piece assembly using:
- Shape Context descriptors (primary matching method)
- Curvature signatures (secondary validation)
- Color/texture strip matching (appearance-based confirmation)
- Distance-based matching to identify complementary edges
"""

import cv2
import numpy as np
import os
from pathlib import Path
from typing import Tuple, List, Dict, Optional
import json
from scipy.spatial.distance import cdist
from scipy import interpolate
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from datetime import datetime


class EdgeDescriptor:
    """Extract and describe puzzle piece edges."""
    
    @staticmethod
    def extract_edge_points(contour: np.ndarray, num_points: int = 100) -> np.ndarray:
        """
        Extract edge points from contour with uniform sampling.
        
        Args:
            contour: Input contour
            num_points: Number of points to extract
            
        Returns:
            Normalized edge points
        """
        # Calculate arc length
        perimeter = cv2.arcLength(contour, True)
        
        # Sample points uniformly along the contour
        edge_points = []
        for i in range(num_points):
            position = (i / num_points) * perimeter
            # Get point at this arc length
            distance_matrix = cv2.pointPolygonTest(contour, 
                                                   (int(position) % int(perimeter), 0), 
                                                   True)
        
        # Use contour approximation for cleaner edge
        approx = cv2.approxPolyDP(contour, 0.01 * perimeter, True)
        
        # Interpolate to get exact number of points
        points = approx.reshape(-1, 2).astype(np.float32)
        
        if len(points) < 3:
            return None
        
        # Create parameterized curve
        t = np.linspace(0, 1, len(points))
        t_new = np.linspace(0, 1, num_points)
        
        try:
            x_interp = interpolate.interp1d(t, points[:, 0], kind='cubic')(t_new)
            y_interp = interpolate.interp1d(t, points[:, 1], kind='cubic')(t_new)
            edge_points = np.column_stack([x_interp, y_interp])
        except:
            # Fallback to linear interpolation
            x_interp = np.interp(t_new, t, points[:, 0])
            y_interp = np.interp(t_new, t, points[:, 1])
            edge_points = np.column_stack([x_interp, y_interp])
        
        return edge_points
    
    @staticmethod
    def compute_shape_context(edge_points: np.ndarray, 
                             num_bins_r: int = 5, 
                             num_bins_theta: int = 12) -> np.ndarray:
        """
        Compute Shape Context descriptor (rotation-invariant).
        
        Args:
            edge_points: Sampled edge points
            num_bins_r: Number of radial bins
            num_bins_theta: Number of angular bins
            
        Returns:
            Shape context histogram
        """
        if edge_points is None or len(edge_points) < 3:
            return None
        
        # Compute pairwise distances and angles
        n_points = len(edge_points)
        log_r_max = np.log(np.sqrt(2))  # Max distance in normalized space
        
        shape_context = np.zeros((n_points, num_bins_r * num_bins_theta))
        
        for i in range(n_points):
            # Compute vectors from point i to all other points
            deltas = edge_points - edge_points[i]
            distances = np.sqrt(np.sum(deltas ** 2, axis=1))
            angles = np.arctan2(deltas[:, 1], deltas[:, 0])
            
            # Normalize distances
            distances_nonzero = distances[distances > 0]
            if len(distances_nonzero) == 0:
                continue
            
            mean_dist = np.mean(distances_nonzero)
            log_distances = np.log(distances / mean_dist + 1e-8)
            
            # Bin into histogram
            r_bins = np.digitize(log_distances, 
                                np.linspace(-log_r_max, log_r_max, num_bins_r))
            theta_bins = np.digitize(angles, 
                                    np.linspace(-np.pi, np.pi, num_bins_theta))
            
            # Create histogram indices
            valid_indices = (distances > 0)
            r_bins = r_bins[valid_indices] - 1
            theta_bins = theta_bins[valid_indices] - 1
            
            r_bins = np.clip(r_bins, 0, num_bins_r - 1)
            theta_bins = np.clip(theta_bins, 0, num_bins_theta - 1)
            
            hist_indices = r_bins * num_bins_theta + theta_bins
            
            # Accumulate histogram
            for idx in hist_indices:
                shape_context[i, idx] += 1
        
        # Normalize
        shape_context = shape_context / (np.sum(shape_context, axis=1, keepdims=True) + 1e-8)
        
        return shape_context
    
    @staticmethod
    def compute_curvature_signature(edge_points: np.ndarray, 
                                   window_size: int = 5) -> np.ndarray:
        """
        Compute curvature signature along edge (rotation and scale invariant).
        
        Args:
            edge_points: Sampled edge points
            window_size: Window for curvature computation
            
        Returns:
            Curvature signature
        """
        if edge_points is None or len(edge_points) < window_size:
            return None
        
        n_points = len(edge_points)
        curvature = np.zeros(n_points)
        
        # Compute curvature at each point
        for i in range(window_size, n_points - window_size):
            # Get three consecutive points
            p1 = edge_points[i - window_size]
            p2 = edge_points[i]
            p3 = edge_points[i + window_size]
            
            # Compute vectors
            v1 = p2 - p1
            v2 = p3 - p2
            
            # Compute curvature (using cross product)
            cross = v1[0] * v2[1] - v1[1] * v2[0]
            d1 = np.sqrt(np.sum(v1 ** 2))
            d2 = np.sqrt(np.sum(v2 ** 2))
            
            if d1 > 0 and d2 > 0:
                curvature[i] = cross / (d1 * d2)
        
        # Normalize curvature
        curvature = (curvature - np.mean(curvature)) / (np.std(curvature) + 1e-8)
        
        return curvature
    
    @staticmethod
    def extract_edge_strip(image: np.ndarray, 
                          contour: np.ndarray, 
                          strip_width: int = 20) -> Optional[np.ndarray]:
        """
        Extract color/texture strip from edge region.
        
        Args:
            image: Original image
            contour: Piece contour
            strip_width: Width of strip to extract
            
        Returns:
            Edge appearance descriptor
        """
        if image is None or contour is None:
            return None
        
        # Create mask for piece
        mask = np.zeros(image.shape[:2], dtype=np.uint8)
        cv2.drawContours(mask, [contour], 0, 255, -1)
        
        # Dilate to get edge strip
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                          (strip_width, strip_width))
        dilated = cv2.dilate(mask, kernel, iterations=1)
        edge_mask = cv2.subtract(dilated, mask)
        
        # Extract strip from image
        strip = cv2.bitwise_and(image, image, mask=edge_mask)
        
        # Convert to HSV for color information
        if len(strip.shape) == 3 and strip.shape[2] == 3:
            hsv_strip = cv2.cvtColor(strip, cv2.COLOR_BGR2HSV)
            # Compute histogram of HSV
            hist = cv2.calcHist([hsv_strip], [0, 1, 2], edge_mask, 
                               [8, 8, 8], [0, 180, 0, 256, 0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            return hist
        
        return None


class PuzzleEdgeMatcher:
    """Match and assemble puzzle pieces."""
    
    def __init__(self, milestone1_output_dir: str, output_dir: str):
        """
        Initialize edge matcher.
        
        Args:
            milestone1_output_dir: Directory with Milestone 1 outputs
            output_dir: Directory to save matching results
        """
        self.milestone1_dir = milestone1_output_dir
        self.output_dir = output_dir
        self.segmented_dir = None
        self.contour_dir = None
        self.matches = []
        self.edge_descriptors = {}
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Find segmented and contour directories
        for folder in os.listdir(milestone1_output_dir):
            if "segmented" in folder:
                self.segmented_dir = os.path.join(milestone1_output_dir, folder)
            if "contours" in folder:
                self.contour_dir = os.path.join(milestone1_output_dir, folder)
    
    def load_segmented_pieces(self) -> Dict[str, np.ndarray]:
        """Load all segmented piece images."""
        pieces = {}
        
        if self.segmented_dir is None:
            print("Segmented directory not found!")
            return pieces
        
        for filename in os.listdir(self.segmented_dir):
            if filename.endswith('.png'):
                piece_path = os.path.join(self.segmented_dir, filename)
                piece = cv2.imread(piece_path)
                if piece is not None:
                    pieces[filename] = piece
        
        print(f"Loaded {len(pieces)} segmented pieces")
        return pieces
    
    def extract_piece_edges(self, piece: np.ndarray) -> List[np.ndarray]:
        """Extract contours/edges from piece image."""
        gray = cv2.cvtColor(piece, cv2.COLOR_BGR2GRAY)
        
        # Threshold to find piece boundaries
        _, binary = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
        
        # Extract contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_NONE)
        
        return contours
    
    def describe_piece(self, piece: np.ndarray, piece_id: str) -> Dict:
        """
        Create comprehensive edge description for a piece.
        
        Args:
            piece: Piece image
            piece_id: Identifier for piece
            
        Returns:
            Descriptors dictionary
        """
        if piece is None:
            return None
        
        contours = self.extract_piece_edges(piece)
        
        if len(contours) == 0:
            return None
        
        # Use largest contour
        main_contour = max(contours, key=cv2.contourArea)
        
        # Extract edge features
        edge_points = EdgeDescriptor.extract_edge_points(main_contour, num_points=100)
        
        if edge_points is None:
            return None
        
        shape_context = EdgeDescriptor.compute_shape_context(edge_points)
        curvature = EdgeDescriptor.compute_curvature_signature(edge_points)
        color_hist = EdgeDescriptor.extract_edge_strip(piece, main_contour)
        
        descriptor = {
            "piece_id": piece_id,
            "contour": main_contour,
            "edge_points": edge_points,
            "shape_context": shape_context,
            "curvature": curvature,
            "color_histogram": color_hist,
            "contour_area": cv2.contourArea(main_contour)
        }
        
        return descriptor
    
    def compute_edge_similarity(self, desc1: Dict, desc2: Dict, 
                               weights: Dict = None) -> float:
        """
        Compute similarity between two piece edges using multiple metrics.
        
        Args:
            desc1, desc2: Edge descriptors
            weights: Weighting of different features
            
        Returns:
            Similarity score (0-1, where 1 is perfect match)
        """
        if desc1 is None or desc2 is None:
            return 0.0
        
        if weights is None:
            weights = {
                "shape_context": 0.60,  # Primary
                "curvature": 0.25,       # Secondary
                "color": 0.15            # Appearance
            }
        
        similarity_scores = {}
        
        # 1. Shape Context Similarity (primary)
        if (desc1["shape_context"] is not None and 
            desc2["shape_context"] is not None):
            
            # Chi-squared distance
            sc1 = desc1["shape_context"].mean(axis=0)
            sc2 = desc2["shape_context"].mean(axis=0)
            
            chi_sq = np.sum((sc1 - sc2) ** 2 / (sc1 + sc2 + 1e-8))
            shape_sim = np.exp(-chi_sq)
            similarity_scores["shape_context"] = shape_sim
        else:
            similarity_scores["shape_context"] = 0.0
        
        # 2. Curvature Signature Similarity (secondary)
        if (desc1["curvature"] is not None and 
            desc2["curvature"] is not None):
            
            # Normalize and compare
            curv1 = desc1["curvature"]
            curv2 = desc2["curvature"]
            
            # Inverse of Euclidean distance
            dist = np.sqrt(np.sum((curv1 - curv2) ** 2)) / len(curv1)
            curv_sim = np.exp(-dist)
            similarity_scores["curvature"] = curv_sim
        else:
            similarity_scores["curvature"] = 0.0
        
        # 3. Color/Texture Similarity (appearance)
        if (desc1["color_histogram"] is not None and 
            desc2["color_histogram"] is not None):
            
            # Histogram correlation
            hist1 = desc1["color_histogram"]
            hist2 = desc2["color_histogram"]
            
            color_sim = cv2.compareHist(hist1.astype(np.float32), 
                                       hist2.astype(np.float32), 
                                       cv2.HISTCMP_CORREL)
            similarity_scores["color"] = max(0, color_sim)
        else:
            similarity_scores["color"] = 0.0
        
        # Weighted combination
        total_sim = (weights["shape_context"] * similarity_scores.get("shape_context", 0) +
                    weights["curvature"] * similarity_scores.get("curvature", 0) +
                    weights["color"] * similarity_scores.get("color", 0))
        
        return min(1.0, max(0.0, total_sim))
    
    def find_matches(self, pieces: Dict[str, np.ndarray], 
                    threshold: float = 0.65) -> List[Dict]:
        """
        Find matching edges between all piece pairs.
        
        Args:
            pieces: Dictionary of piece images
            threshold: Minimum similarity for match
            
        Returns:
            List of matches
        """
        print(f"Describing {len(pieces)} pieces...")
        
        # Describe all pieces
        descriptors = {}
        for piece_id, piece in pieces.items():
            desc = self.describe_piece(piece, piece_id)
            if desc is not None:
                descriptors[piece_id] = desc
        
        print(f"Successfully described {len(descriptors)} pieces")
        
        # Find matches
        print(f"Finding matches (threshold={threshold})...")
        matches = []
        piece_ids = list(descriptors.keys())
        
        for i in range(len(piece_ids)):
            for j in range(i + 1, len(piece_ids)):
                piece_id1 = piece_ids[i]
                piece_id2 = piece_ids[j]
                
                similarity = self.compute_edge_similarity(
                    descriptors[piece_id1], 
                    descriptors[piece_id2]
                )
                
                if similarity >= threshold:
                    match = {
                        "piece1": piece_id1,
                        "piece2": piece_id2,
                        "similarity": similarity,
                        "descriptor1": descriptors[piece_id1],
                        "descriptor2": descriptors[piece_id2]
                    }
                    matches.append(match)
        
        # Sort by similarity
        matches.sort(key=lambda x: x["similarity"], reverse=True)
        
        self.matches = matches
        return matches
    
    def visualize_matches(self, pieces: Dict[str, np.ndarray], 
                         matches: List[Dict], 
                         num_top_matches: int = 10) -> None:
        """
        Visualize top matching pairs.
        
        Args:
            pieces: Dictionary of piece images
            matches: List of matches
            num_top_matches: Number of top matches to visualize
        """
        print(f"Visualizing top {min(num_top_matches, len(matches))} matches...")
        
        for idx, match in enumerate(matches[:num_top_matches]):
            piece1_id = match["piece1"]
            piece2_id = match["piece2"]
            similarity = match["similarity"]
            
            if piece1_id not in pieces or piece2_id not in pieces:
                continue
            
            piece1 = pieces[piece1_id]
            piece2 = pieces[piece2_id]
            
            # Create visualization
            fig, axes = plt.subplots(1, 3, figsize=(15, 5))
            fig.suptitle(f"Match #{idx+1}: Similarity = {similarity:.4f}", 
                        fontsize=12, fontweight='bold')
            
            # Piece 1
            axes[0].imshow(cv2.cvtColor(piece1, cv2.COLOR_BGR2RGB))
            axes[0].set_title(f"Piece 1: {piece1_id}")
            axes[0].axis('off')
            
            # Piece 2
            axes[1].imshow(cv2.cvtColor(piece2, cv2.COLOR_BGR2RGB))
            axes[1].set_title(f"Piece 2: {piece2_id}")
            axes[1].axis('off')
            
            # Composite
            h1, w1 = piece1.shape[:2]
            h2, w2 = piece2.shape[:2]
            
            # Resize for display
            max_h = max(h1, h2)
            piece1_resized = cv2.resize(piece1, 
                                       (int(w1 * max_h / h1), max_h))
            piece2_resized = cv2.resize(piece2, 
                                       (int(w2 * max_h / h2), max_h))
            
            composite = np.hstack([piece1_resized, piece2_resized])
            axes[2].imshow(cv2.cvtColor(composite, cv2.COLOR_BGR2RGB))
            axes[2].set_title(f"Match Visualization")
            axes[2].axis('off')
            
            # Draw connecting line between centers
            center1_x = piece1_resized.shape[1] // 2
            center2_x = piece1_resized.shape[1] + piece2_resized.shape[1] // 2
            center_y = max_h // 2
            
            plt.savefig(os.path.join(self.output_dir, 
                                    f"match_{idx+1:02d}_similarity_{similarity:.3f}.png"),
                       dpi=150, bbox_inches='tight')
            plt.close()
        
        print(f"Visualizations saved to {self.output_dir}")
    
    def save_match_report(self, matches: List[Dict]) -> None:
        """Save detailed match report."""
        report_path = os.path.join(self.output_dir, "matches_report.json")
        
        # Convert non-serializable objects
        report = {
            "total_matches": len(matches),
            "matches": []
        }
        
        for match in matches:
            report["matches"].append({
                "piece1": match["piece1"],
                "piece2": match["piece2"],
                "similarity": float(match["similarity"])
            })
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=4)
        
        print(f"Match report saved to {report_path}")
    
    def run_matching_pipeline(self, threshold: float = 0.65) -> Dict:
        """
        Run complete matching pipeline.
        
        Args:
            threshold: Minimum similarity threshold
            
        Returns:
            Matching results
        """
        print("="*60)
        print("MILESTONE 2: EDGE MATCHING AND ASSEMBLY")
        print("="*60 + "\n")
        
        # Load pieces
        pieces = self.load_segmented_pieces()
        if len(pieces) == 0:
            print("No segmented pieces found!")
            return None
        
        # Find matches
        matches = self.find_matches(pieces, threshold=threshold)
        
        print(f"\nFound {len(matches)} matching pairs")
        
        if len(matches) > 0:
            print(f"Top match similarity: {matches[0]['similarity']:.4f}")
            
            # Visualize matches
            self.visualize_matches(pieces, matches, num_top_matches=10)
            
            # Save report
            self.save_match_report(matches)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_pieces": len(pieces),
            "total_matches": len(matches),
            "threshold": threshold,
            "top_matches": [
                {
                    "piece1": m["piece1"],
                    "piece2": m["piece2"],
                    "similarity": float(m["similarity"])
                }
                for m in matches[:10]
            ]
        }
        
        return result


def main():
    """Main execution function."""
    milestone1_output = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1_outputs"
    output_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_2_outputs"
    
    # Create matcher
    matcher = PuzzleEdgeMatcher(milestone1_output, output_dir)
    
    # Run matching pipeline
    results = matcher.run_matching_pipeline(threshold=0.65)
    
    if results:
        print("\n" + "="*60)
        print("MATCHING RESULTS")
        print("="*60)
        print(f"Total pieces analyzed: {results['total_pieces']}")
        print(f"Total matches found: {results['total_matches']}")
        print(f"Similarity threshold: {results['threshold']}")
        
        if results['top_matches']:
            print("\nTop 5 Matches:")
            for idx, match in enumerate(results['top_matches'][:5], 1):
                print(f"  {idx}. {match['piece1']} <-> {match['piece2']}: "
                     f"{match['similarity']:.4f}")


if __name__ == "__main__":
    main()
