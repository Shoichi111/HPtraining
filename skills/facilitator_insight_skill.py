#!/usr/bin/env python3
"""
Facilitator Insight Skill - Extracts teaching tips and insights from facilitator notes
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class TeachingInsight:
    """Represents a teaching insight extracted from facilitator notes"""
    insight_type: str  # "timing", "interaction", "emphasis", "example", "warning", "setup"
    content: str
    confidence: float
    context: str  # The surrounding text where this was found
    slide_reference: str

@dataclass
class FacilitatorGuidance:
    """Complete facilitator guidance for a slide"""
    slide_id: str
    timing_guidance: List[str]
    interaction_prompts: List[str]
    emphasis_points: List[str]
    teaching_examples: List[str]
    setup_instructions: List[str]
    warnings_notes: List[str]
    discussion_questions: List[str]
    insights: List[TeachingInsight]

class FacilitatorInsightSkill:
    def __init__(self, facilitator_guides_path: str = "data/facilitator-guides"):
        self.guides_path = Path(facilitator_guides_path)

        # Patterns for extracting different types of teaching insights from facilitator notes
        self.insight_patterns = {
            "timing": {
                "patterns": [
                    r'suggested time:\s*([^.\n]+)',
                    r'time:\s*(\d+[-\s]*minutes?)',
                    r'spend\s+(\d+\s+minutes?)',
                    r'allow\s+(\d+\s+minutes?)',
                    r'take\s+(\d+\s+minutes?)'
                ],
                "keywords": ["time", "minutes", "duration", "pace", "quick", "briefly", "spend"]
            },
            "interaction": {
                "patterns": [
                    r'ask\s+([^.]+)',
                    r'have\s+participants\s+([^.]+)',
                    r'break\s+out\s+into\s+([^.]+)',
                    r'discuss\s+([^.]+)',
                    r'share\s+([^.]+)',
                    r'get\s+them\s+to\s+([^.]+)'
                ],
                "keywords": ["ask", "discuss", "share", "participants", "group", "break out", "hands", "activity"]
            },
            "emphasis": {
                "patterns": [
                    r'emphasize\s+([^.]+)',
                    r'important\s+to\s+([^.]+)',
                    r'key\s+point\s*:?\s*([^.]+)',
                    r'make\s+sure\s+([^.]+)',
                    r'critical\s+([^.]+)',
                    r'highlight\s+([^.]+)'
                ],
                "keywords": ["emphasize", "important", "key", "critical", "highlight", "focus", "stress"]
            },
            "example": {
                "patterns": [
                    r'for\s+example\s*:?\s*([^.]+)',
                    r'example\s*:?\s*([^.]+)',
                    r'such\s+as\s+([^.]+)',
                    r'like\s+([^.]+)',
                    r'think\s+about\s+([^.]+)'
                ],
                "keywords": ["example", "such as", "like", "think about", "consider", "imagine"]
            },
            "setup": {
                "patterns": [
                    r'set\s+up\s+([^.]+)',
                    r'prepare\s+([^.]+)',
                    r'before\s+starting\s+([^.]+)',
                    r'materials\s+needed\s*:?\s*([^.]+)',
                    r'equipment\s*:?\s*([^.]+)'
                ],
                "keywords": ["setup", "prepare", "materials", "equipment", "before", "ready"]
            },
            "warning": {
                "patterns": [
                    r'caution\s*:?\s*([^.]+)',
                    r'warning\s*:?\s*([^.]+)',
                    r'be\s+careful\s+([^.]+)',
                    r'avoid\s+([^.]+)',
                    r'don\'t\s+([^.]+)',
                    r'note\s*:?\s*([^.]+)'
                ],
                "keywords": ["caution", "warning", "careful", "avoid", "don't", "note", "watch"]
            }
        }

        # Common facilitator instruction phrases
        self.facilitator_cues = [
            "facilitator guide", "instructor note", "trainer tip", "teaching note",
            "say to participants", "explain to", "tell them", "mention that",
            "point out", "remind them", "check understanding"
        ]

    def extract_facilitator_guidance(self, slide_content: str, facilitator_notes: str, slide_header: str, slide_number: int) -> FacilitatorGuidance:
        """Extract comprehensive facilitator guidance from slide content and notes"""

        slide_id = f"slide_{slide_number}"

        print(f"🔍 Extracting facilitator insights for: {slide_header}")

        # Combine content for analysis
        full_text = f"{slide_content}\n\n{facilitator_notes}"

        # Extract different types of insights
        timing_guidance = self._extract_timing_guidance(full_text)
        interaction_prompts = self._extract_interaction_prompts(full_text)
        emphasis_points = self._extract_emphasis_points(full_text)
        teaching_examples = self._extract_teaching_examples(full_text)
        setup_instructions = self._extract_setup_instructions(full_text)
        warnings_notes = self._extract_warnings(full_text)
        discussion_questions = self._extract_discussion_questions(full_text)

        # Extract detailed insights using patterns
        insights = self._extract_detailed_insights(full_text, slide_header)

        guidance = FacilitatorGuidance(
            slide_id=slide_id,
            timing_guidance=timing_guidance,
            interaction_prompts=interaction_prompts,
            emphasis_points=emphasis_points,
            teaching_examples=teaching_examples,
            setup_instructions=setup_instructions,
            warnings_notes=warnings_notes,
            discussion_questions=discussion_questions,
            insights=insights
        )

        print(f"   ✅ Extracted {len(insights)} insights across {len([g for g in [timing_guidance, interaction_prompts, emphasis_points] if g])} categories")

        return guidance

    def _extract_timing_guidance(self, text: str) -> List[str]:
        """Extract timing-related guidance"""
        guidance = []
        text_lower = text.lower()

        # Look for explicit timing instructions
        for pattern in self.insight_patterns["timing"]["patterns"]:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                timing_info = match.group(1).strip()
                guidance.append(f"Time allocation: {timing_info}")

        # Look for pace indicators
        if "quickly" in text_lower or "brief" in text_lower:
            guidance.append("Cover this slide quickly")
        if "spend time" in text_lower or "take time" in text_lower:
            guidance.append("Spend adequate time on this concept")

        return list(set(guidance))  # Remove duplicates

    def _extract_interaction_prompts(self, text: str) -> List[str]:
        """Extract interaction and engagement prompts"""
        prompts = []

        # Look for direct interaction instructions
        for pattern in self.insight_patterns["interaction"]["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                instruction = match.group(1).strip()
                prompts.append(f"Interaction: {instruction}")

        # Look for question indicators
        questions = re.findall(r'\?\s*$', text, re.MULTILINE)
        if questions:
            prompts.append(f"Contains {len(questions)} discussion questions")

        # Look for activity indicators
        if re.search(r'activity|exercise|game|jenga', text, re.IGNORECASE):
            prompts.append("Interactive activity included")

        return prompts

    def _extract_emphasis_points(self, text: str) -> List[str]:
        """Extract key points to emphasize"""
        emphasis = []

        # Look for explicit emphasis instructions
        for pattern in self.insight_patterns["emphasis"]["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                point = match.group(1).strip()
                emphasis.append(f"Emphasize: {point}")

        # Look for formatting cues (bullets, numbers)
        bullets = re.findall(r'[•▪▫]\s*([^.\n]+)', text)
        for bullet in bullets[:3]:  # Limit to first 3
            emphasis.append(f"Key point: {bullet.strip()}")

        return emphasis

    def _extract_teaching_examples(self, text: str) -> List[str]:
        """Extract examples and analogies"""
        examples = []

        # Look for explicit examples
        for pattern in self.insight_patterns["example"]["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                example = match.group(1).strip()
                if len(example) > 10:  # Filter out very short matches
                    examples.append(f"Example: {example}")

        # Look for real-world references
        real_world_patterns = [
            r'on\s+the\s+job\s+site',
            r'in\s+construction',
            r'when\s+using\s+equipment',
            r'like\s+driving',
            r'at\s+home'
        ]

        for pattern in real_world_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                examples.append("Uses real-world construction examples")
                break

        return examples

    def _extract_setup_instructions(self, text: str) -> List[str]:
        """Extract setup and preparation instructions"""
        instructions = []

        # Look for setup patterns
        for pattern in self.insight_patterns["setup"]["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                instruction = match.group(1).strip()
                instructions.append(f"Setup: {instruction}")

        # Look for material references
        if re.search(r'materials|props|handout|worksheet', text, re.IGNORECASE):
            instructions.append("Requires materials or handouts")

        return instructions

    def _extract_warnings(self, text: str) -> List[str]:
        """Extract warnings and cautions"""
        warnings = []

        # Look for warning patterns
        for pattern in self.insight_patterns["warning"]["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                warning = match.group(1).strip()
                warnings.append(f"Note: {warning}")

        return warnings

    def _extract_discussion_questions(self, text: str) -> List[str]:
        """Extract discussion questions"""
        questions = []

        # Find sentences ending with question marks
        question_sentences = re.findall(r'([^.!?]*\?)', text)

        for question in question_sentences:
            clean_question = question.strip()
            if len(clean_question) > 10:  # Filter short questions
                questions.append(clean_question)

        return questions[:5]  # Limit to first 5 questions

    def _extract_detailed_insights(self, text: str, slide_header: str) -> List[TeachingInsight]:
        """Extract detailed insights using pattern matching"""
        insights = []

        for insight_type, patterns_data in self.insight_patterns.items():
            for pattern in patterns_data["patterns"]:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    # Get context around the match
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    context = text[start:end].strip()

                    insight = TeachingInsight(
                        insight_type=insight_type,
                        content=match.group(1).strip() if match.groups() else match.group(0),
                        confidence=0.8,  # Pattern-based extraction
                        context=context,
                        slide_reference=slide_header
                    )
                    insights.append(insight)

        return insights

    def generate_instructor_tips(self, guidance: FacilitatorGuidance, slide_context: Dict = None) -> List[str]:
        """Generate practical instructor tips based on facilitator guidance"""
        tips = []

        # Timing tips
        if guidance.timing_guidance:
            tips.extend(guidance.timing_guidance)
        else:
            tips.append("Suggested time: 3-5 minutes for explanation")

        # Interaction tips
        if guidance.interaction_prompts:
            tips.extend(guidance.interaction_prompts[:2])  # Top 2
        else:
            tips.append("Encourage questions and worker examples")

        # Emphasis tips
        if guidance.emphasis_points:
            tips.extend(guidance.emphasis_points[:2])  # Top 2

        # Example tips
        if guidance.teaching_examples:
            tips.extend(guidance.teaching_examples[:2])  # Top 2
        else:
            tips.append("Use construction site examples workers can relate to")

        # Setup tips
        if guidance.setup_instructions:
            tips.extend(guidance.setup_instructions)

        # Warning tips
        if guidance.warnings_notes:
            tips.extend(guidance.warnings_notes)

        return tips

    def format_facilitator_guidance(self, guidance: FacilitatorGuidance, slide_number: int, slide_header: str) -> str:
        """Format facilitator guidance for instructor use"""

        output = []
        output.append(f"### Facilitator Guidance - Slide {slide_number}: {slide_header}")
        output.append("")

        # Timing guidance
        if guidance.timing_guidance:
            output.append("**⏱️ Timing:**")
            for timing in guidance.timing_guidance:
                output.append(f"- {timing}")
            output.append("")

        # Key emphasis points
        if guidance.emphasis_points:
            output.append("**🎯 Key Points to Emphasize:**")
            for point in guidance.emphasis_points:
                output.append(f"- {point}")
            output.append("")

        # Interaction prompts
        if guidance.interaction_prompts:
            output.append("**👥 Interaction & Engagement:**")
            for prompt in guidance.interaction_prompts:
                output.append(f"- {prompt}")
            output.append("")

        # Teaching examples
        if guidance.teaching_examples:
            output.append("**💡 Examples & Analogies:**")
            for example in guidance.teaching_examples:
                output.append(f"- {example}")
            output.append("")

        # Discussion questions
        if guidance.discussion_questions:
            output.append("**❓ Discussion Questions:**")
            for question in guidance.discussion_questions:
                output.append(f"- {question}")
            output.append("")

        # Setup instructions
        if guidance.setup_instructions:
            output.append("**🛠️ Setup & Preparation:**")
            for instruction in guidance.setup_instructions:
                output.append(f"- {instruction}")
            output.append("")

        # Warnings and notes
        if guidance.warnings_notes:
            output.append("**⚠️ Important Notes:**")
            for warning in guidance.warnings_notes:
                output.append(f"- {warning}")
            output.append("")

        return '\n'.join(output)

if __name__ == "__main__":
    # Test the Facilitator Insight Skill
    facilitator_skill = FacilitatorInsightSkill()

    # Test with sample facilitator notes
    sample_content = "Slide Title: Error Precursors"
    sample_notes = """
    Suggested time: 5-7 minutes

    Ask participants to share examples of warning signs they've seen on job sites.
    Emphasize that error precursors are predictable warning signs.

    Key point: These are conditions that make mistakes more likely to happen.

    For example: Being in a hurry, working with new equipment, or being distracted.

    Set up the discussion by asking: "What warning signs have you noticed before accidents happen?"

    Note: Don't let this become a blame session - focus on system factors.
    """

    print("🧪 Testing Facilitator Insight Skill:")

    guidance = facilitator_skill.extract_facilitator_guidance(
        sample_content,
        sample_notes,
        "Error Precursors",
        5
    )

    print(f"\n📊 Extracted Guidance:")
    print(f"   Timing guidance: {len(guidance.timing_guidance)} items")
    print(f"   Interaction prompts: {len(guidance.interaction_prompts)} items")
    print(f"   Emphasis points: {len(guidance.emphasis_points)} items")
    print(f"   Teaching examples: {len(guidance.teaching_examples)} items")
    print(f"   Discussion questions: {len(guidance.discussion_questions)} items")

    # Generate instructor tips
    tips = facilitator_skill.generate_instructor_tips(guidance)
    print(f"\n💡 Instructor Tips:")
    for tip in tips:
        print(f"   - {tip}")

    # Format for instructor
    formatted = facilitator_skill.format_facilitator_guidance(guidance, 5, "Error Precursors")
    print(f"\n📋 Formatted Guidance:")
    print(formatted)