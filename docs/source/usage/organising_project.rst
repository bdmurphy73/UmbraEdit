.. _docs_usage_project:

***********************
Organising Your Project
***********************

Your project is organised into a set of top-level folders called **Root Folders**, each with a specific
purpose. Your project documents and notes are stored under these root folders. All the content of
your project is available in the **Project Tree** panel on the left side of the main window.

.. figure:: images/fig_project_tree.png

   The **Project Tree** populated with example documents.

Each line in the project tree shows the name of each item, its word count (or alternatively character
count), an icon for the document's :ref:`active status <docs_usage_project_active>`, and a custom
icon for the document's :ref:`importance/status label <docs_usage_project_status>`. These are
covered later in this section.

You can add, view, and edit documents in the project tree by right-clicking on them. Some features
are also available in the toolbar above the tree.


.. _docs_usage_project_roots:

How Root Folders Work
=====================

Projects are structured into a set of top-level folders called **Root Folders**. They are visible in
the project tree at the left side of the main window. Each type of root folder has a distinct icon
and purpose.

The documents that make up your story go into a root folder of type **Novel**. Your notes and
reference material go into the other root folders. The separation isn't just for organisation — it
also determines how you can reference these notes later using tags and cross-references (see
:ref:`docs_usage_tags_refs`).

A new project may not have all root folders present, but you can add the ones you need from the
project tree toolbar.

The intended usage of each type of root folder is listed below. However, aside from the **Novel**
folder, no restrictions are enforced by UmbraEdit on what you put in them — you can adapt them to
your workflow.


Root Folder Types
-----------------

**Novel** (Story)
   This is where you put the documents that are part of your story. You can create multiple Novel
   folders if you wish (e.g., for multiple books in a series), but various parts of the application
   assume each Novel folder belongs to only one novel.

   The Novel folder can contain documents for chapters, scenes, and story partitions. How this is
   indicated via headings is covered in :ref:`docs_usage_headings`.

**Plot** (Notes)
   Keep notes and outlines of your story plots here. This is particularly useful if you have outlines
   for subplots. You can make references to these subplot notes from your scene documents using
   ``@plot:`` tags.

**Characters** (Notes)
   Character notes go here. For your main characters, you may want one document per character.
   For smaller characters you can put multiple into the same document. In your chapters and scenes
   you can reference these as point-of-view or focus characters using ``@pov:`` and ``@char:`` tags.

**Locations** (Notes)
   Document the locations where your story takes place here. Reference them from chapters and scenes
   with ``@setting:`` tags.

**Timeline** (Notes)
   If your story has multiple plot timelines or jumps in time within the same plot, use this folder
   type to track them. Reference with ``@time:`` tags.

**Objects** (Notes)
   Important objects in your story (e.g., a magical artifact that changes hands) can be tracked here.
   Reference with ``@object:`` tags.

**Entities** (Notes)
   Organisations, companies, factions, or other groups that are part of the plot. Reference with
   ``@entity:`` tags.

**Custom** (Notes)
   Use this for anything not covered by the above categories. You can add multiple Custom folders
   and rename them to suit your needs.

**Research** (Notes)
   A dedicated folder for research materials, reference images, interview notes, and background
   reading. Documents here are excluded from tag scanning and manuscript builds by default, making
   it a safe place for raw research material.

**Translation Guide** (Guide)
   This folder holds **Guide** documents used by the translation workflow: analysis (intent,
   subtext, register), style guides, glossaries, and language-specific guidance. See
   :ref:`umbra_translation_guide` for details.

**Front Matter** (Front Matter)
   Holds page-type instances for the front of your book: title page, copyright, dedication,
   table of contents, foreword, etc. These are created via the **Pages** system — see
   :ref:`docs_usage_front_back_matter`.

**Back Matter** (Back Matter)
   Holds page-type instances for the back of your book: epilogue, acknowledgments, about the
   author, appendices, etc. Created via the **Pages** system.

**Templates**
   Any document added under this root folder becomes available as a template when creating new
   documents. See :ref:`docs_usage_project_documents_templates`.

**Archive**
   For documents you want out of your main project but don't want to delete. Contents are ignored
   by the tag scanner, outline views, and manuscript builds.

**Trash**
   Standard trash folder. Items here can be permanently deleted. Content doesn't appear anywhere
   else in UmbraEdit.

.. tip::

   Root folders have standard names, but you can **rename them** to whatever you want via the
   right-click context menu. The type (and its behaviour) stays the same.


.. _docs_usage_project_folders:

Regular Folders
===============

You can add regular folders anywhere in the project tree. They are purely for organising documents
into meaningful sections and can be collapsed/hidden when not needed.

When UmbraEdit processes your project (e.g., building a manuscript), **folders are ignored** — only
the order of the documents themselves matters. Use folders freely for visual organisation.


.. _docs_usage_project_documents:

Documents
=========

You can add documents anywhere in the project tree. Documents can be children of other documents,
making it easy to associate scenes with their chapter, or organise hierarchical notes.

The name shown in the project tree is a **label** — it's not linked to any heading in the document
text. Think of it as a file name. You can rename any item at any time.

Documents come in two types:

**Novel Documents**
   These make up your story. They can only be added under a **Novel** type root folder (or
   **Archive**). Their heading structure (``#``, ``##``, ``###``) determines chapters, scenes, and
   partitions. See :ref:`docs_usage_headings`.

**Project Notes**
   Notes, research, character sketches, outlines, etc. Can be added anywhere, including under
   **Novel** folders. If placed under a Novel folder, they are not treated as part of the story by
   default (their class is "Note", not "Novel").

You can convert between the two types where both are allowed (right-click → **Convert To**). You
can also convert folders into documents.

Documents can be **split** by headings or **merged** together — useful for starting with large
structural documents and splitting them as you write. See :ref:`docs_ui_split_merge`.


.. _docs_usage_project_documents_templates:

Document Templates
------------------

To create a template (e.g., a character note template):

1. Add a **Templates** root folder (right-click project root → **Add Root Folder → Templates**).
2. Create a document inside it with your desired boilerplate.
3. If the template's first line is a title (``# Title``), the title text will be replaced with the
   new document's label when created.

The template will appear in the **Add Item** menu in the project tree toolbar.


.. _docs_usage_project_active:

Active and Inactive Documents
=============================

A document can be set **Active** or **Inactive** (right-click → **Active** / **Inactive**). This
changes the icon in the project tree's status column.

- **Active** (default) — Included in manuscript builds.
- **Inactive** — Excluded from manuscript builds by default. Think of it as a whole-document
  "out-take" — you keep it in place without moving it to Archive.

You can override the exclusion at build time. See :ref:`docs_ui_manuscript_selection`.


.. _docs_usage_project_status:

Importance and Status Labels
============================

Each document or folder can have a **Status** label (for Novel documents) or **Importance** label
(for Notes). These are custom labels with icons that you define in **Project Settings → Labels**.
UmbraEdit doesn't use them for any logic — they're purely for your organisation.

- **Status** (Novel folders): e.g., *Draft*, *Revised*, *Final*, *Published*
- **Importance** (Notes folders): e.g., *Main Character*, *Major*, *Minor*, *Background*

Whether a document uses Status or Importance depends on its root folder type: Novel-type folders
use Status; all others use Importance.

Configure your labels in **Project Settings → Labels** (see :ref:`docs_ui_projects_settings_labels`).


Next Steps
==========

- :ref:`docs_usage_headings` — How headings create chapters, scenes, and partitions
- :ref:`docs_usage_tags_refs` — Tagging and cross-referencing system
- :ref:`docs_ui_split_merge` — Splitting and merging documents
- :ref:`docs_ui_manuscript_selection` — Manuscript build options