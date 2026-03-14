# Slide Processing Skill

## Purpose
Extracts individual slides and their associated facilitator notes from PDF facilitator guides using structural markers.

## Responsibilities

### 1. PDF Structure Analysis
- Identify black line separators between slides
- Extract slide numbers and headers
- Parse slide content and associated facilitator notes
- Maintain slide sequence and organization

### 2. Content Extraction
- Separate slide visual content from facilitator text
- Extract slide titles and learning objectives
- Parse facilitator notes completely
- Preserve formatting and structure

### 3. Data Organization
- Create structured slide objects
- Link slides to their facilitator notes
- Maintain module and sequence information
- Prepare content for downstream skills

## Extraction Method

### 1. Structural Parsing
- **Black Line Detection**: Use consistent black line separators to identify slide boundaries
- **Slide Numbering**: Extract slide numbers for tracking and reference
- **Header Identification**: Parse slide headers from facilitator note sections

### 2. Content Separation
- **Left Side**: Slide visual content, images, text
- **Right Side**: Facilitator notes, teaching guidance, timing
- **Metadata**: Slide number, module, sequence position

### 3. Quality Validation
- Verify slide-to-notes pairing is correct
- Check for missing or incomplete extractions
- Flag extraction issues for manual review
- Maintain extraction accuracy standards

## PDF Format Assumptions
- Each slide and facilitator notes separated by clear black lines
- Slides are clearly numbered in sequence
- Headers appear on top of facilitator note sections
- Consistent layout across facilitator guides

## Input Requirements
- Facilitator guide PDF files
- Module identification information
- Extraction configuration settings

## Processing Steps
1. **PDF Loading**: Load and prepare PDF for processing
2. **Structure Detection**: Identify slide boundaries using black lines
3. **Content Extraction**: Parse slide content and facilitator notes
4. **Data Structuring**: Create slide objects with all components
5. **Validation**: Verify extraction completeness and accuracy

## Output Format
```
Slide Object {
  slide_number: integer
  module: string
  header: string
  slide_content: text/image
  facilitator_notes: text
  sequence_position: integer
  extraction_metadata: object
}
```

## Error Handling
- Report PDF parsing failures immediately
- Flag slides with unclear boundaries
- Alert on missing facilitator notes
- Request manual intervention for extraction issues
- Never proceed with incomplete or uncertain extractions

## Quality Checks
- Verify all slides have corresponding facilitator notes
- Check slide numbering sequence continuity
- Validate black line separation consistency
- Confirm header extraction accuracy

## Integration Points
- **Workflow Agent**: Receives extraction results and error reports
- **Slide Classification Skill**: Uses extracted content for classification
- **Facilitator Insight Skill**: Processes extracted facilitator notes
- **Teaching Translation Skill**: Uses both slide content and notes