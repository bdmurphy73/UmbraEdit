# UmbraEdit Product Features & Implementation Plan

**Version:** 1.0  
**Date:** 2026-12-06  
**Status:** Draft for Review

---

## Executive Summary

This document defines the complete feature set for UmbraEdit, a plain-text editor for novel writing that produces publication-ready output in multiple formats (EPUB, paperback PDF, audiobook). It updates the current feature set, researches industry best practices, and provides a phased implementation plan.

**Core Philosophy:** *Write the novel. Make it simple while writing. Formatting is later. Have the entire project together — not the novel text here and metadata somewhere else. All together. EPUB, paperback, audio all start with the same story text, but each needs something different. Put everything into one project.*

---

## Level 1: Root Folder Types (Project Structure)

These are the **top-level folders** every UmbraEdit project contains. When a new project is created, all of these are shown with sample content.

| # | Folder Type | Category | Purpose | Best Practice Source |
|---|-------------|----------|---------|---------------------|
| 1 | **Novel** | Story | Chapters, scenes, story partitions | Industry standard: manuscript structure |
| 2 | **Plot** | Notes | Outlines, subplots, story beats | Save the Cat, Story Grid, Snowflake Method |
| 3 | **Characters** | Notes | Character sheets, arcs, relationships | Character Bible, Dramatica, Psychology-based |
| 4 | **Locations/Worlds** | Notes | Settings, world-building, maps | World-building bibles, Fantasy/SciFi standards |
| 5 | **Timeline** | Notes | Chronology, parallel timelines, flashbacks | Aeon Timeline, Plottr, historical fiction standards |
| 6 | **Objects** | Notes | Key items, artifacts, MacGuffins | Object tracking in mystery/thriller |
| 7 | **Entities** | Notes | Organizations, factions, companies | Political thriller, epic fantasy standards |
| 8 | **Custom** | Notes | User-defined tracking categories | Flexibility for genre-specific needs |
| 9 | **Templates** | System | Document templates for new content | DRY principle, consistency |
| 10 | **Archive** | System | Hidden from outlines/manuscript, searchable | Non-destructive editing |
| 11 | **Trash** | System | Soft delete with recovery | Safety net |
| 12 | **Front Matter** | Publication | Book front matter sections | Chicago Manual of Style, ISBN standards |
| 13 | **Metadata** | Publication | ISBN, BISAC, cover, blurb, keywords | ISBN Agency, BISAC, ONIX, Dublin Core |
| 14 | **Back Matter** | Publication | Book back matter sections | Chicago Manual of Style, academic standards |

---

## Level 2: Detailed Specifications

### 1. NOVEL (Story) — Core Manuscript

**Best Practices Researched:**
- **Three-Act Structure** (Syd Field): Setup → Confrontation → Resolution
- **Save the Cat Beat Sheet** (Blake Snyder): 15 beats across 3 acts
- **Story Grid** (Shawn Coyne): Global genre, obligatory scenes, conventions
- **Snowflake Method** (Randy Ingermanson): Progressive expansion
- **Seven-Point Story Structure** (Dan Wells): Hook → Plot Turn 1 → Pinch 1 → Midpoint → Pinch 2 → Plot Turn 2 → Resolution

**Folder Structure:**
```
Novel/
├── Partitions/          # Story partitions (Act I, II, III or custom)
│   ├── Act I/
│   ├── Act II/
│   └── Act III/
├── Chapters/
│   ├── Chapter 1/
│   │   ├── Scene 1.md
│   │   ├── Scene 2.md
│   │   └── Scene 3.md
│   └── Chapter 2/
└── Scenes/              # Flat scene list (alternative view)
```

**Document Types:**
| Type | Purpose | Metadata |
|------|---------|----------|
| Chapter | Container for scenes | `chapter: 1`, `title: "Opening"` |
| Scene | Actual prose | `pov: "protagonist"`, `location: "home"`, `time: "morning"`, `tags: ["inciting-incident"]` |
| Partition | Structural divider | `label: "Act I"`, `type: "act|part|book"` |

**Sample Content for New Project:**
```markdown
# Chapter 1: The Ordinary World

## Scene 1: Morning Routine
**POV:** Protagonist | **Location:** Apartment | **Time:** 7:00 AM

The alarm didn't wake her — the smell of burnt toast did.

> **Tags:** `opening-image`, `setup`
> **Word Count Target:** 1,500
```

---

### 2. PLOT (Notes) — Story Architecture

**Best Practices Researched:**
- **Save the Cat:** 15 beats with specific page percentages
- **Story Grid:** Global genre → obligatory scenes → conventions
- **Dramatica:** Throughlines (Main Character, Influence Character, Relationship, Overall Story)
- **Plottr/Scrivener templates:** Visual timeline + beat cards

**Structure:**
```
Plot/
├── Beat Sheet/
│   ├── Opening Image.md
│   ├── Theme Stated.md
│   ├── Setup.md
│   ├── Catalyst.md
│   ├── Debate.md
│   ├── Break into Two.md
│   ├── B Story.md
│   ├── Fun and Games.md
│   ├── Midpoint.md
│   ├── Bad Guys Close In.md
│   ├── All Is Lost.md
│   ├── Dark Night of the Soul.md
│   ├── Break into Three.md
│   ├── Finale.md
│   └── Final Image.md
├── Subplots/
│   ├── Romance.md
│   ├── Mystery.md
│   └── Character Arc.md
└── Story Bible.md
```

**Each Beat Document:**
```markdown
# Catalyst (Inciting Incident)
**Beat #:** 4 | **Target Page:** ~12% | **Actual:** Chapter 1, Scene 3

**What Happens:** Protagonist receives the letter that changes everything.

**Why It Matters:** Forces protagonist out of comfort zone.

**Links:** → Chapter 1, Scene 3 | Character: Protagonist | Subplot: Mystery
```

---

### 3. CHARACTERS (Notes) — Character Bible

**Best Practices Researched:**
- **Character Bible** (TV writing): Physical, psychological, sociological, backstory
- **Psychology-based:** MBTI, Enneagram, Big Five, trauma responses
- **Dramatica:** Archetypes (Protagonist, Antagonist, Guardian, Contagonist, Reason, Emotion, Sidekick, Skeptic)
- **Save the Cat:** "Save the Cat" moment, "Glass" (flaw), "Want vs Need"

**Structure:**
```
Characters/
├── Main/
│   ├── Protagonist.md
│   ├── Antagonist.md
│   ├── Love Interest.md
│   └── Mentor.md
├── Supporting/
│   ├── Sidekick.md
│   ├── Skeptic.md
│   └── Family.md
├── Minor/
│   └── [Group documents]
└── Relationship Map.md
```

**Character Document Template:**
```markdown
# Protagonist Name
**Archetype:** Protagonist / Hero | **MBTI:** INFP | **Enneagram:** 4w5

## Basics
- **Age:** 28 | **Birthday:** March 15 | **Height:** 5'6"
- **Occupation:** Archivist | **Location:** Boston

## Core
- **Want:** To prove her late mother's research was valid
- **Need:** To trust others and accept help
- **Lie She Believes:** "I can only rely on myself"
- **Ghost/Wound:** Mother's death dismissed as madness

## Physical
- **Appearance:** [description]
- **Distinguishing Features:** [scar, habit, etc.]
- **Voice/Speech Pattern:** [formal, hesitant, uses metaphors]

## Psychology
- **Strengths:** Persistent, observant, empathetic
- **Weaknesses:** Isolates, overthinks, avoids conflict
- **Fears:** Being wrong, abandonment, obscurity
- **Values:** Truth, loyalty, quiet courage

## Arc
- **Starting State:** Isolated, defensive, seeking validation
- **Midpoint Shift:** Accepts partnership, shares burden
- **Climax Choice:** Risks reputation for truth
- **Ending State:** Connected, confident, at peace

## Relationships
- **Antagonist:** Intellectual rival, personal history
- **Love Interest:** Challenges isolation, offers trust
- **Mentor:** Represents what she could become

## Tags
`protagonist`, `pov-character`, `arc-positive`, `introvert`
```

---

### 4. LOCATIONS/WORLDS (Notes) — Setting Bible

**Best Practices Researched:**
- **World-building Bible** (Fantasy/SciFi): Geography, history, magic systems, politics, economy, religion
- **Setting as Character:** Mood, atmosphere, constraints, opportunities
- **Real-world Research:** Historical accuracy, cultural sensitivity, sensory details

**Structure:**
```
Locations/
├── Primary/
│   ├── Protagonist's Home.md
│   ├── Workplace.md
│   └── Key Meeting Place.md
├── Secondary/
│   ├── Childhood Home.md
│   ├── Rival's Lair.md
│   └── Secret Location.md
├── World Building/
│   ├── Geography.md
│   ├── History Timeline.md
│   ├── Magic/Tech System.md
│   ├── Politics/Factions.md
│   ├── Economy/Trade.md
│   ├── Culture/Religion.md
│   └── Language/Naming.md
└── Maps/ (references to image files)
```

**Location Document Template:**
```markdown
# Protagonist's Apartment
**Type:** Primary Setting | **Frequency:** High | **Mood:** Claustrophobic, safe, cluttered

## Sensory Details
- **Sight:** Stacks of books, dim light, dust motes
- **Sound:** Radiator clanking, distant sirens, page turns
- **Smell:** Old paper, coffee, rain on windows
- **Touch:** Worn desk edge, cold floorboards
- **Taste:** Bitter coffee, dry mouth from stress

## Significance
- **Symbolizes:** Isolation, intellectual life, stagnation
- **Changes:** Gets invaded (Act II), transformed (Act III)

## Practical
- **Address:** 42 Beacon St, Apt 3B, Boston
- **Floor Plan:** [sketch reference]
- **Access:** Walk-up, 3rd floor, sticky lock

## Scene Inventory
- Chapter 1, Scene 1: Opening image
- Chapter 3, Scene 2: Argument with mentor
- Chapter 12, Scene 1: Breakthrough moment

## Tags
`primary`, `indoors`, `protagonist-space`, `symbolic`
```

---

### 5. TIMELINE (Notes) — Chronology Management

**Best Practices Researched:**
- **Aeon Timeline:** Visual, parallel tracks, event dependencies, character ages
- **Plottr:** Visual timeline with plot lines, character arcs, subplots
- **Historical Fiction:** Real dates + fictional events, calendar systems
- **Non-linear Narratives:** Flashbacks, parallel timelines, time jumps

**Structure:**
```
Timeline/
├── Master Timeline.md           # Visual grid/table
├── Character Timelines/
│   ├── Protagonist.md
│   ├── Antagonist.md
│   └── Supporting.md
├── Plot Threads/
│   ├── Main Plot.md
│   ├── Romance Subplot.md
│   └── Mystery Subplot.md
├── Historical Events.md         # Real-world anchors
└── Calendar System.md           # If fictional calendar
```

**Master Timeline Format (Grid/Table):**
| Date/Time | Main Plot | Romance | Mystery | Protagonist | Antagonist | Notes |
|-----------|-----------|---------|---------|-------------|------------|-------|
| Day 1 AM | Inciting incident | — | Letter arrives | Receives letter | Sends letter | Opening |
| Day 1 PM | — | Meet cute | — | Coffee shop | Watching | Beat 5 |
| Day 3 | First threshold | — | First clue | Leaves home | Moves pieces | Act I end |

**Features Needed:**
- Parallel tracks (columns) for plot lines, characters
- Color coding by type (plot, character, historical)
- Filtering by track, character, date range
- Export to CSV/image
- Conflict detection (character in two places)

---

### 6. OBJECTS (Notes) — Item Tracking

**Best Practices Researched:**
- **MacGuffin Tracking:** Who has it, when, where, condition
- **Mystery/Thriller:** Evidence chain, clues, red herrings
- **Fantasy:** Artifacts, weapons, magical items with rules
- **Heist/Caper:** Target items, tools, getaway items

**Structure:**
```
Objects/
├── Key Objects/
│   ├── The Letter.md
│   ├── Mother's Journal.md
│   └── Ancient Artifact.md
├── Recurring Props/
│   ├── Protagonist's Necklace.md
│   └── Antagonist's Ring.md
└── Clues/Evidence/
    ├── Torn Page.md
    └── Photograph.md
```

**Object Document Template:**
```markdown
# The Letter
**Type:** MacGuffin / Plot Device | **Status:** Active

## Description
Handwritten, sealed with red wax, addressed to protagonist.

## Properties
- **Origin:** Antagonist
- **Contents:** [spoiler]
- **Physical:** Cream paper, fountain pen, red wax seal

## Chain of Custody
| Chapter/Scene | Holder | Location | Condition | Notes |
|---------------|--------|----------|-----------|-------|
| Ch 1, Sc 3 | Protagonist | Apartment | Sealed | Received |
| Ch 5, Sc 2 | Protagonist | Bag | Opened | Read |
| Ch 10, Sc 1 | Antagonist | Office | Damaged | Stolen |

## Significance
- **Plot Function:** Inciting incident, climax key
- **Symbolic:** Truth, mother's voice, choice

## Tags
`macguffin`, `inciting-incident`, `climax-key`, `document`
```

---

### 7. ENTITIES (Notes) — Organizations & Factions

**Best Practices Researched:**
- **Political Thriller:** Government agencies, conspiracies, jurisdictions
- **Epic Fantasy:** Nations, guilds, religions, magical orders
- **Sci-Fi:** Corporations, federations, alliances, resistance cells
- **Organizational Charts:** Hierarchy, leadership, resources, goals

**Structure:**
```
Entities/
├── Factions/
│   ├── The Archive.md
│   ├── The Order.md
│   └── The Resistance.md
├── Organizations/
│   ├── Boston Historical Society.md
│   └── University Department.md
├── Key Figures/
│   ├── Leader: Archive Director.md
│   └── Agent: Antagonist.md
└── Relationship Map.md
```

**Entity Document Template:**
```markdown
# The Archive
**Type:** Secret Organization | **Alignment:** Neutral/Lawful | **Power:** High

## Overview
Ancient institution preserving dangerous knowledge. Public face: historical society.

## Structure
- **Director:** [Name] — Ruthless, believes in mission
- **Archivists:** Field agents, researchers, enforcers
- **Resources:** Vast library, artifacts, political influence

## Goals
- **Public:** Preserve history, educate
- **Secret:** Control dangerous knowledge, prevent misuse
- **Conflict:** Protagonist's mother discovered something they want buried

## Resources
- **Locations:** Main vault (Beacon Hill), safe houses worldwide
- **Artifacts:** [List]
- **Personnel:** ~200 active, 1000+ support

## Relationships
- **Antagonist:** Loyal agent, rising star
- **Protagonist:** Target (unknowing), daughter of threat
- **Mentor:** Former archivist, defector

## Tags
`organization`, `antagonist-faction`, `secret-society`, `high-resources`
```

---

### 8. CUSTOM (Notes) — Extensible Categories

**Best Practices Researched:**
- **Genre-specific:** Magic systems, tech specs, alien species, legal cases, medical details
- **User-defined taxonomies:** Tags, custom fields, templates
- **Notion/Airtable flexibility:** Views, filters, relations

**Implementation:**
- User creates custom folder types with:
  - Custom name & icon
  - Custom document template
  - Custom fields (text, select, date, relation, checkbox)
  - Custom views (list, grid, board, calendar)

---

### 9. TEMPLATES (System) — Document Starters

**Built-in Templates:**
| Template | Use Case | Fields |
|----------|----------|--------|
| Chapter | New chapter | title, number, summary |
| Scene | New scene | pov, location, time, tags, word-count-target |
| Character | New character | name, archetype, role, basics, arc |
| Location | New setting | name, type, sensory, significance |
| Plot Beat | Beat sheet entry | beat-number, description, links |
| Timeline Event | Timeline entry | date, tracks, characters, description |
| Object | New item | name, type, chain-of-custody |
| Entity | New faction | name, type, structure, goals |
| Front Matter Section | Publication | section-name, pagination, placement |
| Metadata Field | Publication | field-name, format, language |

**User Templates:** Saved from any document → "Save as Template"

---

### 10. ARCHIVE (System) — Hidden Storage

**Behavior:**
- Excluded from: Outline view, manuscript build, tag scanner, search (optional)
- Included in: Project backup, full-text search (if enabled), manual browse
- Use cases: Cut scenes, old drafts, research notes, alternate endings

---

### 11. TRASH (System) — Soft Delete

**Behavior:**
- Excluded from everything
- "Empty Trash" = permanent delete (with confirmation)
- "Restore" moves back to original folder
- Auto-empty after 30 days (configurable)

---

### 12. FRONT MATTER (Publication) — Book Front Matter

**Best Practices Researched:**
- **Chicago Manual of Style (17th ed.):** Standard order, pagination, placement
- **ISBN Agency / Bowker:** Required elements for registration
- **Industry Standards:** Recto/verso rules, suppressed headers/footers
- **Audiobook:** Different front matter (no TOC, no page numbers)

**Standard Order (Print):**

| Order | Section | Pagination | Display # | Placement | Header/Footer |
|-------|---------|------------|-----------|-----------|---------------|
| 1 | Half Title (Bastard Title) | Roman (i) | Hidden | Recto | Suppressed |
| 2 | Series Title / Frontispiece | Roman (ii) | Hidden | Verso | Suppressed |
| 3 | Title Page | Roman (iii) | Hidden | Recto | Suppressed |
| 4 | Copyright Page | Roman (iv) | Hidden | Verso | Suppressed |
| 5 | Dedication | Roman (v) | Hidden | Recto | Suppressed |
| 6 | Epigraph | Roman (vi) | Hidden | Recto/Verso | Suppressed |
| 7 | Table of Contents | Roman | Visible | Recto | Standard Front |
| 8 | List of Illustrations/Tables | Roman | Visible | Recto | Standard Front |
| 9 | Foreword | Roman | Visible | Recto | Standard Front |
| 10 | Preface | Roman | Visible | Recto | Standard Front |
| 11 | Acknowledgments | Roman | Visible | Recto | Standard Front |
| 12 | Introduction | Arabic (1) | Visible | Recto | Standard Body |

**Audiobook Front Matter:**
| Order | Section | Notes |
|-------|---------|-------|
| 1 | Title, Author, Narrator | Read aloud |
| 2 | Copyright | Abbreviated |
| 3 | Dedication | Optional |
| 3 | Start of Story | Chapter 1 |

**Ebook Front Matter:** Flexible; TOC generated automatically; page numbers suppressed.

**Sample Document:**
```markdown
# Dedication
**Order:** 5 | **Pagination:** Roman (v) | **Display:** Hidden | **Placement:** Recto | **Header/Footer:** Suppressed

For my mother, who taught me that stories are the only immortality we have.
```

---

### 13. METADATA (Publication) — Book Identity & Distribution

**Best Practices Researched:**
- **ISBN Agency / Bowker:** 13-digit ISBN per format/edition
- **BISAC Subject Headings:** 2-3 codes max, specific as possible
- **ONIX 3.0:** Industry standard metadata exchange
- **Dublin Core:** Library/academic metadata
- **Keywords/SEO:** 7-11 keywords, long-tail, genre-specific
- **Cover Specs:** Retailer requirements (Amazon KDP, IngramSpark, Draft2Digital, ACX)

**Common (All Formats/Languages):**

| Field | Format | Example | Required |
|-------|--------|---------|----------|
| Author | Text | "Jane Doe" | Yes |
| Publisher | Text | "Doe Press" | Yes |
| Publisher Icon | Image (1:1, 500px) | [logo.png] | No |
| Author Icon | Image (1:1, 500px) | [author.jpg] | No |
| Source Language | ISO 639-1 | "en" | Yes |
| Search Terms | Comma-separated (max 250 chars) | "mystery, boston, archives, female protagonist" | Yes |
| Categories/Genre | Text | "Fiction > Mystery > Historical" | Yes |
| BISAC Codes | 2-3 codes | "FIC022000, FIC031000, FIC019000" | Yes |
| ISBN-13 (Print) | 13 digits | 978-1-234567-89-0 | Yes* |
| ISBN-13 (Ebook) | 13 digits | 978-1-234567-90-6 | Yes* |
| ISBN-13 (Audio) | 13 digits | 978-1-234567-91-3 | Yes* |

**Per-Language (Repeat for each translation):**

| Field | Format | Specs |
|-------|--------|-------|
| Cover (Epub) | Image | 1600×2560px, RGB, JPEG/PNG, <5MB |
| Cover (Paperback) | Image (full wrap) | Calculated: spine width + 2×trim + bleed, 300 DPI, CMYK, PDF |
| Cover (Audiobook) | Image | 2400×2400px, square, JPEG/PNG, <5MB |
| Blurb/Description | Text (max 4000 chars) | Hook + stakes + voice, no spoilers |
| Title | Text | Exact match cover |
| Subtitle | Text | Optional |
| Series Name | Text | Optional |
| Series Number | Integer | Optional |
| Maps/Graphics | Image list | For print/epub insertion |

**Sample:**
```markdown
# Metadata - English Edition

## Common
Author: Jane Doe
Publisher: Doe Press
Source Language: en
Search Terms: mystery, boston, archives, female protagonist, historical secrets
Categories: Fiction > Mystery > Historical; Fiction > Women
BISAC: FIC022000, FIC031000, FIC019000

## Language: English
Cover (Epub): cover_epub.jpg (1600×2560)
Cover (Paperback): cover_print.pdf (full wrap, 300 DPI, CMYK)
Cover (Audio): cover_audio.jpg (2400×2400)
Blurb: When archivist Emma discovers her mother's final letter...
Title: The Archive's Secret
Subtitle: A Boston Mystery
Series: The Archive Chronicles
Series Number: 1
Maps: boston_map.png, archive_floorplan.png
```

---

### 14. BACK MATTER (Publication) — Book End Matter

**Best Practices Researched:**
- **Chicago Manual of Style:** Standard order, Arabic pagination continues
- **Academic/Nonfiction:** Extensive endnotes, bibliography, index
- **Fiction:** Minimal — acknowledgments, about author, teaser
- **Series:** Next book excerpt, reading order
- **Audiobook:** Closing credits, narrator bio, production credits

**Standard Order (Print):**

| Order | Section | Pagination | Display # | Placement | Header/Footer |
|-------|---------|------------|-----------|-----------|---------------|
| 1 | Epilogue | Arabic (cont.) | Visible | Recto | Standard Body |
| 2 | Afterword / Author's Note | Arabic (cont.) | Visible | Recto | Standard Body |
| 3 | Request for Review | Arabic (cont.) | Visible | Recto | Standard Body |
| 4 | Appendix / Appendices | Arabic (cont.) | Visible | Recto | Standard Body |
| 5 | Endnotes / Notes | Arabic (cont.) | Visible | Recto | Standard Body |
| 6 | Glossary | Arabic (cont.) | Visible | Recto | Standard Body |
| 7 | Bibliography / References | Arabic (cont.) | Visible | Recto | Standard Body |
| 8 | Index | Arabic (cont.) | Visible | Recto | Two-Column Grid |
| 9 | About the Author | Arabic (cont.) | Visible | Recto | Suppressed/Standard |
| 10 | Also by Author / Next Book Teaser | Arabic (cont.) | Visible | Recto | Standard Body |
| 11 | Discussion Questions | Arabic (cont.) | Visible | Recto | Standard Body |
| 12 | Acknowledgments (if not in front) | Arabic (cont.) | Visible | Recto | Standard Body |

**Audiobook Back Matter:**
| Order | Section | Notes |
|-------|---------|-------|
| 1 | Audio Closing Credits | Title, author, narrator, producer, director, engineer, music |
| 2 | About the Author | Read aloud |
| 3 | Next Book Teaser | Optional |

**Ebook Back Matter:** Flexible; links to review, newsletter, next book.

---

## Level 3: Manuscript Build & Export

### Output Formats

| Format | Engine | Key Features |
|--------|--------|--------------|
| **EPUB 3** | pandoc + custom CSS | Reflowable, accessibility, TOC, cover, metadata |
| **Paperback PDF** | LaTeX (xelatex) | Trim sizes, margins, gutter, bleed, CMYK, PDF/X-1a |
| **Hardcover PDF** | LaTeX (xelatex) | Case wrap, dust jacket, endsheets |
| **Audiobook Script** | Custom | Chapter markers, character cues, pronunciation guide |
| **DOCX** | pandoc | Editor/agent submission, tracked changes |
| **HTML** | pandoc | Web preview, newsletter |
| **Markdown** | Native | Backup, version control |

### Build Configuration (per project)

```yaml
# manuscript.yml
project: "The Archive's Secret"
version: 1.0
outputs:
  epub:
    enabled: true
    css: "custom.css"
    cover: "cover_epub.jpg"
    font: "EB Garamond"
    font-size: 11pt
    line-height: 1.6
    margins: "1.5in"
  paperback:
    enabled: true
    trim: "5.5x8.5in"
    margins: {top: "0.75in", bottom: "0.75in", inside: "0.875in", outside: "0.625in"}
    gutter: "0.125in"
    bleed: "0.125in"
    color: false
    pdf-standard: "PDF/X-1a:2001"
    font: "EB Garamond"
    font-size: 11pt
    headers: "author|title"
    page-numbers: bottom-center
  hardcover:
    enabled: false
  audiobook:
    enabled: true
    narrator-cues: true
    pronunciation-guide: "pronunciation.yml"
  docx:
    enabled: true
    style: "manuscript-submission"
```

---

## Phased Implementation Plan

### Phase 1: Foundation (Weeks 1-4) — *Core Project Structure*
**Goal:** New project creates all 14 root folders with sample content.

| Task | Deliverable |
|------|-------------|
| 1.1 | Project scaffold: 14 root folders auto-created |
| 1.2 | Sample documents in each folder (templates populated) |
| 1.3 | Novel folder: Chapter/Scene structure with sample |
| 1.4 | Plot folder: Beat sheet template (Save the Cat) |
| 1.5 | Characters folder: Character bible template |
| 1.6 | Locations folder: Setting template |
| 1.7 | Timeline folder: Grid view + sample data |
| 1.8 | Objects/Entities/Custom: Empty with "Add First" prompt |
| 1.9 | Templates folder: Built-in templates loaded |
| 1.10 | Archive/Trash: Functional with UI |
| 1.11 | Front Matter: All 12 sections with samples |
| 1.12 | Metadata: Common + Language sections with samples |
| 1.13 | Back Matter: All 12 sections with samples |
| 1.14 | Project settings: manuscript.yml created |

**Acceptance:** New project opens with complete structure, user can immediately start writing.

---

### Phase 2: Writing & Organization (Weeks 5-8) — *Daily Workflow*
**Goal:** Efficient writing, linking, and navigation.

| Task | Deliverable |
|------|-------------|
| 2.1 | Scene/Chapter editor: Markdown + metadata header |
| 2.2 | Tag system: `@tag`, `#tag`, `[[wiki-link]]` syntax |
| 2.3 | Cross-references: Characters, locations, objects, entities from scenes |
| 2.4 | Outline view: Collapsible tree, drag-reorder, word counts |
| 2.6 | Split view: Editor + outline / Editor + reference |
| 2.7 | Full-text search + filter by tag/folder/character |
| 2.8 | Writing stats: Session, daily, project totals |
| 2.9 | Focus mode: Typewriter scroll, hide UI |
| 2.10 | Auto-save + version history (local snapshots) |

---

### Phase 3: Planning & Analysis (Weeks 9-12) — *Story Architecture*
**Goal:** Visual planning tools integrated with manuscript.

| Task | Deliverable |
|------|-------------|
| 3.1 | Beat sheet UI: 15 beats, progress tracking, scene links |
| 3.2 | Timeline view: Grid with parallel tracks, drag-drop events |
| 3.3 | Character arc tracker: Visual arc per character |
| 3.4 | Relationship map: Graph view (characters, entities, locations) |
| 3.5 | Plot board: Kanban-style (Idea → Outline → Draft → Revise → Done) |
| 3.6 | Subplot manager: Track threads across beats/scenes |
| 3.6 | Conflict detector: Timeline overlaps, character in two places |
| 3.7 | Story bible dashboard: Quick access to all reference material |

---

### Phase 4: Publication Pipeline (Weeks 13-16) — *Professional Output*
**Goal:** One-click publish-ready files for all formats.

| Task | Deliverable |
|------|-------------|
| 4.1 | Manuscript build engine: pandoc + LaTeX + custom templates |
| 4.2 | EPUB 3: Validation (epubcheck), accessibility, metadata |
| 4.3 | Paperback PDF: Trim sizes, PDF/X-1a, IngramSpark/KDP ready |
| 4.4 | Hardcover PDF: Case wrap, dust jacket, spine calculation |
| 4.5 | Audiobook script: Chapter markers, character cues, pronunciations |
| 4.6 | Cover generator: Template-based (epub, print wrap, audio square) |
| 4.7 | Metadata validator: ISBN, BISAC, ONIX, retailer requirements |
| 4.7 | Build presets: "KDP", "IngramSpark", "Draft2Digital", "ACX" |
| 4.8 | Pre-flight check: Orphans, widows, broken links, missing images |
| 4.9 | Batch build: All formats + checksums + release notes |

---

### Phase 5: Advanced & Polish (Weeks 17-20) — *Power User Features*
**Goal:** Differentiation, workflow integration, collaboration.

| Task | Deliverable |
|------|-------------|
| 5.1 | Custom folder types: User-defined schemas, fields, views |
| 5.2 | Collaboration: Comments, suggestions, change tracking |
| 5.3 | Sync: Git integration, cloud backup (optional) |
| 5.4 | Import/Export: Scrivener, Word, Google Docs, Markdown |
| 5.5 | Plugin system: Lua/Python API for extensions |
| 5.6 | Themes: Custom editor themes, syntax highlighting |
| 5.7 | Accessibility: Screen reader, high contrast, keyboard nav |
| 5.8 | Performance: Large projects (100k+ words), lazy loading |
| 5.9 | Documentation: User guide, video tutorials, API docs |
| 5.10 | Beta program: Feedback loop, crash reporting, telemetry (opt-in) |

---

## New Project Creation — Sample Data Specification

When user clicks **"New Project"**, this exact structure appears:

```
My Novel/
├── Novel/
│   ├── Partitions/
│   │   ├── Act I.md (sample: "Setup — Introduce world, protagonist, inciting incident")
│   │   ├── Act II.md (sample: "Confrontation — Rising action, midpoint, all is lost")
│   │   └── Act III.md (sample: "Resolution — Climax, falling action, new equilibrium")
│   ├── Chapters/
│   │   └── Chapter 1/
│   │       ├── Scene 1.md (sample: Opening image, POV, setting, 1500 word target)
│   │       ├── Scene 2.md (sample: Theme stated, character introduction)
│   │       └── Scene 3.md (sample: Setup, world-building, stakes)
│   └── Scenes/ (flat view, auto-synced)
├── Plot/
│   ├── Beat Sheet/
│   │   ├── 01 Opening Image.md
│   │   ├── 02 Theme Stated.md
│   │   ... (all 15 beats with descriptions)
│   ├── Subplots/
│   │   ├── Romantic.md
│   │   └── Mystery.md
│   └── Story Bible.md
├── Characters/
│   ├── Main/
│   │   ├── Protagonist.md (full template populated)
│   │   ├── Antagonist.md
│   │   └── Love Interest.md
│   ├── Supporting/
│   │   ├── Mentor.md
│   │   └── Sidekick.md
│   └── Relationship Map.md
├── Locations/
│   ├── Primary/
│   │   ├── Protagonist Home.md (sensory template)
│   │   └── Workplace.md
│   ├── World Building/
│   │   ├── Geography.md
│   │   ├── Magic System.md
│   │   └── Politics.md
│   └── Maps/ (placeholder)
├── Timeline/
│   ├── Master Timeline.md (grid with sample rows)
│   ├── Character Timelines/
│   └── Plot Threads/
├── Objects/
│   ├── Key Objects/
│   │   └── The Letter.md (chain of custody sample)
├── Entities/
│   ├── Factions/
│   │   └── The Organization.md
├── Custom/ (empty, "Create Custom Folder" button)
├── Templates/
│   ├── chapter.md
│   ├── scene.md
│   ├── character.md
│   ├── location.md
│   ├── beat.md
│   ├── timeline-event.md
│   ├── object.md
│   └── entity.md
├── Archive/ (empty, explanation text)
├── Trash/ (empty, explanation text)
├── Front Matter/
│   ├── 01 Half Title.md
│   ├── 02 Title Page.md
│   ├── 03 Copyright.md
│   ├── 04 Dedication.md
│   ├── 05 Epigraph.md
│   ├── 06 Table of Contents.md
│   ├── 07 Foreword.md
│   ├── 08 Preface.md
│   ├── 09 Acknowledgments.md
│   ├── 10 Introduction.md
│   └── README.md (pagination guide)
├── Metadata/
│   ├── Common.md (all fields with examples)
│   └── Language - English.md (cover specs, blurb, ISBNs)
├── Back Matter/
│   ├── 01 Epilogue.md
│   ├── 02 Afterword.md
│   ├── 03 Review Request.md
│   ├── 04 Appendix.md
│   ├── 05 Endnotes.md
│   ├── 06 Glossary.md
│   ├── 07 Bibliography.md
│   ├── 08 Index.md
│   ├── 09 About Author.md
│   ├── 10 Next Book Teaser.md
│   └── 11 Discussion Questions.md
└── manuscript.yml (build config with defaults)
```

---

## Research Sources & References

### Story Structure
- Snyder, B. *Save the Cat! Writes a Novel* (2019)
- Coyne, S. *The Story Grid* (2015)
- Ingermanson, R. *How to Write a Novel Using the Snowflake Method* (2014)
- Field, S. *Screenplay: The Foundations of Screenwriting* (2005)
- Wells, D. *Seven Point Story Structure* (blog/lectures)
- Weiland, K.M. *Structuring Your Novel* (2013)

### Character Development
- Truby, J. *The Anatomy of Story* (2007)
- Cron, L. *Story Genius* (2016)
- Dunne, D. *The Dramatica Theory* (1993/2004)
- Edson, M. *The Character Bible* (TV writing standard)

### World-Building
- *The Kobold Guide to Worldbuilding* (2012)
- *Worldbuilding* (Stack Exchange / Reddit communities)
- *Aeon Timeline* documentation & templates

### Publishing Standards
- *Chicago Manual of Style*, 17th Edition (2017)
- *ISBN Users' Manual* (International ISBN Agency, 2017)
- *BISAC Subject Headings* (Book Industry Study Group, 2023)
- *ONIX for Books 3.0* (EDItEUR)
- *EPUB Accessibility 1.0* (W3C)
- *PDF/X-1a:2001* (ISO 15930-1)
- *ACX Audiobook Production Requirements* (Amazon)
- *KDP Print Guidelines* (Amazon)
- *IngramSpark File Requirements*

### Software Prior Art
- Scrivener (project structure, compile)
- Plottr (timeline, beat sheet)
- Aeon Timeline (parallel tracks)
- Notion/Obsidian (linking, databases)
- Atticus/Vellum (formatting)
- Atticus (all-in-one)

---

## Success Metrics

| Metric | Target |
|--------|--------|
| New project → first word | < 30 seconds |
| Scene creation → editing | < 5 seconds |
| Cross-reference insert | < 3 clicks |
| Full build (all formats) | < 60 seconds |
| EPUB validation | 0 errors (epubcheck) |
| PDF/X compliance | Pass (verapdf) |
| User retention (30-day) | > 60% |
| Support tickets (formatting) | < 5% of total |

---

## Appendix: Glossary

| Term | Definition |
|------|------------|
| **Beat** | A structural unit of story (Save the Cat: 15 beats) |
| **POV** | Point of View character for a scene |
| **MacGuffin** | Object that drives plot but has no intrinsic value |
| **Recto/Verso** | Right-hand / left-hand page in print |
| **Bastard Title** | Half title page (title only, no author/publisher) |
| **ISBN** | International Standard Book Number (13-digit) |
| **BISAC** | Book Industry Standards and Communications subject codes |
| **ONIX** | Online Information Exchange (book metadata standard) |
| **PDF/X** | PDF subset for reliable print reproduction |
| **CMYK** | Cyan/Magenta/Yellow/Black (print color space) |
| **Trim Size** | Final page dimensions after cutting |
| **Gutter** | Inner margin for binding |
| **Bleed** | Extra image area trimmed off |
| **Widow/Orphan** | Single line at top/bottom of page |

---

*End of Document*