# Slide Classification Skill

## Purpose
Automatically identifies slide types to determine which slides require processing and which should be skipped.

## Responsibilities

### 1. Slide Type Detection
- Identify welcome/introduction slides
- Detect transition/break slides
- Recognize content slides requiring explanation
- Classify review/summary slides

### 2. Content Assessment
- Analyze slide headers and titles
- Evaluate slide content complexity
- Determine learning objective presence
- Assess facilitator note content

### 3. Processing Decisions
- Skip welcome/transition slides automatically
- Flag content slides for full processing
- Identify slides requiring special handling
- Report classification decisions to Workflow Agent

## Classification Categories

### Skip Categories
- **Welcome Slides**: Course introductions, welcome messages
- **Transition Slides**: Break announcements, section dividers
- **Administrative Slides**: Housekeeping, logistics only

### Process Categories
- **Concept Slides**: Teaching specific HP principles
- **Example Slides**: Case studies, scenarios, applications
- **Review Slides**: Summary content requiring explanation
- **Assessment Slides**: Knowledge check content

## Detection Criteria

### Welcome/Transition Indicators
- Headers containing: "Welcome", "Break", "Transition", "Housekeeping"
- Minimal facilitator notes (< 50 words)
- No learning objectives present
- Administrative content only

### Content Slide Indicators
- Substantial facilitator notes (> 50 words)
- Clear learning objectives or concepts
- HP-related terminology present
- Teaching guidance in notes

## Input Requirements
- Extracted slide content
- Slide headers and titles
- Facilitator notes content
- Slide positioning in sequence

## Processing Method
1. **Header Analysis**
   - Parse slide titles for keywords
   - Identify administrative vs educational content
   - Check for transition indicators

2. **Content Evaluation**
   - Measure facilitator note length
   - Scan for HP concepts and terminology
   - Assess learning objective presence

3. **Classification Decision**
   - Apply skip/process criteria
   - Document classification reasoning
   - Report to Workflow Agent

## Output Format
- Classification decision (SKIP/PROCESS)
- Reasoning for classification
- Special handling flags if needed
- Confidence level in classification

## Error Handling
- Flag ambiguous slides for manual review
- Report classification uncertainties
- Request user input for edge cases
- Default to processing when uncertain

## Integration Points
- **Slide Processing Skill**: Receives content for classification
- **Workflow Agent**: Receives classification decisions
- **Quality Assurance Skill**: Validates classification accuracy