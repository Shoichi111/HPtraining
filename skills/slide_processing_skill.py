#!/usr/bin/env python3
"""
Slide Processing Skill - Extracts slides and facilitator notes from PDF facilitator guides
"""

import PyPDF2
import re
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import json

@dataclass
class SlideData:
    """Data structure for a single slide and its facilitator notes"""
    slide_number: int
    module: str
    header: str
    slide_content: str
    facilitator_notes: str
    sequence_position: int
    page_numbers: List[int]
    extraction_metadata: Dict

class SlideProcessingSkill:
    def __init__(self, facilitator_guides_path: str = "data/facilitator-guides"):
        self.guides_path = Path(facilitator_guides_path)
        self.extracted_slides = []

    def extract_slides_from_guide(self, pdf_filename: str) -> List[SlideData]:
        """Extract all slides from a specific facilitator guide PDF"""

        pdf_path = self.guides_path / pdf_filename
        if not pdf_path.exists():
            raise FileNotFoundError(f"Facilitator guide not found: {pdf_path}")

        print(f"🔄 Processing facilitator guide: {pdf_filename}")

        try:
            # Extract raw text from PDF
            raw_text = self._extract_pdf_text(pdf_path)

            # Identify slide boundaries using black lines and structure
            slide_sections = self._identify_slide_boundaries(raw_text, pdf_filename)

            # Parse each slide section
            slides = []
            for i, section in enumerate(slide_sections):
                slide_data = self._parse_slide_section(section, pdf_filename, i + 1)
                if slide_data:
                    slides.append(slide_data)

            print(f"✅ Extracted {len(slides)} slides from {pdf_filename}")
            return slides

        except Exception as e:
            print(f"❌ Error processing {pdf_filename}: {str(e)}")
            raise

    def _extract_pdf_text(self, pdf_path: Path) -> str:
        """Extract text content from PDF with page markers"""

        content = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            content += f"\n--- PAGE {page_num + 1} ---\n{page_text}\n"
                    except Exception as e:
                        print(f"      ⚠️  Error reading page {page_num + 1}: {str(e)}")
                        continue

        except Exception as e:
            print(f"      ❌ Failed to open PDF: {str(e)}")
            raise

        return content

    def _identify_slide_boundaries(self, content: str, module_name: str) -> List[Dict]:
        """Identify slide boundaries using 'Slide X' patterns from facilitator guides"""

        # Find all slide patterns: "Slide [number] [title]"
        slide_pattern = r'Slide\s+(\d+)\s+([^\n]*?)(?:\s+Suggested time:|$|\n)'
        slide_matches = list(re.finditer(slide_pattern, content, re.IGNORECASE | re.MULTILINE))

        if not slide_matches:
            print(f"   ⚠️  No 'Slide X' patterns found in {module_name}")
            return []

        slide_sections = []

        for i, match in enumerate(slide_matches):
            slide_number = int(match.group(1))
            slide_title = match.group(2).strip()

            # Find the start and end positions for this slide's content
            start_pos = match.start()

            # End position is either the start of the next slide or end of content
            if i + 1 < len(slide_matches):
                end_pos = slide_matches[i + 1].start()
            else:
                end_pos = len(content)

            # Extract the slide content between boundaries
            slide_content = content[start_pos:end_pos]

            # Extract page numbers this slide spans
            page_numbers = []
            page_matches = re.findall(r'--- PAGE (\d+) ---', slide_content)
            for page_num in page_matches:
                page_numbers.append(int(page_num))

            slide_section = {
                'content': slide_content,
                'pages': page_numbers,
                'slide_number': slide_number,
                'header': slide_title or f"Slide {slide_number}"
            }

            slide_sections.append(slide_section)

        print(f"   📝 Found {len(slide_sections)} slides using 'Slide X' pattern")
        return slide_sections

    def _parse_slide_section(self, section: Dict, module_name: str, sequence: int) -> Optional[SlideData]:
        """Parse a slide section into structured slide data"""

        content = section['content']
        if not content.strip():
            return None

        # Separate slide content from facilitator notes
        slide_content, facilitator_notes = self._separate_slide_and_notes(content)

        # Extract or generate slide number
        slide_number = section['slide_number'] if section['slide_number'] else sequence

        # Clean up header
        header = section['header'] or f"Slide {slide_number}"

        # Create slide data
        slide_data = SlideData(
            slide_number=slide_number,
            module=module_name,
            header=header,
            slide_content=slide_content,
            facilitator_notes=facilitator_notes,
            sequence_position=sequence,
            page_numbers=section['pages'],
            extraction_metadata={
                'extraction_method': 'pattern_based',
                'confidence': 'medium',
                'total_content_length': len(content),
                'pages_spanned': len(section['pages'])
            }
        )

        return slide_data

    def _separate_slide_and_notes(self, content: str) -> tuple:
        """Separate slide title from facilitator notes in HP facilitator guide format"""

        # Extract slide title (first line after "Slide X")
        slide_title_match = re.search(r'Slide\s+\d+\s+([^\n]+)', content, re.IGNORECASE)
        slide_title = slide_title_match.group(1).strip() if slide_title_match else "Unknown Slide"

        # Everything after the slide title line is facilitator notes
        # Remove the slide header line and any page markers
        facilitator_notes = content

        # Remove "Slide X Title" line
        facilitator_notes = re.sub(r'Slide\s+\d+\s+[^\n]+\n?', '', facilitator_notes, flags=re.IGNORECASE)

        # Remove page markers
        facilitator_notes = re.sub(r'--- PAGE \d+ ---\n?', '', facilitator_notes)

        # Remove facilitator guide headers
        facilitator_notes = re.sub(r'Page \d+ FACILITATOR GUIDE:.*?\n', '', facilitator_notes)

        # Clean up extra whitespace
        facilitator_notes = re.sub(r'\n\s*\n', '\n\n', facilitator_notes.strip())

        # The slide content is just the title for HP guides (visual content is on left side of PDF)
        slide_content = f"Slide Title: {slide_title}"

        return slide_content, facilitator_notes

    def save_extracted_slides(self, slides: List[SlideData], output_filename: str):
        """Save extracted slides to JSON file for further processing"""

        slides_data = []
        for slide in slides:
            slides_data.append({
                'slide_number': slide.slide_number,
                'module': slide.module,
                'header': slide.header,
                'slide_content': slide.slide_content,
                'facilitator_notes': slide.facilitator_notes,
                'sequence_position': slide.sequence_position,
                'page_numbers': slide.page_numbers,
                'extraction_metadata': slide.extraction_metadata
            })

        output_path = Path(f"data/{output_filename}")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(slides_data, f, indent=2, ensure_ascii=False)

        print(f"💾 Slides saved to: {output_path}")

    def process_all_facilitator_guides(self) -> Dict[str, List[SlideData]]:
        """Process all facilitator guide PDFs"""

        print("🔄 Processing all facilitator guides...")

        guide_files = [
            "Awareness.pdf",
            "Module 1.pdf",
            "Module 2.pdf",
            "Module 3.pdf",
            "Module 4.pdf"
        ]

        all_slides = {}

        for guide_file in guide_files:
            module_name = guide_file.replace('.pdf', '').lower().replace(' ', '_')

            try:
                slides = self.extract_slides_from_guide(guide_file)
                all_slides[module_name] = slides

                # Save individual module slides
                self.save_extracted_slides(slides, f"{module_name}_slides.json")

            except Exception as e:
                print(f"❌ Failed to process {guide_file}: {str(e)}")
                all_slides[module_name] = []

        print(f"✅ Processed {len(guide_files)} facilitator guides")

        # Save combined results
        total_slides = sum(len(slides) for slides in all_slides.values())
        print(f"📊 Total slides extracted: {total_slides}")

        return all_slides

if __name__ == "__main__":
    # Test the Slide Processing Skill
    processor = SlideProcessingSkill()

    try:
        # Test with a single guide first
        print("🧪 Testing with Awareness.pdf...")
        awareness_slides = processor.extract_slides_from_guide("Awareness.pdf")

        print(f"\n📋 Sample slide data:")
        if awareness_slides:
            sample_slide = awareness_slides[0]
            print(f"   Slide {sample_slide.slide_number}: {sample_slide.header}")
            print(f"   Content preview: {sample_slide.slide_content[:100]}...")
            print(f"   Notes preview: {sample_slide.facilitator_notes[:100]}...")

        # Process all guides
        # all_slides = processor.process_all_facilitator_guides()

    except Exception as e:
        print(f"❌ Error: {str(e)}")