#!/usr/bin/env python
"""
Quick Start Demo Script
Demonstrates the complete ML pipeline from data generation to prediction
"""

import os
import sys

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def main():
    print_header("🎯 Cultural Attention Predictor - Quick Start Demo")
    
    # Step 1: Generate Data
    print_header("Step 1: Generating Sample Data")
    print("Running: python src/generate_data.py")
    os.system("python src/generate_data.py")
    
    # Step 2: Train Model
    print_header("Step 2: Training ML Model")
    print("Running: python src/train_model.py")
    os.system("python src/train_model.py")
    
    # Step 3: Make Predictions
    print_header("Step 3: Making Sample Predictions")
    print("Running: python src/predict.py")
    os.system("python src/predict.py")
    
    # Step 4: Instructions for Dashboard
    print_header("🎉 Setup Complete!")
    print("Your ML solution is ready to use!\n")
    print("Next Steps:")
    print("  1. Start the web dashboard:")
    print("     → python src/api.py")
    print("\n  2. Open your browser to:")
    print("     → http://localhost:5000")
    print("\n  3. Enter your metrics and get predictions!")
    print("\nFor detailed documentation, see USAGE_GUIDE.md")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
