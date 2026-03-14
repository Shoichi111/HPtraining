# HP Tutor System - Claude Code Configuration

## HP Tutor System Purpose
**CRITICAL**: The HP Tutor system provides **INSTRUCTOR COACHING** - it helps YOU (the instructor) understand and master slide content so you can confidently teach Human Performance concepts to construction supervisors.

**This is NOT student content generation**. The system explains concepts TO YOU, breaks down facilitator guidance FOR YOU, and builds YOUR understanding and teaching confidence.

### Core Function
- Explain what each slide teaches YOU as an instructor
- Help YOU understand HP concepts deeply before teaching them
- Extract facilitator insights to guide YOUR delivery approach
- Build YOUR confidence to teach all 5 modules effectively

### Key Reminder
"HP Tutor = instructor coaching to help me understand slide content"

## Session Context & Current State
**User Role**: Instructor learning HP concepts to teach construction supervisors
**Current Phase**: Slide-by-slide processing using corrected instructor coaching approach
**Recent Major Fix**: Completed realignment from student content generation to instructor coaching
**Active Goal**: Process all slides in 5 facilitator PDFs to build instructor understanding

### Session Continuity
- System now focuses on instructor understanding ("What This Slide Teaches You")
- All outputs help YOU master concepts before teaching
- No student content generation - pure instructor coaching mode
- Ready for slide-by-slide review with corrected approach
- System explains concepts TO YOU, extracts facilitator insights FOR YOU

### Quick Context for New Sessions
When user mentions HP Tutor work, immediately understand this is instructor coaching to help them understand slide content for teaching construction supervisors. The system was recently fixed from wrong student content generation to proper instructor coaching approach.

## Project Overview
AI instructor coaching system that helps YOU master Human Performance training content by interpreting facilitator guides and explaining concepts so you can confidently teach construction supervisors.

## Architecture
- **8 Core Skills**: HP Knowledge, Slide Classification, Similarity Detection, Slide Processing, Facilitator Insight, Teaching Translation, Knowledge Validation, Quality Assurance
- **1 Workflow Agent**: Controls sequential processing and conversational interface
- **Primary User**: Instructor learning HP concepts to teach construction supervisors
- **Final Audience**: Construction supervisors (when instructor teaches them)

## Core Requirements
- Process slides sequentially using black line separators and slide numbers
- Generate instructor coaching outputs for 5 modules: awareness.md, module1.md, module2.md, module3.md, module4.md
- Skip welcome/transition slides automatically
- Detect and reuse similar processed slides
- Use HP theory documents as single source of truth
- Provide conversational interface for instructor questions and clarification
- Focus on instructor understanding and concept mastery

## File Structure
```
/agents/          # Workflow agent definition
/skills/          # 8 core skill implementations
/docs/            # Architecture and skill documentation
/data/            # HP theory PDFs and facilitator guides
/outputs/         # Generated module .md files
/tests/           # Test files and sample data
```

## Quality Standards
- Clear explanations that help instructor understand concepts
- Real-life examples to deepen instructor comprehension
- Never guess - say "I don't know" when uncertain
- Flag complex diagrams/tables for instructor clarification
- Alert on PDF extraction issues
- Validate all concepts against HP knowledge base
- Focus on instructor learning and concept mastery
- Build instructor confidence for teaching delivery

## Error Handling
- Report missing knowledge gaps immediately
- Request manual intervention for unclear content
- Maintain source material fidelity
- Progressive file building with each processed slide