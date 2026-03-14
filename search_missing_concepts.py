#!/usr/bin/env python3
"""
Search for the 3 missing HP concepts using various search terms and patterns
"""

import PyPDF2
from pathlib import Path
import re

def search_pdfs_for_terms():
    """Search all HP theory PDFs for the missing concepts using broader search terms"""

    print("🔍 Searching for Missing HP Concepts in PDFs")
    print("=" * 70)

    # Search terms for each concept (including variations and synonyms)
    search_terms = {
        "resident pathogens": [
            "resident pathogen", "resident pathogens",
            "pathogen", "pathogens", "dormant condition",
            "hidden weakness", "endemic problem"
        ],
        "system-induced error": [
            "system induced error", "system-induced error", "system induced",
            "system error", "design induced", "system design",
            "system failure", "design flaw", "system weakness"
        ],
        "swiss cheese model": [
            "swiss cheese", "cheese model", "reason model", "reason's model",
            "defensive layers", "multiple barriers", "barrier model",
            "defense layers", "holes in defense"
        ]
    }

    pdf_path = Path("data/knowledge-base")
    pdf_files = list(pdf_path.glob("*.pdf"))

    print(f"📚 Searching {len(pdf_files)} PDF files...")
    print()

    for concept, terms in search_terms.items():
        print(f"🔍 Searching for: {concept.upper()}")
        print("-" * 50)

        found_in_files = []

        for pdf_file in pdf_files:
            try:
                with open(pdf_file, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)

                    for page_num, page in enumerate(pdf_reader.pages):
                        try:
                            page_text = page.extract_text().lower()

                            for term in terms:
                                if term.lower() in page_text:
                                    # Extract context around the term
                                    lines = page_text.split('\n')
                                    for line in lines:
                                        if term.lower() in line:
                                            # Get surrounding context
                                            context = line.strip()
                                            if len(context) > 200:
                                                context = context[:200] + "..."

                                            result = {
                                                'file': pdf_file.name,
                                                'page': page_num + 1,
                                                'term': term,
                                                'context': context
                                            }
                                            found_in_files.append(result)
                                            break

                                    if found_in_files and found_in_files[-1]['term'] == term:
                                        break  # Found this term, move to next

                        except Exception as e:
                            continue  # Skip problematic pages

            except Exception as e:
                print(f"   ⚠️  Error reading {pdf_file.name}: {e}")
                continue

        if found_in_files:
            print(f"   ✅ Found {len(found_in_files)} references:")
            for result in found_in_files[:3]:  # Show first 3 matches
                print(f"      📄 {result['file']} (page {result['page']})")
                print(f"      🔍 Term: '{result['term']}'")
                print(f"      📝 Context: {result['context']}")
                print()
        else:
            print(f"   ❌ No references found")

        print()

if __name__ == "__main__":
    search_pdfs_for_terms()