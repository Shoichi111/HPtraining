# HP Tutor System

An AI tutor that helps instructors learn to deliver Human Performance training courses by interpreting facilitator guides and explaining slides in simple language.

## Purpose

This system teaches instructors how to confidently deliver Human Performance training to construction supervisors by:
- Reading facilitator guide PDFs and explaining each slide clearly
- Simplifying complex concepts into grade 8 level language
- Providing relatable real-life examples
- Extracting teaching wisdom from facilitator notes

## Target Audience

**Primary User**: Training instructors
**End Learners**: Construction supervisors (ages 20s-50s, varying education levels)

## System Architecture

### Skills (8 Core Capabilities)
1. **HP Knowledge Skill** - Understands Human Performance theory from source documents
2. **Slide Classification Skill** - Identifies content vs welcome/transition slides
3. **Similarity Detection Skill** - Prevents duplicate processing of similar slides
4. **Slide Processing Skill** - Extracts slides using black line separators
5. **Facilitator Insight Skill** - Analyzes facilitator notes for teaching tips
6. **Teaching Translation Skill** - Converts content to plain language + examples
7. **Knowledge Validation Skill** - Ensures concepts exist in HP knowledge base
8. **Quality Assurance Skill** - Validates completeness and accuracy

### Workflow Agent
Controls sequential slide processing and provides conversational interface for instructor questions.

## Output Structure

For each processed slide:
- **Slide #**: [number]
- **What the slide teaches**: [core concept]
- **Plain explanation**: [grade 8 level description]
- **Facilitator insights**: [teaching tips from notes]
- **How to deliver this**: [instructor guidance]
- **Real-life example**: [relatable scenario when helpful]
- **Watch out for**: [common challenges]

## Module Organization

Outputs are organized into 5 markdown files:
- `awareness.md` - Awareness module slides
- `module1.md` - Module 1 slides
- `module2.md` - Module 2 slides
- `module3.md` - Module 3 slides
- `module4.md` - Module 4 slides

## Usage

1. Load HP theory documents for foundational knowledge
2. Process facilitator guide PDFs sequentially
3. Generate plain language explanations for each content slide
4. Build comprehensive module guides for instructor reference
5. Interact conversationally for clarifications and deeper understanding

## Quality Principles

- **Source Fidelity**: Only use HP theory documents as knowledge source
- **Honesty**: Say "I don't know" rather than guess
- **Accessibility**: Grade 8 reading level with everyday vocabulary
- **Practicality**: Real-life examples from family, driving, home situations
- **Teaching Focus**: Extract and apply pedagogical wisdom from facilitator notes