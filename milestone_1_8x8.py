"""
MILESTONE 1: Image Preprocessing Pipeline for 8x8 Jigsaw Puzzles
==================================================================
This module implements a comprehensive image preprocessing pipeline to prepare
8x8 jigsaw puzzle piece images for analysis and matching. The pipeline includes:
- Image loading and normalization
- Edge enhancement using multiple techniques
- Background removal
- Contour extraction
- Individual piece segmentation

8x8 Configuration: 224x224 images with 64 pieces (28x28 per piece)
"""

import cv2
import numpy as np
import os
from pathlib import Path
import matplotlib.pyplot as plt
from typing import Tuple, List, Dict
import json
from datetime import datetime


class JigsawPuzzlePreprocessor8x8:
    """
    Preprocesses 8x8 jigsaw puzzle piece images for edge matching analysis.
    """
    
    def __init__(self, input_dir: str, output_dir: str, puzzle_size: str = "puzzle_8x8"):
        """
        Initialize the preprocessor for 8x8 puzzles.
        
        Args:
            input_dir: Path to input dataset directory
            output_dir: Path to save processed images
            puzzle_size: Puzzle size folder name
        """
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.puzzle_size = puzzle_size
        self.preprocessing_log = {
            "timestamp": datetime.now().isoformat(),
            "puzzle_size": puzzle_size,
            "images_processed": 0,
            "techniques_applied": [],
            "failure_cases": []
        }
        
        # Create output subdirectories
        self.enhanced_dir = os.path.join(output_dir, f"{puzzle_size}_enhanced")
        self.segmented_dir = os.path.join(output_dir, f"{puzzle_size}_segmented")
        self.contour_dir = os.path.join(output_dir, f"{puzzle_size}_contours")
        
        for dir_path in [self.enhanced_dir, self.segmented_dir, self.contour_dir]:
            os.makedirs(dir_path, exist_ok=True)
    
    def load_image(self, image_path: str) -> np.ndarray:
        """Load image from file."""
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")
        return img
    
    def clahe_enhancement(self, gray_img: np.ndarray) -> np.ndarray:
        """
        Apply Contrast Limited Adaptive Histogram Equalization (CLAHE).
        Enhances local contrast without over-amplifying noise.
        """
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray_img)
        return enhanced
    
    def bilateral_filter(self, img: np.ndarray) -> np.ndarray:
        """
        Apply bilateral filtering to reduce noise while preserving edges.
        """
        filtered = cv2.bilateralFilter(img, 9, 75, 75)
        return filtered
    
    def morphological_operations(self, binary_img: np.ndarray) -> np.ndarray:
        """
        Apply morphological operations (opening and closing) to clean up binary image.
        """
        # Create kernel
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        
        # Opening: erosion followed by dilation (removes small noise)
        opened = cv2.morphologyEx(binary_img, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Closing: dilation followed by erosion (fills small holes)
        closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        return closed
    
    def edge_detection_canny(self, gray_img: np.ndarray, 
                            threshold1: int = 50, 
                            threshold2: int = 150) -> np.ndarray:
        """
        Apply Canny edge detection.
        """
        edges = cv2.Canny(gray_img, threshold1, threshold2)
        return edges
    
    def edge_detection_sobel(self, gray_img: np.ndarray) -> np.ndarray:
        """
        Apply Sobel edge detection for better gradient information.
        """
        sobelx = cv2.Sobel(gray_img, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray_img, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate magnitude
        magnitude = np.sqrt(sobelx**2 + sobely**2)
        magnitude = np.uint8(255 * magnitude / np.max(magnitude))
        
        return magnitude
    
    def laplacian_enhancement(self, gray_img: np.ndarray) -> np.ndarray:
        """
        Apply Laplacian filtering to enhance edges.
        """
        laplacian = cv2.Laplacian(gray_img, cv2.CV_64F)
        laplacian = np.uint8(np.absolute(laplacian))
        return laplacian
    
    def threshold_otsu(self, gray_img: np.ndarray) -> Tuple[np.ndarray, int]:
        """
        Apply Otsu's automatic thresholding.
        """
        _, binary = cv2.threshold(gray_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return binary
    
    def threshold_adaptive(self, gray_img: np.ndarray) -> np.ndarray:
        """
        Apply adaptive thresholding for varying lighting conditions.
        """
        binary = cv2.adaptiveThreshold(gray_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 11, 2)
        return binary
    
    def extract_contours(self, binary_img: np.ndarray) -> List[np.ndarray]:
        """
        Extract contours from binary image.
        """
        contours, _ = cv2.findContours(binary_img, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_NONE)
        
        # Filter contours by area to remove noise
        min_area = 500
        significant_contours = [cnt for cnt in contours 
                               if cv2.contourArea(cnt) > min_area]
        
        return significant_contours
    
    def preprocess_image(self, image_path: str) -> Dict:
        """
        Apply complete preprocessing pipeline to single image.
        """
        try:
            # Load image
            img = self.load_image(image_path)
            original = img.copy()
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Step 1: Bilateral filtering for edge-preserving noise reduction
            bilateral = self.bilateral_filter(gray)
            
            # Step 2: CLAHE enhancement for local contrast
            enhanced = self.clahe_enhancement(bilateral)
            
            # Step 3: Edge detection - combine Canny and Sobel
            canny_edges = self.edge_detection_canny(enhanced, 50, 150)
            sobel_edges = self.edge_detection_sobel(enhanced)
            
            # Combine edge detections (OR operation)
            combined_edges = cv2.bitwise_or(canny_edges, sobel_edges)
            
            # Step 4: Morphological operations to clean up edges
            cleaned_edges = self.morphological_operations(combined_edges)
            
            # Step 5: Adaptive thresholding for binary image
            binary = self.threshold_adaptive(enhanced)
            cleaned_binary = self.morphological_operations(binary)
            
            # Step 6: Extract contours
            contours = self.extract_contours(cleaned_binary)
            
            # Create visualization with contours
            contour_img = original.copy()
            cv2.drawContours(contour_img, contours, -1, (0, 255, 0), 2)
            
            result = {
                "image_path": image_path,
                "original": original,
                "gray": gray,
                "bilateral": bilateral,
                "enhanced": enhanced,
                "canny_edges": canny_edges,
                "sobel_edges": sobel_edges,
                "combined_edges": combined_edges,
                "cleaned_edges": cleaned_edges,
                "binary": cleaned_binary,
                "contours": contours,
                "contour_visualization": contour_img,
                "num_contours": len(contours)
            }
            
            return result
            
        except Exception as e:
            self.preprocessing_log["failure_cases"].append({
                "image": image_path,
                "error": str(e)
            })
            print(f"Error processing {image_path}: {str(e)}")
            return None
    
    def save_processed_outputs(self, result: Dict, filename: str) -> None:
        """
        Save all processed outputs for an image.
        """
        if result is None:
            return
        
        base_name = os.path.splitext(filename)[0]
        
        # Save enhanced image
        enhanced_path = os.path.join(self.enhanced_dir, f"{base_name}_enhanced.png")
        cv2.imwrite(enhanced_path, result["enhanced"])
        
        # Save edge detection results
        edges_path = os.path.join(self.enhanced_dir, f"{base_name}_edges.png")
        cv2.imwrite(edges_path, result["cleaned_edges"])
        
        # Save binary image
        binary_path = os.path.join(self.enhanced_dir, f"{base_name}_binary.png")
        cv2.imwrite(binary_path, result["binary"])
        
        # Save contour visualization
        contour_path = os.path.join(self.contour_dir, f"{base_name}_contours.png")
        cv2.imwrite(contour_path, result["contour_visualization"])
        
        # Save individual segmented pieces
        self.save_segmented_pieces(result, base_name)
    
    def save_segmented_pieces(self, result: Dict, base_name: str) -> None:
        """
        Extract and save individual puzzle pieces as separate images.
        """
        contours = result["contours"]
        original = result["original"]
        
        for idx, contour in enumerate(contours):
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            
            # Add padding
            padding = 10
            x = max(0, x - padding)
            y = max(0, y - padding)
            w = min(original.shape[1] - x, w + 2 * padding)
            h = min(original.shape[0] - y, h + 2 * padding)
            
            # Extract piece
            piece = original[y:y+h, x:x+w].copy()
            
            # Create mask for the piece
            mask = np.zeros((h, w), dtype=np.uint8)
            contour_adj = contour - [x, y]
            cv2.drawContours(mask, [contour_adj], 0, 255, -1)
            
            # Apply mask to piece
            piece_masked = cv2.bitwise_and(piece, piece, mask=mask)
            
            # Save piece
            piece_path = os.path.join(self.segmented_dir, 
                                     f"{base_name}_piece_{idx:02d}.png")
            cv2.imwrite(piece_path, piece_masked)
    
    def process_dataset(self, max_images: int = None) -> Dict:
        """
        Process all images in the dataset.
        
        Args:
            max_images: Maximum number of images to process (None for all)
        """
        print(f"Processing dataset: {self.puzzle_size}")
        print(f"Input directory: {self.input_dir}")
        print(f"Output directory: {self.output_dir}\n")
        
        if not os.path.exists(self.input_dir):
            print(f"Error: Input directory not found: {self.input_dir}")
            return None
        
        # Get all image files (PNG or JPG)
        image_files = [f for f in os.listdir(self.input_dir) 
                      if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        
        # Limit if specified
        if max_images is not None:
            image_files = image_files[:max_images]
        
        print(f"Found {len(image_files)} images to process\n")
        
        for idx, filename in enumerate(image_files, 1):
            print(f"Processing [{idx}/{len(image_files)}]: {filename}")
            
            image_path = os.path.join(self.input_dir, filename)
            result = self.preprocess_image(image_path)
            
            if result is not None:
                self.save_processed_outputs(result, filename)
                self.preprocessing_log["images_processed"] += 1
                print(f"  [OK] Processed successfully ({result['num_contours']} contours found)")
            else:
                print(f"  [FAIL] Failed to process")
        
        self.preprocessing_log["techniques_applied"] = [
            "Bilateral Filtering (edge-preserving noise reduction)",
            "CLAHE Enhancement (local contrast enhancement)",
            "Canny Edge Detection",
            "Sobel Edge Detection",
            "Morphological Operations (opening & closing)",
            "Adaptive Thresholding",
            "Contour Extraction"
        ]
        
        self.save_log()
        
        return self.preprocessing_log
    
    def save_log(self) -> None:
        """Save preprocessing log."""
        log_path = os.path.join(self.output_dir, "preprocessing_log_8x8.json")
        with open(log_path, 'w') as f:
            json.dump(self.preprocessing_log, f, indent=4)
        print(f"\nLog saved to: {log_path}")
    
    def create_before_after_visualization(self, num_samples: int = 3) -> None:
        """
        Create before/after visualizations for report.
        """
        image_files = [f for f in os.listdir(self.input_dir) 
                      if f.lower().endswith(('.jpg', '.png'))][:num_samples]
        
        for filename in image_files:
            image_path = os.path.join(self.input_dir, filename)
            result = self.preprocess_image(image_path)
            
            if result is None:
                continue
            
            # Create figure
            fig, axes = plt.subplots(2, 4, figsize=(15, 8))
            fig.suptitle(f"Preprocessing Pipeline (8x8): {filename}", fontsize=14, fontweight='bold')
            
            # Row 1
            axes[0, 0].imshow(cv2.cvtColor(result["original"], cv2.COLOR_BGR2RGB))
            axes[0, 0].set_title("Original")
            axes[0, 0].axis('off')
            
            axes[0, 1].imshow(result["gray"], cmap='gray')
            axes[0, 1].set_title("Grayscale")
            axes[0, 1].axis('off')
            
            axes[0, 2].imshow(result["bilateral"], cmap='gray')
            axes[0, 2].set_title("Bilateral Filtered")
            axes[0, 2].axis('off')
            
            axes[0, 3].imshow(result["enhanced"], cmap='gray')
            axes[0, 3].set_title("CLAHE Enhanced")
            axes[0, 3].axis('off')
            
            # Row 2
            axes[1, 0].imshow(result["canny_edges"], cmap='gray')
            axes[1, 0].set_title("Canny Edges")
            axes[1, 0].axis('off')
            
            axes[1, 1].imshow(result["sobel_edges"], cmap='gray')
            axes[1, 1].set_title("Sobel Edges")
            axes[1, 1].axis('off')
            
            axes[1, 2].imshow(result["cleaned_edges"], cmap='gray')
            axes[1, 2].set_title("Cleaned Edges")
            axes[1, 2].axis('off')
            
            axes[1, 3].imshow(cv2.cvtColor(result["contour_visualization"], cv2.COLOR_BGR2RGB))
            axes[1, 3].set_title(f"Contours ({result['num_contours']})")
            axes[1, 3].axis('off')
            
            plt.tight_layout()
            
            # Save figure
            vis_filename = os.path.splitext(filename)[0]
            vis_path = os.path.join(self.output_dir, 
                                   f"{vis_filename}_visualization_8x8.png")
            plt.savefig(vis_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"Visualization saved: {vis_path}")


def main():
    """Main execution function."""
    # Dataset paths
    input_dir = r"C:\Users\Mohamed Amir\Downloads\Gravity Falls\puzzle_8x8"
    output_dir = r"C:\Users\Mohamed Amir\Downloads\new-image-project\milestone_1_outputs"
    
    # Create preprocessor
    preprocessor = JigsawPuzzlePreprocessor8x8(
        input_dir=input_dir,
        output_dir=output_dir,
        puzzle_size="puzzle_8x8"
    )
    
    # Process dataset
    log = preprocessor.process_dataset()
    
    # Create visualizations
    print("\nCreating before/after visualizations...")
    preprocessor.create_before_after_visualization(num_samples=5)
    
    print("\n" + "="*60)
    print("MILESTONE 1 PREPROCESSING (8x8) COMPLETE")
    print("="*60)
    print(f"Images processed: {log['images_processed']}")
    print(f"Output directory: {output_dir}")
    print(f"Failure cases: {len(log['failure_cases'])}")
    print("\nTechniques applied:")
    for technique in log['techniques_applied']:
        print(f"  - {technique}")


if __name__ == "__main__":
    main()
