Quick Reference
===============

.. _umbra_reference_quick_reference:

One-page cheat sheet for common UmbraEdit syntax and workflows.


Document Structure
==================

| Heading | Level | Meaning |
|---------|-------|---------|
| ``#`` | 1 | Partition (Part/Act) |
| ``##`` | 2 | Chapter |
| ``###`` | 3 | Scene |
| ``####`` | 4 | Section within scene |
| ``#!`` | 1 | Title page (excluded from TOC) |
| ``##!`` | 2 | Unnumbered chapter |
| ``###!`` | 3 | Soft scene break |


%Voice: Keys
============

.. code-block:: md

   %Voice: spk=alice tone=calm:2 ntone=narrator_neutral lang=en scope=scene

| Key | Values | Context |
|-----|--------|---------|
| ``spk`` | tag / ``~label`` | Dialogue |
| ``src`` | ``machine`` | Proposal |
| ``tone`` | key[:1-3] | Dialogue tone |
| ``ntone`` | key | Narration tone |
| ``lang`` | BCP 47 | Language |
| ``scope`` | ``scene`` | Scene narration tone |


Attribution Spans
=================

.. code-block:: md

   "Hi," [attr]said Alice.[/attr]
   "Who?" [attr:alice]asked the stranger.[/attr]


Attribution Drop
================

Same speaker on next dialogue → attribution dropped in audiobook.
Gate ``attribDropSameVoice`` (block) enforces review.


Speaker Authoring Shortcuts
===========================

| Shortcut | Action |
|----------|--------|
| ``Alt+Shift+A`` | Toggle Annotate Mode |
| ``Alt+S`` | Speaker picker |
| ``Enter`` (end of para) | Propose next speaker |
| Click gutter chip | Assign/change speaker |
| ``Ctrl+Shift+R`` | Toggle review flag |


Reference Keywords
==================

.. csv-table::
   :header: "Keyword", "Target", "Use"
   :widths: 20, 30, 50

   ``@pov``, Characters, POV character
   ``@focus``, Characters, Focus character
   ``@char``, Characters, Other characters
   ``@speaker``, Characters, Default speaker
   ``@plot``, Plot, Subplot
   ``@time``, Timeline, Timeline
   ``@location``/``@setting``, Locations, Location
   ``@object``, Objects, Object
   ``@entity``, Entities, Organisation
   ``@custom``, Custom, Custom
   ``@mention``, Any, Mentioned
   ``@story``, Novel, Cross-ref chapter
   ``@guide``, Guide, Guide doc
   ``@chapter``, Guide, Chapter ID
   ``@srchash``, Guide, Source hash
   ``@status``, Guide, draft/approved
   ``@lang``, Guide, BCP 47 lang


Tags & Attributes
=================

.. code-block:: md

   @tag: alice | Alice Liddell
   @attr: slot | 1
   @attr: voice_matrix | v_abc123
   @alias: Ally


Template Variables
==================

.. code-block:: md

   {{book.title}}
   {{book.author}}
   {{formats.paperback.isbn}}
   {{custom.dedicationName}}

Paths: ``book.*``, ``formats.FMT.*``, ``custom.*``


Character Tokens
================

.. code-block:: md

   {char1}           # full name
   {char1 fn}        # first name
   {char1 ln}        # last name
   {char1 nick}      # nickname
   {char1 full_name} # explicit full name


Formatting Shortcodes
=====================

.. csv-table::
   :header: "Code", "Effect"
   :widths: 30, 70

   ``[b]text[/b]``, Bold
   ``[i]text[/i]``, Italic
   ``[s]text[/s]``, Strike-through
   ``[u]text[/u]``, Underline
   ``[m]text[/m]``, Highlight
   ``[sup]text[/sup]``, Superscript
   ``[sub]text[/sub]``, Subscript
   ``[footnote:key]``, Footnote ref
   ``[br]``, Forced line break
   ``[vspace:N]``, N blank paragraphs
   ``[new page]``, Page break


Alignment & Indentation
=======================

.. csv-table::
   :header: "Syntax", "Effect"
   :widths: 30, 70

   ``>> text``, Right align
   ``text <<``, Left align
   ``>> text <<``, Centre
   ``> text``, Left indent
   ``text <``, Right indent
   ``> text <``, Both margins


Images & Assets
===============

.. code-block:: md

   [image:abc12345|Caption]

Assets managed in **Tools → Asset Manager** (role: Figure, Cover, VoiceMatrix, AudioSample).


Comments
========

.. csv-table::
   :header: "Prefix", "Purpose", "In Manuscript"
   :widths: 20, 40, 40

   ``%``, Plain note, Optional
   ``%Synopsis:``, Summary, Optional (formatted)
   ``%Short:``, Description, Optional (formatted)
   ``%Footnote.key:``, Footnote, Yes
   ``%~``, Ignored, Never
   ``%Voice:``, Audio metadata, Never (audio only)
   ``%Para:``, Translation note, Never (translation only)


Statistics Shortcodes
=====================

.. csv-table::
   :header: "Code", "Value"
   :widths: 40, 60

   ``[field:allWords]``, Total words
   ``[field:textWords]``, Words in text
   ``[field:titleWords]``, Words in headings
   ``[field:allChars]``, Total characters
   ``[field:textChars]``, Characters in text
   ``[field:paragraphCount]``, Paragraphs
   ``[field:titleCount]``, Headings


Manuscript Build
================

| Action | Shortcut |
|--------|----------|
| Build Manuscript | ``Ctrl+B`` |
| Run Checks (Gates) | ``Tools → Run Checks`` |
| Build Publish Package | ``Tools → Publish Package`` |
| Build Audiobook | ``Tools → Build Audiobook`` |


Annotate Mode
=============

| Shortcut | Action |
|----------|--------|
| ``Alt+Shift+A`` | Toggle Annotate Mode |
| ``Alt+S`` | Speaker picker |
| Click gutter chip | Assign speaker |
| ``Enter`` (end of dialogue) | Propose next speaker |
| ``Ctrl+Shift+R`` | Toggle review flag |
| ``Ctrl+Shift+S`` | Split paragraph |
| Select 2 paras → right-click → Merge | Merge paragraphs |


Translation
===========

| Action | Location |
|--------|----------|
| Create Edition | Tools → Translation → Create Edition |
| Build Translation Prompt | Tools → Translation → Build Prompt |
| Run Local Model | Tools → Translation → Run Local |
| Import Result | Tools → Translation → Import Result |
| Export Lexicon | Tools → Export Lexicon |


Sync
====

| Action | Location |
|--------|----------|
| Connect to Store | Tools → Sync → Connect |
| Push | Tools → Sync → Push |
| Pull | Tools → Sync → Pull |
| Resolve Conflicts | Tools → Sync → Conflicts |


Gates (Quality Checks)
======================

| Gate | Scope | Severity | Trigger |
|------|-------|----------|---------|
| ``coverMissing`` | Publish | Block | Enabled format missing cover |
| ``coverInvalid`` | Publish | Block | Cover wrong type/size/DPI |
| ``assetMissing`` | Publish/Audio | Block | Referenced asset not found |
| ``speakerUnassigned`` | Audio | Block | Dialogue without speaker |
| ``voiceMatrixMissing`` | Audio | Block | Unknown voice code |
| ``reviewOpen`` | Publish | Advisory/Block | Open review annotations |
| ``attribDropSameVoice`` | Audio | Block | Attribution dropped, same speaker |
| ``toneUnknown`` | Audio | Block | Unknown tone key |
| ``utteranceStale`` | Audio | Advisory | Content hash mismatch |