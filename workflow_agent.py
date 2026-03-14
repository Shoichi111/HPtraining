#!/usr/bin/env python3
"""
HP Tutor Workflow Agent - Orchestrates all skills to process slides and generate module content
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict

# Add skills to path
sys.path.append('skills')

from slide_processing_skill import SlideProcessingSkill
from slide_classification_skill import SlideClassificationSkill
from teaching_translation_skill import TeachingTranslationSkill
from similarity_detection_skill import SimilarityDetectionSkill
from knowledge_validation_skill import KnowledgeValidationSkill
from facilitator_insight_skill import FacilitatorInsightSkill
from quality_assurance_skill import QualityAssuranceSkill

@dataclass
class ProcessedSlideResult:
    """Complete result of processing a single slide"""
    slide_number: int
    module: str
    header: str
    original_content: str
    original_notes: str

    # Processing results
    should_process: bool
    classification: str
    translation: Dict
    facilitator_guidance: Dict
    validation_result: Dict
    quality_assessment: Dict

    # Final output
    instructor_explanation: str
    processing_time: float
    processing_timestamp: str

class HPTutorWorkflow:
    def __init__(self):
        """Initialize all skills and workflow components"""

        print("🚀 Initializing HP Tutor Workflow Agent...")

        # Initialize all skills
        self.slide_processor = SlideProcessingSkill()
        self.classifier = SlideClassificationSkill()
        self.translator = TeachingTranslationSkill()
        self.similarity_detector = SimilarityDetectionSkill()
        self.knowledge_validator = KnowledgeValidationSkill()
        self.facilitator_skill = FacilitatorInsightSkill()
        self.qa_skill = QualityAssuranceSkill()

        # Workflow state
        self.processed_slides = []
        self.module_progress = {}

        print("✅ All skills initialized successfully")

    def process_all_modules(self) -> Dict[str, List[ProcessedSlideResult]]:
        """Process all 5 modules and generate complete output"""

        print("\n🔄 Starting complete module processing...")

        # Get all slides from facilitator guides
        all_module_slides = self.slide_processor.process_all_facilitator_guides()

        results = {}

        # Process each module
        for module_name, slides in all_module_slides.items():
            print(f"\n📚 Processing {module_name}...")

            module_results = self.process_module(module_name, slides)
            results[module_name] = module_results

            # Generate module markdown
            self.generate_module_markdown(module_name, module_results)

        print(f"\n🎉 All modules processed successfully!")
        return results

    def process_module(self, module_name: str, slides: List) -> List[ProcessedSlideResult]:
        """Process all slides in a single module"""

        print(f"🔍 Processing {len(slides)} slides in {module_name}...")

        # Convert slides to dict format if needed
        slide_dicts = []
        for slide in slides:
            if hasattr(slide, '__dict__'):
                slide_dict = asdict(slide)
            else:
                slide_dict = slide
            slide_dicts.append(slide_dict)

        # Step 1: Classify all slides
        classifications = self.classifier.classify_all_slides(slide_dicts)

        # Step 2: Get processing order (high priority first)
        processing_order = self.classifier.get_processing_order(classifications, slide_dicts)

        results = []
        processed_count = 0

        # Step 3: Process each slide in order
        for slide_data, classification in processing_order:
            if classification.should_process:
                print(f"\n   🔄 Processing slide {slide_data.get('slide_number', 'unknown')}: {slide_data.get('header', 'Unknown')}")

                start_time = datetime.now()

                # Process the slide
                result = self.process_single_slide(slide_data, module_name, classification)

                end_time = datetime.now()
                result.processing_time = (end_time - start_time).total_seconds()

                results.append(result)
                processed_count += 1

                print(f"      ✅ Completed in {result.processing_time:.1f}s")

        print(f"✅ {module_name}: Processed {processed_count} slides")

        return results

    def process_single_slide(self, slide_data: Dict, module_name: str, classification) -> ProcessedSlideResult:
        """Process a single slide through all skills"""

        slide_number = slide_data.get('slide_number', 0)
        header = slide_data.get('header', 'Unknown')
        slide_content = slide_data.get('slide_content', '')
        facilitator_notes = slide_data.get('facilitator_notes', '')

        # Step 1: Check for similar slides
        similarity_matches = self.similarity_detector.find_similar_slides(slide_data)

        # Step 2: Generate translation (or reuse if similar)
        if similarity_matches and similarity_matches[0].can_reuse_explanation:
            print(f"      🔄 Reusing explanation from similar slide...")
            reusable = self.similarity_detector.get_reusable_explanation(similarity_matches[0])

            # Adapt the reusable explanation
            translation = self.translator.translate_slide_content(slide_content, facilitator_notes, header)
            if reusable['adaptation_needed']:
                # Modify translation based on reusable content
                translation.simplified_text = reusable['explanation']
                translation.examples = reusable['examples']

        else:
            print(f"      🔄 Generating new translation...")
            translation = self.translator.translate_slide_content(slide_content, facilitator_notes, header)

        # Step 3: Extract facilitator guidance
        facilitator_guidance = self.facilitator_skill.extract_facilitator_guidance(
            slide_content, facilitator_notes, header, slide_number
        )

        # Step 4: Validate against knowledge base
        validation_result = self.knowledge_validator.validate_explanation(
            translation.simplified_text, translation.key_concepts, {"slide_header": header}
        )

        # Step 5: Create final content package
        final_content = {
            "explanation": translation.simplified_text,
            "examples": translation.examples,
            "key_concepts": translation.key_concepts,
            "instructor_tips": translation.instructor_tips,
            "validation_confidence": validation_result.overall_confidence
        }

        # Step 6: Quality assurance check
        quality_assessment = self.qa_skill.assess_content_quality(final_content, slide_data)

        # Step 7: Generate final instructor explanation
        instructor_explanation = self._generate_instructor_explanation(
            translation, facilitator_guidance, validation_result, quality_assessment, slide_number, header
        )

        # Step 8: Save processed slide for similarity detection
        from similarity_detection_skill import ProcessedSlide
        processed_slide = ProcessedSlide(
            slide_id=f"{module_name}_slide_{slide_number}",
            module=module_name,
            slide_number=slide_number,
            header=header,
            content=slide_content,
            facilitator_notes=facilitator_notes,
            key_concepts=translation.key_concepts,
            explanation=translation.simplified_text,
            examples=translation.examples,
            processing_timestamp=datetime.now().isoformat()
        )
        self.similarity_detector.save_processed_slide(processed_slide)

        # Create result
        result = ProcessedSlideResult(
            slide_number=slide_number,
            module=module_name,
            header=header,
            original_content=slide_content,
            original_notes=facilitator_notes,
            should_process=True,
            classification=classification.slide_type.value,
            translation=asdict(translation),
            facilitator_guidance=asdict(facilitator_guidance),
            validation_result=asdict(validation_result),
            quality_assessment=asdict(quality_assessment),
            instructor_explanation=instructor_explanation,
            processing_time=0.0,  # Will be set by caller
            processing_timestamp=datetime.now().isoformat()
        )

        return result

    def _generate_instructor_explanation(self, translation, facilitator_guidance, validation_result, quality_assessment, slide_number: int, header: str) -> str:
        """Generate the final instructor explanation markdown"""

        output = []
        output.append(f"## Slide {slide_number}: {header}")
        output.append("")

        # Main concept explanation for instructor
        output.append("### What This Slide Teaches You")
        output.append(translation.simplified_text)
        output.append("")

        # Examples to help instructor understand
        if translation.examples:
            output.append("### Examples to Help You Understand")
            for example in translation.examples:
                output.append(f"- {example}")
            output.append("")

        # Key concepts for instructor to master
        if translation.key_concepts:
            output.append("### Key Concepts to Master")
            for concept in translation.key_concepts:
                output.append(f"- **{concept}**")
            output.append("")

        # Facilitator guidance
        if facilitator_guidance.timing_guidance or facilitator_guidance.interaction_prompts:
            output.append("### Teaching Tips")

            # Add timing guidance
            for timing in facilitator_guidance.timing_guidance:
                output.append(f"- ⏱️ {timing}")

            # Add interaction prompts
            for prompt in facilitator_guidance.interaction_prompts[:2]:  # Top 2
                output.append(f"- 👥 {prompt}")

            # Add emphasis points
            for emphasis in facilitator_guidance.emphasis_points[:2]:  # Top 2
                output.append(f"- 🎯 {emphasis}")

            output.append("")

        # Quality info
        output.append("### Content Quality")
        output.append(f"- Reading level: Grade {quality_assessment.grade_level}")
        output.append(f"- Quality rating: {quality_assessment.overall_quality.value}")

        if validation_result.status.value == "validated":
            output.append(f"- ✅ Validated against HP knowledge base")
        else:
            output.append(f"- ⚠️ {validation_result.status.value} - review recommended")

        output.append("")

        # Warnings if any quality issues
        if quality_assessment.issues:
            critical_issues = [i for i in quality_assessment.issues if i.severity == "critical"]
            if critical_issues:
                output.append("### ⚠️ Important Notes")
                for issue in critical_issues:
                    output.append(f"- {issue.description}")
                output.append("")

        output.append("---")
        output.append("")

        return '\n'.join(output)

    def generate_module_markdown(self, module_name: str, processed_slides: List[ProcessedSlideResult]) -> Path:
        """Generate the final module markdown file"""

        # Map module names to output files
        module_mapping = {
            "awareness": "awareness.md",
            "module_1": "module1.md",
            "module_2": "module2.md",
            "module_3": "module3.md",
            "module_4": "module4.md"
        }

        output_filename = module_mapping.get(module_name, f"{module_name}.md")
        output_path = Path(f"outputs/{output_filename}")

        print(f"📝 Generating {output_filename}...")

        # Generate content
        content = []

        # Header
        module_title = module_name.replace('_', ' ').title()
        content.append(f"# Human Performance {module_title}")
        content.append("")
        content.append("## Module Overview")
        content.append(f"This file contains instructor coaching for the Human Performance {module_title}. Each slide explanation helps YOU understand HP concepts so you can confidently teach construction supervisors.")
        content.append("")
        content.append("---")
        content.append("")

        # Processing info
        total_slides = len(processed_slides)
        avg_quality = sum(1 for slide in processed_slides if slide.quality_assessment.get('overall_quality') == 'good' or slide.quality_assessment.get('overall_quality') == 'excellent') / total_slides if total_slides > 0 else 0

        content.append(f"## Processing Summary")
        content.append(f"- **Total slides processed**: {total_slides}")
        content.append(f"- **Quality rate**: {avg_quality:.1%} ready for immediate use")
        content.append(f"- **Last updated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append("")
        content.append("---")
        content.append("")

        # Individual slide coaching
        content.append("## Instructor Coaching by Slide")
        content.append("")

        # Sort slides by slide number
        sorted_slides = sorted(processed_slides, key=lambda x: x.slide_number)

        for slide in sorted_slides:
            content.append(slide.instructor_explanation)

        # Footer
        content.append("")
        content.append("---")
        content.append("")
        content.append("*Generated by HP Tutor System | Instructor Coaching Mode*")
        content.append(f"*Designed to help YOU master HP concepts before teaching*")

        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(content))

        print(f"✅ Generated: {output_path}")
        return output_path

    def get_processing_statistics(self) -> Dict:
        """Get overall processing statistics"""

        # Count processed slides by module
        stats = {
            "total_slides_processed": len(self.processed_slides),
            "modules_completed": len(self.module_progress),
            "processing_timestamp": datetime.now().isoformat()
        }

        return stats

def main():
    """Main entry point for the HP Tutor Workflow"""

    print("🚀 HP Tutor Workflow Agent Starting...")
    print("=" * 60)

    try:
        # Initialize workflow
        workflow = HPTutorWorkflow()

        # Process all modules
        results = workflow.process_all_modules()

        # Show summary
        total_processed = sum(len(slides) for slides in results.values())

        print("\n" + "=" * 60)
        print("🎉 HP Tutor Processing Complete!")
        print(f"📊 Summary:")

        for module_name, slides in results.items():
            quality_count = sum(1 for slide in slides if slide.quality_assessment.get('ready_for_use', False))
            print(f"   {module_name}: {len(slides)} slides ({quality_count} ready for use)")

        print(f"\n✅ Total: {total_processed} slides processed")
        print(f"📁 Output files generated in outputs/ directory")
        print("\n🎯 Your HP Tutor system is ready!")

    except Exception as e:
        print(f"\n❌ Error during processing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()