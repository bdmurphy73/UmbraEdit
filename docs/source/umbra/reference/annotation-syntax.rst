Annotation Syntax Reference
===========================

.. _umbra_reference_annotation_syntax:

This is the complete syntax reference for all annotations used in UmbraEdit manuscripts.


%Voice: Line
============

Paragraph-level audio metadata. Place immediately before the paragraph.

.. code-block:: md

   %Voice: spk=alice tone=calm:2 ntone=narrator_neutral lang=en scope=scene

Keys:
-----

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| ``spk`` | string | Dialogue | Speaker tag (character tag or ``~one_off``) |
| ``src`` | string | No | ``machine`` = proposal; absent = author |
| ``tone`` | string | No | Dialogue tone key (+ optional ``:1-3``) |
| ``ntone`` | string | No | Narration tone key |
| ``lang`` | string | No | BCP 47 language code |
| ``scope`` | string | No | ``scene`` = scene-level narration tone |

Rules:
- One per paragraph, immediately before it.
- ``spk`` and ``ntone`` mutually exclusive in effect.


@speaker Reference
==================

Default speaker for a section (chapter/scene). Used by machine proposals.

.. code-block:: md

   @speaker: alice


Attribution Spans
=================

Mark dialogue tags for audiobook attribution handling.

.. code-block:: md

   "Hello," [attr]said Alice.[/attr]
   "Who?" [attr:alice]asked the woman.[/attr]

Forms:
- ``[attr]inner[/attr]`` — Inner text contains speaker name.
- ``[attr:tag]inner[/attr]`` — Explicit tag when inner text ambiguous.


Utterance Override
==================

Per-utterance JSON override.

.. code-block:: md

   [utt:{"voice":"v_abc123","pause_after_ms":800}]text[/utt]

Fields: ``voice``, ``pause_after_ms``, ``skip``, ``tone``, ``toneI``, ``lang``.


@tag
====

Define a unique tag on a heading.

.. code-block:: md

   @tag: alice | Alice Liddell

Format: ``@tag: TagName | Display Name`` (display name optional).


@attr, @alias
=============

Entity attributes and aliases (in entity notes).

.. code-block:: md

   @attr: slot | 1
   @attr: voice_matrix | v_abc123
   @alias: Ally


Reference Keywords
==================

.. csv-table:: Reference Keywords
   :header: "Keyword", "Target Folder", "Purpose"
   :widths: 20, 30, 50

   ``@pov``, Characters, Point-of-view character
   ``@focus``, Characters, Focus character
   ``@char``, Characters, Other characters
   ``@speaker``, Characters, Speaker for dialogue
   ``@plot``, Plot, Subplot reference
   ``@time``, Timeline, Timeline reference
   ``@location``/``@setting``, Locations, Scene location
   ``@object``, Objects, Object reference
   ``@entity``, Entities, Organisation/faction
   ``@custom``, Custom, Custom category
   ``@mention``, Any, Mentioned but not present
   ``@story``, Novel, Cross-reference novel document
   ``@guide``, Guide, Guide document reference
   ``@chapter``, Guide, Chapter for guide
   ``@srchash``, Guide, Source paragraph hash
   ``@status``, Guide, Guide status (draft/approved)
   ``@lang``, Guide, Guide language (BCP 47)


Other Annotations
=================

| Syntax | Purpose |
|--------|---------|
| ``%`` | Plain comment (excluded from manuscript optionally) |
| ``%Synopsis:`` | Chapter/scene summary |
| ``%Short:`` | Story element description |
| ``%Footnote.key:`` | Footnote text |
| ``%~`` | Ignored text (never in output) |
| ``%Para:`` | Translation paragraph note |
| ``{{variable}}`` | Template variable |
| ``{charN attr}`` | Character slot token |
| ``[image:assetId|caption]`` | Asset reference |
| ``[br]`` | Forced line break |
| ``[vspace:N]`` | Vertical space (N blank paragraphs) |
| ``[new page]`` | Page break |
| ``[b]``/``[i]``/``[s]``/``[u]``/``[m]``/``[sup]``/``[sub]`` | Formatting shortcodes |
| ``[footnote:key]`` | Footnote reference |


Character Slot Tokens
=====================

``{charN}`` or ``{charN attr}`` where N = slot number, attr = ``fn``/``mn``/``ln``/``nick``/``title``/``suffix``/``full_name`` (default).


Template Variables
==================

``{{book.title}}``, ``{{formats.paperback.isbn}}``, ``{{custom.myKey}}`` — resolved at build.