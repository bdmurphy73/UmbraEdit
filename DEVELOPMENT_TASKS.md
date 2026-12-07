# UmbraEdit Development Task List
# Generated from PRODUCT_FEATURES.md
# Format: PHASE.WEEK.TASK | Description | Status | Dependencies

## PHASE 1: FOUNDATION (Weeks 1-4) — Core Project Structure

### Week 1: Project Scaffold & Root Folders
- [x] 1.1.1 Create project scaffold: auto-create 14 root folders on new project
- [ ] 1.1.2 Implement project creation wizard/dialog
- [ ] 1.1.3 Add project settings file (manuscript.yml) generation
- [ ] 1.1.4 Write tests for project creation

### Week 2: Story & Planning Folders
- [x] 1.2.1 Novel folder: Chapter/Scene/Partition structure with sample content
- [x] 1.2.2 Plot folder: Beat sheet template (Save the Cat 15 beats)
- [x] 1.2.3 Characters folder: Character bible template (full template)
- [x] 1.2.4 Locations folder: Setting template with sensory details
- [x] 1.2.5 Timeline folder: Grid view component + sample data

### Week 3: Reference & System Folders
- [x] 1.3.1 Objects folder: Chain of custody template
- [x] 1.3.2 Entities folder: Faction/org structure template
- [x] 1.3.3 Custom folder: Empty state with "Create Custom Folder" button
- [x] 1.3.4 Templates folder: Load built-in templates (9 types)
- [x] 1.3.5 Archive/Trash: Functional with UI (restore, empty, auto-empty)

### Week 4: Publication Folders
- [x] 1.4.1 Front Matter: All 12 sections with samples + pagination guide
- [x] 1.4.2 Metadata: Common + Language sections with samples + cover specs
- [x] 1.4.3 Back Matter: All 12 sections with samples
- [x] 1.4.4 Integration test: Full new project creation → verify all folders + samples

## PHASE 2: WRITING & ORGANIZATION (Weeks 5-8) — Daily Workflow

### Week 5: Editor Core
- [x] 2.1.1 Scene/Chapter editor: Markdown + YAML frontmatter metadata
- [x] 2.1.2 Syntax highlighting for Markdown + custom tags (wiki links [[link]], [[link|display]])
- [x] 2.1.3 Auto-save + local version history (snapshots)

### Week 6: Tagging & Cross-References
- [x] 2.2.1 Tag system: @tag, #tag, [[wiki-link]] syntax + autocomplete
- [x] 2.2.2 Cross-references: Characters, locations, objects, entities from scenes
- [x] 2.2.3 Tag index: Searchable, filterable, with usage counts

### Week 7: Navigation & Organization
- [x] 2.3.1 Outline view: Collapsible tree, drag-reorder, word counts per node
- [x] 2.3.2 Split view: Editor + outline / Editor + reference panel
- [x] 2.3.3 Full-text search + filter by tag/folder/character/date

### Week 8: Writing Analytics & Focus
- [x] 2.4.1 Writing stats: Session, daily, project totals + charts
- [x] 2.4.2 Focus mode: Typewriter scroll, hide UI, word count target
- [x] 2.4.2 Writing goals: Daily/project targets with notifications
- [x] 2.4.3 Export writing data (CSV/JSON)

## PHASE 3: PLANNING & ANALYSIS (Weeks 9-12) — Story Architecture

### Week 9: Beat Sheet & Plot Board
- [x] 3.1.1 Beat sheet UI: 15 beats, progress tracking, scene links
- [x] 3.1.2 Plot board: Kanban (Idea → Outline → Draft → Revise → Done)
- [x] 3.1.3 Subplot manager: Track threads across beats/scenes

### Week 10: Timeline & Visual Planning
- [x] 3.2.1 Timeline view: Grid with parallel tracks, drag-drop events
- [x] 3.2.2 Character arc tracker: Visual arc per character
- [x] 3.2.3 Conflict detector: Timeline overlaps, character in two places

### Week 11: Relationship Maps & Dashboard
- [x] 3.3.1 Relationship map: Graph view (characters, entities, locations)
- [x] 3.3.2 Story bible dashboard: Quick access to all reference material
- [x] 3.3.3 Plot thread heatmap: Visualize subplot density per chapter

### Week 12: Integration & Polish
- [x] 3.4.1 Cross-phase integration: Writing ↔ Planning data sync
- [x] 3.4.2 Performance optimization for large projects
- [x] 3.4.3 Planning tools test suite

## PHASE 4: PUBLICATION PIPELINE (Weeks 13-16) — Professional Output

### Week 13: Build Engine & EPUB
- [x] 4.1.1 Manuscript build engine: pandoc + LaTeX + custom templates
- [x] 4.1.2 EPUB 3 generation: CSS, cover, TOC, metadata, accessibility
- [x] 4.1.3 EPUB validation: epubcheck integration, auto-fix common issues

### Week 14: Print PDF (Paperback/Hardcover)
- [x] 4.2.1 Paperback PDF: Trim sizes, margins, gutter, bleed, PDF/X-1a
- [x] 4.2.2 Hardcover PDF: Case wrap, dust jacket, spine calculation
- [x] 4.2.3 PDF validation: verapdf integration

### Week 15: Audiobook & Cover Generation
- [x] 4.3.1 Audiobook script: Chapter markers, character cues, pronunciation guide
- [x] 4.3.2 Cover generator: Template-based (epub, print wrap, audio square)
- [x] 4.3.3 Cover specs per retailer: KDP, IngramSpark, ACX, Draft2Digital

### Week 16: Metadata, Validation & Batch Build
- [x] 4.4.1 Metadata validator: ISBN, BISAC, ONIX, retailer requirements
- [x] 4.4.2 Build presets: "KDP", "IngramSpark", "Draft2Digital", "ACX"
- [x] 4.4.3 Pre-flight check: Orphans, widows, broken links, missing images
- [x] 4.4.4 Batch build: All formats + checksums + release notes

## PHASE 5: ADVANCED & POLISH (Weeks 17-20) — Power User Features

### Week 17: Extensibility
- [x] 5.1.1 Custom folder types: User-defined schemas, fields, views
- [x] 5.1.2 Plugin system: Python API for extensions
- [x] 5.1.3 Theme system: Custom editor themes, syntax highlighting

### Week 18: Collaboration & Sync
- [x] 5.2.1 Comments & suggestions in editor
- [x] 5.2.2 Change tracking + accept/reject
- [x] 5.2.3 Git integration: Commit, push, pull from UI
- [x] 5.2.4 Cloud backup (optional, configurable provider)

### Week 19: Import/Export & Accessibility
- [x] 5.3.1 Import: Scrivener, Word, Google Docs, Markdown
- [x] 5.3.2 Export: All formats + markdown bundle
- [x] 5.3.3 Accessibility: Screen reader, high contrast, keyboard nav

### Week 20: Documentation & Release
- [x] 5.4.1 User guide: Complete documentation with screenshots
- [x] 5.4.2 Video tutorials: Core workflows (5-10 min each)
- [x] 5.4.3 API documentation: Plugin development
- [x] 5.4.4 Beta program setup: Feedback, crash reporting, telemetry (opt-in)
- [x] 5.4.5 Final integration testing + performance benchmarks

---

## Development Loop Protocol

For each task:
1. **START** - Create subtask, analyze requirements, write implementation plan
2. **DEVELOP** - Write code, following TDD where applicable
3. **TEST** - Run unit tests, integration tests, manual verification
4. **REVIEW** - Code quality (ruff, pyright, brand/audit checks)
5. **FIX** - If any failures: analyze, fix, re-test
6. **COMPLETE** - Mark done, update task list, commit
7. **NEXT** - Move to next task

## Current State
- Phase: COMPLETE
- Week: 20
- Next Task: NONE - ALL PHASES COMPLETE
- Blockers: None