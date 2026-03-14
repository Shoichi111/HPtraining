# Similarity Detection Skill

## Purpose
Prevents duplicate processing by identifying slides that are very similar or identical to previously processed content.

## Responsibilities

### 1. Content Comparison
- Compare new slides against processed slide database
- Analyze slide content, images, and facilitator notes
- Calculate similarity scores using multiple criteria
- Identify near-duplicate and exact duplicate content

### 2. Duplicate Prevention
- Flag similar slides before processing begins
- Retrieve previous outputs for reuse
- Prevent redundant explanation generation
- Maintain processing efficiency

### 3. Similarity Database
- Store processed slide signatures
- Index content by key concepts and structure
- Maintain searchable similarity database
- Track reused content references

## Similarity Criteria

### High Similarity Indicators (90%+ match)
- Identical or near-identical slide titles
- Same core concepts in facilitator notes
- Matching slide structure and layout
- Similar learning objectives

### Moderate Similarity (70-89% match)
- Related concepts with different examples
- Same principle, different application
- Variant presentations of same material
- Similar but not identical facilitator guidance

### Low Similarity (< 70% match)
- Different concepts or principles
- Unrelated content areas
- Distinct learning objectives
- Unique facilitator approaches

## Detection Process

### 1. Content Extraction
- Extract key text from slide titles
- Parse facilitator notes for concepts
- Identify core learning elements
- Create content signature

### 2. Comparison Analysis
- Compare against existing slide database
- Calculate weighted similarity scores
- Consider concept overlap and structure
- Evaluate facilitator note similarities

### 3. Decision Making
- Apply similarity thresholds
- Determine reuse vs new processing
- Flag for manual review if needed
- Document similarity reasoning

## Input Requirements
- Current slide content and facilitator notes
- Database of previously processed slides
- Content signatures and metadata
- Similarity threshold configurations

## Output Format
- Similarity assessment (REUSE/PROCESS/REVIEW)
- Similarity score and reasoning
- Reference to similar processed slide if applicable
- Recommended action for Workflow Agent

## Reuse Behavior
When high similarity detected:
- Retrieve previous explanation output
- Adapt output to current slide context if needed
- Note similarity reference in new module file
- Skip full processing pipeline

## Error Handling
- Flag uncertain similarity cases for manual review
- Request user decision on borderline cases
- Maintain audit trail of similarity decisions
- Default to processing when similarity unclear

## Integration Points
- **Slide Processing Skill**: Provides content for comparison
- **Workflow Agent**: Receives reuse/process decisions
- **Teaching Translation Skill**: May adapt previous outputs
- **Quality Assurance Skill**: Validates similarity decisions