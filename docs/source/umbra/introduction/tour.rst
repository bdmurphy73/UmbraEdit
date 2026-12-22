Interface Tour
==============

A quick walkthrough of the UmbraEdit main window.

Main Window Layout
------------------

.. figure:: images/Main_scrn_Scene1.png
   :class: dark-light
   :align: center
   :width: 700

   UmbraEdit main window with default layout.

The window is divided into four main areas:

1. **Toolbar** (top) — File operations, build, tools, view toggles
2. **Project Tree** (left) — Document organisation
3. **Editor** (center) — Write your text
4. **Viewer** (right) — Live preview / rendered output

Toolbar
-------

| Button / Menu | Action |
|---------------|--------|
| **New** | Create new project |
| **Open** | Open existing project |
| **Save** | Save current document (Ctrl+S) |
| **Build** | Build manuscript (Ctrl+B) |
| **Publish** | Build publish package |
| **Audio** | Build audiobook package |
| **Tools** | Checks, settings, translation, sync |
| **View** | Toggle tree, viewer, full screen |

Project Tree (Left Sidebar)
---------------------------

The tree shows your project structure:

.. code-block:: text

   📁 My Novel
   ├── 📄 Novel
   │   ├── 📁 Chapter 1
   │   │   ├── 📄 Scene 1
   │   │   └── 📄 Scene 2
   │   └── 📄 Chapter 2
   ├── 📄 Notes
   │   ├── 📄 Characters
   │   │   └── 📄 Alice
   │   └── 📄 Outline
   ├── 📄 Guide
   │   ├── 📄 Style Guide
   │   │   └── 📄 Analysis: Chapter 1
   │   └── 📄 Glossary
   └── 📄 Pages
       ├── 📄 Title Page
       ├── 📄 Copyright
       └── 📄 Dedication

**Item types:**

| Icon | Type | Description |
|------|------|-------------|
| 📁 | Folder | Organisational grouping |
| 📄 | Novel document | Chapter or scene (manuscript body) |
| 📄 | Note | Research, character sketches, outlines |
| 📄 | Guide | Translation analysis, style guide, glossary |
| 📄 | Page | Front/back matter instance |

**Right-click context menu:**

- **New →** Document, Folder, Note, Guide, Page
- **Rename** — Change title (updates handle automatically)
- **Move to** — Reorganise
- **Duplicate** — Copy with new handle
- **Delete** — Move to trash (recoverable)
- **Properties** — View/edit metadata, handle, class

**Drag and drop** to reorder. The tree order = manuscript build order.

Editor (Center)
---------------

The editor is where you write. Key features:

### Syntax Highlighting

- **Headings** (``#`` ``##`` ``###``) — coloured by level
- **Bold/Italic** (``**`` ``*``) — styled
- **%Voice:** lines — distinct colour, chip in gutter
- **[attr] / [utt]** spans — underlined
- **{charN}** tokens — highlighted
- **{{variable}}** — highlighted
- **Comments** (``%``) — dimmed

### Gutter (Left Margin)

- **Line numbers**
- **Speaker chips** — coloured circles with initials (annotate mode)
- **Review flags** — amber dots for flagged lines
- **Breakpoints** — for debugging (future)

### Shortcuts (Editor)

| Shortcut | Action |
|----------|--------|
| Ctrl+S | Save |
| Ctrl+F | Find |
| Ctrl+H | Replace |
| Ctrl+G | Go to line |
| Ctrl+/ | Toggle comment |
| Tab / Shift+Tab | Indent / Dedent |
| Ctrl+D | Duplicate line |
| Alt+Up/Down | Move line up/down |
| Ctrl+Shift+K | Delete line |
| Ctrl+Shift+D | Duplicate selection |
| F11 | Toggle full screen |
| Ctrl+Shift+F | Format document |

### Annotate Mode (Speaker Authoring)

Toggle with **Alt+Shift+A** (or **View → Annotate Mode**):

- **Gutter chips** appear on dialogue paragraphs
- **Chip colours** = stable hash of speaker tag
- **Chip types:**
  - Solid = author-assigned speaker
  - Dashed = machine proposal (Enter alternation / unclosed quote)
  - Amber ``?`` = dialogue with no speaker
  - Amber flag = review needed
- **Click chip** → speaker picker (Alt+S)
- **Enter** at paragraph end → proposes next speaker (alternation / unclosed quote)

Viewer (Right Sidebar)
----------------------

The viewer shows a **live preview** of your document as it will appear in the manuscript build.

- **Markdown rendering** with UmbraEdit extensions
- **%Voice:** lines hidden (they're metadata)
- **[attr] / [utt]** spans rendered as attribution
- **{charN}** tokens resolved to character names
- **{{variable}}** resolved from metadata
- **Syntax highlighting** for code blocks

Toggle with **View → Viewer** or **Ctrl+Shift+V**.

Status Bar (Bottom)
-------------------

Shows:

- **Document info** — handle, word count, character count
- **Sync status** — 🟢 Synced / 🟡 Offline / 🔴 Conflict / ⚪ Not configured
- **Gate status** — ✅ Pass / ⚠️ Advisory / 🛑 Blocked
- **Encoding** — UTF-8
- **Line ending** — LF / CRLF

Document Classes
----------------

Each tree item has a **class** determining its role:

| Class | Icon | Purpose | Build Behavior |
|-------|------|---------|----------------|
| **Novel** | 📄 | Chapters/scenes | Included in manuscript body |
| **Note** | 📄 | Research, outlines | Excluded from manuscript |
| **Guide** | 📄 | Translation analysis | Excluded; used by translation tools |
| **Page** | 📄 | Front/back matter | Rendered via page type template |

Change class via **Properties → Class**.

Keyboard Navigation
-------------------

| Shortcut | Action |
|----------|--------|
| Ctrl+1 | Focus project tree |
| Ctrl+2 | Focus editor |
| Ctrl+3 | Focus viewer |
| Ctrl+Shift+T | Toggle tree |
| Ctrl+Shift+V | Toggle viewer |
| F6 | Cycle focus |
| Ctrl+P | Quick open (type document name) |
| Alt+Left/Right | Navigate history (back/forward) |

Customisation
-------------

- **Settings → Editor** — Font, size, line spacing, tab width, highlighting theme
- **Settings → Viewer** — Theme, font, width
- **Settings → Tree** — Show handles, show word counts, auto-expand
- **Settings → Appearance** — Light/dark/system theme, accent color

Next Steps
----------

- :doc:`../tutorials/first-book` — Create your first project
- :doc:`../usage/introduction` — Basic usage guide
- :doc:`../usage/organising_project` — Project organisation