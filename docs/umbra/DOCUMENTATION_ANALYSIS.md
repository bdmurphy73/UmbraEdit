# UmbraEdit Documentation Analysis

**Generated:** December 22, 2026  
**Purpose:** Complete audit of documentation stubs vs. implemented features

---

## 1. Complete Stub Inventory (70 stubs)

### By Feature Owner

| Owner | Count | Pages |
|-------|-------|-------|
| core-team | 31 | book-data/metadata, book-data/review-notes, credits-and-license, developer/architecture, developer/branding, developer/hooks, developer/testing, developer/upstream-sync, developer/writing-docs, introduction/what-is-umbraedit, introduction/concepts, introduction/tour, introduction/installation, introduction/coming-from-novelwriter, output/build-formats, output/epub, output/print-pdf, reference/error-messages, reference/faq, reference/file-formats, reference/glossary, reference/keywords, reference/schemas, reference/troubleshooting, safety-and-sync/backups, safety-and-sync/compare-and-merge, safety-and-sync/file-checks-and-repair, safety-and-sync/history-and-drafts, series-and-import/series-bible, tutorials/first-book, tutorials/speakers-and-voices |
| P09 | 16 | names-and-voices/annotation-syntax, entity-sheets, pronunciation, speakers, spoken-units, tone-narration-attribution, tones, voices, output/audiobook-package, reference/annotation-syntax, reference/voice-matrix-format, tutorials/prepare-an-audiobook, tutorials/speakers-and-voices |
| P15 | 5 | admin/connecting-to-a-store, safety-and-sync/conflicts, safety-and-sync/sync-and-offline, tutorials/work-on-two-devices |
| P16 | 5 | admin/umbrastore-server, translation/analysing-chapters, translation/editions, translation/guide, translation/translation-prompts, tutorials/translate-a-book |
| P19 | 5 | book-data/character-tokens, book-data/covers, book-data/front-and-end-matter, output/publishing, tutorials/publish |
| P03 | 4 | book-data/assets, book-data/images-in-text, series-and-import/import-review, series-and-import/importing-a-word-manuscript |
| P33 | 4 | automation/command-line, automation/local-api, automation/machine-proposals, reference/api |
| P02 | 1 | safety-and-sync/checks |
| generated | 10 | reference/checks-catalog, reference/cli, reference/commands, reference/quick-reference, reference/release-notes, reference/settings, reference/shortcuts |

---

## 2. Feature Implementation Status (from GAPS.md + code review)

### Fully Implemented (Core Logic Complete)
| Feature | Module | Key Functions | GUI Gaps |
|---------|--------|--------------|----------|
| **Annotation Syntax / Voice Lines** | `voiceline.py` | `parseVoiceLine`, `formatVoiceLine`, `VoiceData` | Tokenizer shortcode integration (G25) |
| **Entity Sheets** | `sheet.py` | `EntityRow`, `SheetManager`, `iterEntities`, slot assignment | Table dock, tone-set dialog, undo integration |
| **Pronunciation** | `pronunciation.py` | `getPronunciation`, `markAsWritten`, `exportLexicon`, lexicon export | Dock GUI, preview button, untracked names section |
| **Voice Matrix** | `voicematrix.py` | `VoiceStore`, `getVoice`, lexicon-style registry | Voice picker dock, audition, narrator creation |
| **Speaker Authoring** | `speakers.py` | `chipForParagraph`, `enterProposal`, `applySpeaker`, `resolvePick`, `splitParagraph`, `mergeParagraphs`, review flags, attribution checking | Annotate mode (Alt+Shift+A), picker popup (Alt+S), Speakers dock, editor underlines |
| **Tone/Narration/Attribution** | `voice.py` | `parseTone`, `effectiveDialogueTone`, `effectiveNarrationTone`, `parseAttrSpans`, `effectiveDrop` | Tone picker (Alt+T), scene tone command, attribution picker (Alt+A) |
| **Utterance Derivation** | `utterances.py` | `deriveUtterances`, `iterUnits`, `parseUttSpans`, `effectiveUtteranceSpeaker` | Export dialog, editor cues, override command |
| **Sync Client** | `sync/client.py` | `SyncClient.push`, `pull`, `syncOnce`, three-way merge, outbox | Status bar chip, QThread worker, conflict panel/dialog |
| **Edition Management** | `edition.py` | `createEdition`, `loadEdition`, `saveEdition`, `getAlignment`, `setAlignment`, `glossary`, `markAsTranslated` | Edition creation command, edition dock, alignment UI |
| **Translation System** | `translate.py` | `buildTranslationJob`, `runTranslationJobLocal`, `importTranslationResult`, prompt building | Local model GUI, external tool export, review view, per-paragraph actions |
| **DOCX Ingest** | `ingest/` | Full pipeline: intake, prepass, convert, classify, split, syntax, propose, output, gates | GUI review dialog, progress, undo import |
| **Book Metadata** | `metadata.py` | `Metadata`, `load/save`, `formatValues`, `getValue`/`setValue`, `resolveVariables`, ISBN validation | Book tab GUI, sidecar hooks, tokenizer hook wiring |
| **Covers** | `covers.py` | `CoverStore`, validation (EPUB/audiobook/print), `coversForBuild` | Book tab GUI, sidecar hooks |
| **Assets** | `assets.py` | `AssetStore`, content-addressed, role-based validation, SVG sanitization, dedup | None (fully implemented) |
| **Page Types** | `pages.py` | `PageManager`, schema validation, variants, template rendering, `createDefaultPages` | Page form dock, new-project wizard, variants GUI |
| **Audio Package** | `audio.py` | `AudioPackageBuilder`, `deriveUtterances`, manifest, lexicon, voice matrices | Chapter-level build, full book build |
| **Publish Package** | `publish.py` | `PublishPackageBuilder`, manuscript.md, assets, covers, audio, EPUB, PDF, manifest, Pandoc verification | None (fully implemented) |
| **Review Annotations** | `annotations.py` | Data model, `[mark]` tags, orphan detection, merge by id | Dock GUI, commands (Alt+N, Reply, etc.) |
| **Character Tokens** | `tokens.py` | `findTokens`, `resolveTokens`, `{charN attr}` syntax, `preprocessText` | Highlighter style, inline prompt, viewer underline |
| **Guide / Translation Analysis** | `guide.py` | `GuideParser`, `GuideDoc`, `ParaNote`, `@guide`/`@chapter`/`@srchash` keywords | Guide dock, chapter identity, editor markers |
| **Series Bible** | `series.py` | `createSeries`, bible entities, voice/tone inheritance, slot allocation | Characters table integration, token integration |

### Partially Implemented (Core Logic + Some GUI)
| Feature | Module | Status |
|---------|--------|--------|
| **History/Drafts** | `history.py` | Core manager, snapshots, revision reading; GUI integration deferred |
| **Merge/Compare** | `merge.py` | Three-way unit merge implemented; GUI conflict resolution deferred |

### Gate Engine (Foundation)
| Feature | Module | Status |
|---------|--------|--------|
| **Gate Engine** | `gates.py` | Full rule registry, `requireGates`, `runGates`, scope-based evaluation; `requireGates` wiring into docbuild/audio flow deferred |

---

## 3. Orphaned Documentation Stubs (Stubs with NO corresponding code)

| Stub Page | Owner | Notes |
|-----------|-------|-------|
| `reference/error-messages` | core-team | No centralized error message catalog in code |
| `reference/faq` | core-team | No FAQ data source |
| `reference/file-formats` | core-team | Formats mentioned in publish.py but no reference page |
| `reference/glossary` | core-team | No glossary data source |
| `reference/keywords` | core-team | Keywords scattered in constants.py, no reference page |
| `reference/schemas` | core-team | JSON schemas exist inline but no consolidated reference |
| `reference/troubleshooting` | core-team | No troubleshooting data source |
| `developer/architecture` | core-team | No architecture document |
| `developer/branding` | core-team | Branding in BRAND_ASSETS.md but no developer page |
| `developer/hooks` | core-team | Hook names in hooks.py but no documentation |
| `developer/testing` | core-team | No testing guide |
| `developer/upstream-sync` | core-team | No upstream sync docs |
| `developer/writing-docs` | core-team | docs/umbra/dev/docs-style.md exists but not hooked |
| `introduction/what-is-umbraedit` | core-team | Overview needed |
| `introduction/concepts` | core-team | Core concepts needed |
| `introduction/tour` | core-team | UI tour needed |
| `introduction/installation` | core-team | Installation guide needed |
| `introduction/coming-from-novelwriter` | core-team | Migration guide needed |
| `tutorials/first-book` | core-team | Getting started tutorial |
| `tutorials/speakers-and-voices` | P09 | Tutorial for speaker/voice workflow |
| `output/build-formats` | core-team | Build format reference |
| `output/epub` | core-team | EPUB-specific details |
| `output/print-pdf` | core-team | Print PDF details |
| `safety-and-sync/backups` | core-team | No backup feature in code |
| `safety-and-sync/compare-and-merge` | core-team | `merge.py` exists but no compare UI |
| `safety-and-sync/file-checks-and-repair` | core-team | `verifyAssets` exists but no repair UI |
| `safety-and-sync/history-and-drafts` | core-team | `history.py` exists but no docs |
| `series-and-import/series-bible` | core-team | Series bible feature exists but doc is stub |
| `credits-and-license` | core-team | License headers in code but no credits page |

---

## 4. Orphaned Features (Major features in code with NO documentation)

| Feature | Module | Description | Priority |
|---------|--------|-------------|----------|
| **Asset Store** | `assets.py` | Content-addressed binary store with roles, validation, SVG sanitization, dedup | HIGH - core infrastructure |
| **Page Types System** | `pages.py` | Typed pages (front/back matter), variants per format, template rendering, default page set | HIGH - publishing workflow |
| **Publish Package Builder** | `publish.py` | Complete package: manuscript.md, assets, covers, audio, EPUB, PDF, manifest, Pandoc verification | HIGH - publishing workflow |
| **Audio Package Builder** | `audio.py` | Audio manifest, utterances, voice matrices, lexicon, pronunciation | HIGH - audiobook workflow |
| **DOCX Ingest Engine** | `ingest/` | Full pipeline: intake→prepass→convert→classify→split→syntax→propose→output, gates | HIGH - import workflow |
| **Review Annotations** | `annotations.py` | `[mark]` tags, orphan detection, merge by id | MEDIUM - collaboration |
| **Character Slot Tokens** | `tokens.py` | `{charN attr}` syntax, `preprocessText` hook | MEDIUM - templating |
| **Translation Guide / Analysis** | `guide.py` | `@guide` keywords, `ParaNote` fields, `analysisStatus` | HIGH - translation workflow |
| **Series Bible** | `series.py` | Shared entities across books, voice/tone inheritance | MEDIUM - series workflow |
| **History/Drafts** | `history.py` | Snapshot manager, revision reading | MEDIUM - safety |
| **Gate Engine** | `gates.py` | Rule registry, scopes, reporting | MEDIUM - quality |
| **Merge/Compare** | `merge.py` | Three-way unit merge | LOW - collaboration |
| **Utterance Derivation** | `utterances.py` | `deriveUtterances`, `iterUnits` | MEDIUM - audio prep |
| **Voice Store** | `voicestore.py` | Voice matrix registry, content-addressed | MEDIUM - audio |
| **Lexicon/Pronunciation Export** | `lexicon.py` | PLS/XML + JSON export | MEDIUM - audio/accessibility |

---

## 5. Recommended Documentation Structure Reorganization

### Current Problem
- 70 stubs spread across 14 sections
- Many core features completely undocumented
- Writer audience vs. programmer audience mismatch

### Proposed Structure

```
User Guide (UmbraEdit Manual)
├── Introduction
│   ├── What is UmbraEdit?
│   ├── Core Concepts
│   ├── Installation
│   └── Coming from novelWriter
├── Tutorials
│   ├── Your First Book
│   ├── Speakers and Voices
│   ├── Prepare an Audiobook
│   ├── Work on Two Devices
│   ├── Translate a Book
│   └── Publish
├── Writing
│   ├── The Editor
│   ├── Formatting
│   ├── Chapters and Scenes
│   ├── Tags and References
│   ├── Comments and Notes
│   ├── Search
│   ├── Statistics
│   ├── Split and Merge
│   └── Manuscript Build
├── Names and Voices
│   ├── Entity Sheets (Characters, Places, Things)
│   ├── Tones
│   ├── Pronunciation
│   ├── Voices
│   ├── Speakers
│   ├── Tone, Narration & Attribution
│   ├── Annotation Syntax
│   └── Spoken Units
├── Safety and Sync
│   ├── Checks (Gate Engine)
│   ├── History and Drafts
│   ├── Compare and Merge
│   ├── File Checks and Repair
│   ├── Sync and Offline
│   ├── Conflicts
│   └── Backups
├── Book Data
│   ├── Metadata and Variables
│   ├── Covers
│   ├── Assets (Images, Audio, Voice Matrices)
│   ├── Images in Text
│   ├── Front and End Matter (Page Types)
│   ├── Character Tokens
│   └── Review Notes
├── Translation
│   ├── Guide
│   ├── Analysing Chapters
│   ├── Editions
│   └── Translation Prompts
├── Series and Import
│   ├── Series Bible
│   ├── Importing a Word Manuscript (DOCX)
│   └── Import Review
├── Output
│   ├── Build Formats
│   ├── Print PDF
│   ├── EPUB
│   ├── Audiobook Package
│   └── Publishing
├── Automation
│   ├── Command Line
│   ├── Local API
│   └── Machine Proposals
├── Admin
│   ├── UmbraStore Server
│   └── Connecting to a Store
└── Reference
    ├── Annotation Syntax
    ├── Keywords
    ├── File Formats
    ├── Voice Matrix Format
    ├── Settings
    ├── Shortcuts
    ├── Commands
    ├── Checks Catalog
    ├── Error Messages
    ├── CLI
    ├── API
    ├── Schemas
    ├── Glossary
    ├── FAQ
    ├── Troubleshooting
    ├── Release Notes
    └── Quick Reference
```

---

## 6. Action Plan

### Phase 1: Core Writer Features (Week 1-2)
1. Introduction pages (5 stubs) - What is UmbraEdit, Concepts, Installation, Tour, Migration
2. Writing section (9 stubs) - Editor, Formatting, Chapters, Tags, Comments, Search, Statistics, Split/Merge, Manuscript Build
2. Tutorials (6 stubs) - First Book, Speakers & Voices, Audiobook, Two Devices, Translate, Publish

### Phase 2: Feature Deep-Dives (Week 3-4)
3. Names and Voices (8 stubs) - Sheets, Tones, Pronunciation, Voices, Speakers, Tone/Narration/Attribution, Annotation Syntax, Spoken Units
4. Book Data (7 stubs) - Metadata, Covers, Assets, Images, Front/End Matter, Character Tokens, Review Notes
5. Translation (4 stubs) - Guide, Analysing Chapters, Editions, Translation Prompts

### Phase 3: Advanced & Reference (Week 5-6)
6. Safety & Sync (7 stubs) - Checks, History, Compare/Merge, File Checks, Sync, Conflicts, Backups
7. Series & Import (3 stubs) - Series Bible, DOCX Import, Import Review
8. Output (5 stubs) - Build Formats, Print, EPUB, Audiobook, Publishing
9. Automation (3 stubs) - CLI, Local API, Machine Proposals
10. Admin (2 stubs) - UmbraStore Server, Connecting
11. Reference (20 stubs) - Split into user-facing and developer-facing

### Phase 4: New Documentation for Orphaned Features (Week 7+)
12. Asset Store
13. Page Types System
14. Publish Package
14. Audio Package
15. DOCX Ingest
15. Review Annotations
15. Character Tokens
15. Translation Guide
15. Series Bible
15. History/Drafts
15. Gate Engine

---

## 7. Writer-Focused Documentation Principles

For each page:
1. **What is this feature?** (one paragraph, no jargon)
2. **Why would I use it?** (writer benefit)
3. **How do I do it?** (step-by-step with screenshots)
4. **Key settings/parameters** (table with defaults)
5. **Examples** (realistic writer scenarios)
6. **Common problems** (troubleshooting)
7. **Related features** (cross-references)

---

## 8. Mapping Stubs to Implementation Status

| Stub | Module | Status | Action |
|------|--------|--------|--------|
| `book-data/metadata` | `metadata.py` | Core complete, GUI deferred | Write docs from `Metadata` class |
| `book-data/covers` | `covers.py` | Core complete, GUI deferred | Write docs from `CoverStore` |
| `book-data/assets` | `assets.py` | Fully implemented | Write docs from `AssetStore` |
| `book-data/images-in-text` | N/A | Referenced in features | Document `@Image` syntax |
| `book-data/front-and-end-matter` | `pages.py` | Core complete | Document page types |
| `book-data/character-tokens` | `tokens.py` | Core complete | Document `{charN}` syntax |
| `book-data/review-notes` | `annotations.py` | Core complete | Document `[mark]` tags |
| `translation/guide` | `guide.py` | Core complete | Document `@guide` keywords |
| `translation/analysing-chapters` | `guide.py` | Core complete | Document `ParaNote` fields |
| `translation/editions` | `edition.py` | Core complete | Document edition workflow |
| `translation/translation-prompts` | `translate.py` | Core complete | Document prompt template |
| `safety-and-sync/checks` | `gates.py` | Core complete | Document gate rules |
| `safety-and-sync/history-and-drafts` | `history.py` | Core complete | Document snapshots |
| `safety-and-sync/sync-and-offline` | `sync/client.py` | Core complete | Document sync workflow |
| `safety-and-sync/conflicts` | `sync/conflicts.py` | Core complete | Document conflict resolution |
| `series-and-import/importing-a-word-manuscript` | `ingest/` | Core complete | Document DOCX workflow |
| `series-and-import/import-review` | `gui/importreview.py` | Core complete | Document review dialog |
| `output/audiobook-package` | `audio.py` | Core complete | Document audio build |
| `output/publishing` | `publish.py` | Core complete | Document publish package |
| `automation/command-line` | CLI entry points | Partially implemented | Document CLI |
| `automation/local-api` | N/A | Not implemented | Mark as future |
| `automation/machine-proposals` | `proposer.py` | Core complete | Document proposals |
| `admin/umbrastore-server` | `umbrastore/server.py` | Core complete | Document server |
| `admin/connecting-to-a-store` | `sync/client.py` | Core complete | Document connection |

---

## 9. Next Steps

1. **Immediate:** Create the comprehensive stub list above as a tracking document
2. **This Week:** Write Introduction section (5 pages) + Writing section (9 pages)
3. **Next Week:** Tutorials (6 pages) + Names and Voices (8 pages)
4. **Ongoing:** Use the analysis to prioritize and write missing feature docs

---

*This analysis was generated by examining the full codebase (50+ Python modules), the GAPS.md file, docs-ownership.json, features-done.json, and the existing documentation stubs.*