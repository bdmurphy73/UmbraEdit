.. _docs_usage_tags_refs:

*******************
Tags and References
*******************

One of the core features of UmbraEdit is its **Tags and References** system. This is perhaps one
of the features that makes UmbraEdit different from other similar applications.

In UmbraEdit there are no forms or tables to fill in to define characters, locations, or other
elements of your story. Instead, you create documents in one of the root folders for notes. Within
these documents you set **tags** (unique identifiers). To annotate a scene with that character as
its point-of-view, you create a **reference** to the tag.

.. tip::

   If you find the Tags and Reference system difficult to follow, create a new project in the
   **Welcome** dialog and select **"Create an example project"** from "Pre-fill project". The
   example project contains several examples of tags and references.


.. _docs_usage_tags_refs_tags:

How to Use Tags
===============

The structure of your UmbraEdit project is inferred from **headings** within documents, not the
documents themselves (see :ref:`docs_usage_headings`). Metadata is associated with headings.

A **tag** is a unique identifier you define on a heading using the ``@tag`` keyword.

Basic format: ``@tag: TagName``

With display name: ``@tag: TagName | Display Name``

``TagName`` (Required)
   Unique identifier used for referencing. Must be unique across **all** documents.

``Display Name`` (Optional)
   Human-readable name used in manuscript builds (e.g., in chapter titles). If omitted, ``TagName``
   is used.

.. note::

   Only **one** tag per heading. The tag must be unique across **all** documents in the project.

After defining a tag, you can reference it in novel documents or cross-reference in notes. Tags
appear in the **Outline View** and **References** panel. The editor highlights valid tags with a
colour; invalid tags get a wiggly underline.

.. note::

   Tags are **not case sensitive**. They display with your chosen capitalisation but you can
   reference them with any case.

   Tags can have an optional display name for manuscript builds.

   You can now add tags to **Novel Documents** (chapters/scenes) for cross-referencing between
   chapters and from notes.

:bdg-info:`Example`

.. code-block:: md

   # Character: Jane Doe

   @tag: Jane | Jane Doe

   Some information about the character Jane Doe.

When this is in a **Characters** root folder, the tag "Jane" becomes available for character
references. It also appears in the **Character** tab of the **References** panel under the viewer.

.. note::

   The **root folder type** determines the tag's category. See :ref:`docs_usage_project_roots`.


.. _docs_usage_tags_refs_refs:

How to Use References
=====================

Each heading can contain references to tags from your notes. References are gathered by the
project index for the **Outline View** and other features.

Format: ``@keyword: value1, value2, ...`` (multiple values comma-separated).

Standard Reference Keywords
---------------------------

``@pov``
   Point-of-view character. Target: **Character** folder tag.

``@focus``
   Focus character (when different from POV). Target: **Character** folder tag.

``@char``
   Other characters in the scene. Target: **Character** folder tag. Exclude POV/focus if used.

``@plot``
   Plot or subplot advanced. Target: **Plot** folder tag.

``@time``
   Timeline(s) touched. Target: **Timeline** folder tag.

``@location`` / ``@setting``
   Location of the scene. Target: **Locations** folder tag.

``@object``
   Objects present. Target: **Objects** folder tag.

``@entity``
   Organisations/factions present. Target: **Entities** folder tag.

``@custom``
   Custom references. Target: **Custom** folder tag.

``@mention``
   Mentioned but not present (e.g., a character talked about). Target: **any** note tag.

``@story``
   Reference to another Novel Document (chapter/scene). Target: Novel document tags.


UmbraEdit-Specific Reference Keywords
-------------------------------------

``@speaker``
   Speaker tag for dialogue (used with ``%Voice:``). Target: **Character** folder tag with
   ``slot`` attribute. Used in annotate mode and speaker authoring.

``@guide``
   Reference a Guide document (analysis, style, glossary). Target: **Guide** folder tag.

``@chapter``
   Chapter identifier for Guide documents (``@chapter: chapter-01``).

``@srchash``
   Source paragraph hash for translation alignment (``@srchash: a1b2c3d4``).

``@status``
   Guide document status (``draft``, ``approved``).

``@lang``
   Language code for Guide documents (BCP 47, e.g., ``zh-Hans``).


Auto-Completion
---------------

Type ``@`` on a new line → auto-completer shows keywords, then after ``:`` suggests existing tags.
Use ``,`` for multiple references. Right-click an unknown reference → **Create Note for Tag** to
generate a note in the correct folder.

:bdg-info:`Example`

.. code-block:: md

   ## Chapter 1

   @pov: Jane
   @speaker: Jane

   ### Scene 1

   @char: John, Sam
   @plot: Main
   @location: River Crossing

   Once upon a time ...


Cross-References Between Notes
------------------------------

Notes can reference other notes the same way. In the document viewer, references become clickable
links (hold :kbd:`Ctrl` + click to follow). Exported HTML preserves these as links.

.. tip::

   If you cross-reference between notes and export as HTML, the cross-references become clickable
   links in the exported document.


Tag Index and Rebuild
----------------------

The editor highlights valid tags. If highlighting seems wrong, press :kbd:`F9` or use
**Tools → Rebuild Index**. The index regenerates on save, so this is rarely needed.


Next Steps
==========

- :ref:`docs_usage_project_roots` — Root folder types and tag categories
- :ref:`docs_usage_headings` — Heading structure for chapters/scenes
- :ref:`umbra_names_and_voices_speakers` — ``@speaker`` and ``%Voice:`` for audiobook
- :ref:`umbra_translation_guide` — ``@guide``, ``@chapter``, ``@srchash`` for translation