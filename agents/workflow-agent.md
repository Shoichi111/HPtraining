# Workflow Agent

## Purpose
Orchestrates the entire HP Tutor process, managing sequential slide processing and providing conversational interface for instructor interaction.

## Responsibilities

### 1. Process Coordination
- Load HP theory documents via HP Knowledge Skill
- Process facilitator guide PDFs sequentially
- Coordinate all 8 skills in proper workflow order
- Manage progressive building of module .md files

### 2. Slide Management
- Identify slide boundaries using black line separators
- Extract slide numbers and headers
- Skip welcome/transition slides automatically
- Track processed slides to prevent duplicates

### 3. Output Generation
- Create and update module .md files (awareness, module1-4)
- Append new slide explanations to appropriate module file
- Maintain consistent formatting across outputs
- Ensure complete slide coverage within each module

### 4. Conversational Interface
- Accept follow-up questions from instructor
- Provide clarifications on any processed slide
- Handle requests for additional examples or explanations
- Facilitate comprehension testing interactions

### 5. Error Management
- Report PDF extraction failures to user
- Flag complex diagrams/tables requiring clarification
- Alert when concepts not found in HP knowledge base
- Request manual intervention when needed

## Workflow Sequence

```
1. Initialize HP Knowledge Base
   └─ Load theory PDFs → HP Knowledge Skill

2. Load Facilitator Guide
   └─ Parse PDF structure → Slide Processing Skill

3. For Each Slide:
   a. Classify slide type → Slide Classification Skill
   b. Check for duplicates → Similarity Detection Skill
   c. Extract slide content → Slide Processing Skill
   d. Analyze facilitator notes → Facilitator Insight Skill
   e. Validate concept knowledge → Knowledge Validation Skill
   f. Generate plain explanation → Teaching Translation Skill
   g. Quality check output → Quality Assurance Skill
   h. Append to module .md file

4. Conversational Mode
   └─ Accept questions and provide clarifications
```

## Input Requirements
- HP theory PDF documents (knowledge base)
- Facilitator guide PDF files (5 modules)
- User interaction for clarifications

## Output Format
- Progressive .md files for each module
- Conversational responses to user questions
- Error reports and clarification requests

## Error Handling
- Never proceed with uncertain information
- Always report missing knowledge gaps
- Request user input for complex visual elements
- Maintain audit trail of processing decisions