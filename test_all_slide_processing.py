#!/usr/bin/env python3
"""
Test slide processing with all facilitator guides
"""

import sys
sys.path.append('skills')
from slide_processing_skill import SlideProcessingSkill

def test_all_guides():
    """Test slide extraction from all facilitator guides"""

    print("🔄 Testing Slide Processing with All Facilitator Guides")
    print("=" * 70)

    processor = SlideProcessingSkill()

    guide_files = [
        "Awareness.pdf",
        "Module 1.pdf",
        "Module 2.pdf",
        "Module 3.pdf",
        "Module 4.pdf"
    ]

    total_slides = 0
    results = {}

    for guide_file in guide_files:
        print(f"\n📚 Processing {guide_file}...")

        try:
            slides = processor.extract_slides_from_guide(guide_file)
            results[guide_file] = {
                'slides': len(slides),
                'success': True,
                'sample_slides': []
            }

            # Show first 3 slides as examples
            for i, slide in enumerate(slides[:3]):
                sample = {
                    'number': slide.slide_number,
                    'title': slide.header,
                    'notes_preview': slide.facilitator_notes[:100] + "..." if len(slide.facilitator_notes) > 100 else slide.facilitator_notes,
                    'pages': slide.page_numbers
                }
                results[guide_file]['sample_slides'].append(sample)

                print(f"   Slide {slide.slide_number}: {slide.header}")
                print(f"   Notes: {sample['notes_preview']}")
                print(f"   Pages: {slide.page_numbers}")

            total_slides += len(slides)

        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            results[guide_file] = {
                'slides': 0,
                'success': False,
                'error': str(e)
            }

    print(f"\n📊 SUMMARY")
    print("=" * 70)
    print(f"Total slides extracted: {total_slides}")

    for guide_file, result in results.items():
        module_name = guide_file.replace('.pdf', '')
        if result['success']:
            print(f"✅ {module_name:<15}: {result['slides']:>3} slides")
        else:
            print(f"❌ {module_name:<15}: Failed - {result.get('error', 'Unknown error')}")

    # Test processing all guides at once
    if total_slides > 0:
        print(f"\n🔄 Testing batch processing...")
        try:
            all_slides = processor.process_all_facilitator_guides()
            print(f"✅ Batch processing successful")

            # Show module breakdown
            for module, slides in all_slides.items():
                print(f"   {module}: {len(slides)} slides")

        except Exception as e:
            print(f"❌ Batch processing failed: {str(e)}")

if __name__ == "__main__":
    test_all_guides()