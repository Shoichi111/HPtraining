#!/usr/bin/env python3
"""
Debug script to examine PDF structure and understand slide organization
"""

import PyPDF2
from pathlib import Path
import re

def analyze_pdf_structure(pdf_filename):
    """Analyze the structure of a facilitator guide PDF"""

    pdf_path = Path("data/facilitator-guides") / pdf_filename
    print(f"🔍 Analyzing structure of {pdf_filename}")
    print("=" * 60)

    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            print(f"📄 Total pages: {len(pdf_reader.pages)}")

            for page_num, page in enumerate(pdf_reader.pages[:5]):  # First 5 pages only
                print(f"\n--- PAGE {page_num + 1} ---")

                try:
                    page_text = page.extract_text()
                    if page_text:
                        # Show first 300 characters of each page
                        preview = page_text[:300].replace('\n', ' ')
                        print(f"Content preview: {preview}...")

                        # Look for patterns that might indicate slides
                        lines = page_text.split('\n')
                        print(f"Total lines: {len(lines)}")

                        # Show lines that might be headers or slide indicators
                        potential_headers = []
                        slide_numbers = []

                        for line in lines[:20]:  # First 20 lines
                            line = line.strip()
                            if line:
                                # Look for slide numbers
                                if re.search(r'\b(slide|SLIDE)\s*\d+', line, re.IGNORECASE):
                                    slide_numbers.append(line)
                                # Look for potential headers (short, capitalized lines)
                                elif 3 < len(line) < 50 and line[0].isupper():
                                    potential_headers.append(line)

                        if slide_numbers:
                            print(f"Slide indicators: {slide_numbers}")
                        if potential_headers:
                            print(f"Potential headers: {potential_headers[:3]}")

                        # Look for black line indicators or separators
                        separators = []
                        for line in lines:
                            if re.search(r'^[-_=]{3,}$', line.strip()) or '---' in line:
                                separators.append(line.strip())

                        if separators:
                            print(f"Found separators: {separators[:3]}")

                    else:
                        print("No text content extracted")

                except Exception as e:
                    print(f"Error extracting text from page {page_num + 1}: {e}")

    except Exception as e:
        print(f"Error opening PDF: {e}")

def analyze_all_guides():
    """Analyze all facilitator guide PDFs"""

    guide_files = [
        "Awareness.pdf",
        "Module 1.pdf",
        "Module 2.pdf",
        "Module 3.pdf",
        "Module 4.pdf"
    ]

    for guide_file in guide_files:
        analyze_pdf_structure(guide_file)
        print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    # Analyze just the Awareness.pdf first
    analyze_pdf_structure("Awareness.pdf")

    # Uncomment to analyze all guides
    # analyze_all_guides()