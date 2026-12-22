.. _docs_usage_howto:

*************
Tips & Tricks
*************

.. _Discussions Page: https://github.com/bdmurphy73/UmbraEdit/discussions

This is a growing list of helpful tips for getting the most out of UmbraEdit.

.. note::

   This section will be expanded over time. Contributions welcome — see `Discussions Page`_.


Your Project
============

.. dropdown:: How do I create a project from a template?
   :animate: fade-in-slide-down

   On the Welcome dialog's **Create New Project** form, select **"Prefill Project"** from the
   content of a different project. This is most useful if you have a dedicated template project
   with your preferred structure and settings.

.. dropdown:: How do I merge multiple documents into one?
   :animate: fade-in-slide-down

   Create a new folder, drag the documents to merge into it, right-click the folder → **Transform**
   → **Merge Documents in Folder**. The dialog lets you reorder before merging.
   See :ref:`docs_ui_split_merge`.

.. dropdown:: How do I share status/importance labels between projects?
   :animate: fade-in-slide-down

   Export labels from **Project Settings → Labels** (Status or Importance tab), then import them
   in another project.

.. dropdown:: How do I add introductory text to chapters?
   :animate: fade-in-slide-down

   Add text directly in the chapter document (level-2 heading) before the first scene (level-3
   heading). This works perfectly when you keep chapters and scenes as separate documents with
   scenes as children of the chapter in the project tree.

.. dropdown:: How do I distinguish soft vs. hard scene breaks?
   :animate: fade-in-slide-down

   Use ``### Scene Title`` for hard breaks (location/time jump) and ``###! Scene Title`` for soft
   breaks (POV shift, time passes). The **Manuscript Build** tool lets you format them differently
   (e.g., ``* * *`` for hard, blank paragraph for soft).
   See :ref:`docs_ui_manuscript_formatting_head_hard_soft`.

.. dropdown:: How do I set the manuscript language?
   :animate: fade-in-slide-down

   Set the project language in **Project Settings**. Override per-build with "Override Document
   Language" in Manuscript Build settings (BCP 47 codes: ``en``, ``de``, ``zh-Hans``, etc.).
   See :ref:`docs_contributing` to add languages.


The Application
===============

.. dropdown:: How can I increase the line height?
   :animate: fade-in-slide-down

   The Qt plain text editor doesn't support line height directly. Choose a font with larger leading
   (e.g., `Noto Sans <https://fonts.google.com/noto>`__ or `Noto Serif`).


Layout Tricks
=============

.. dropdown:: How do I create a table?
   :animate: fade-in-slide-down

   No native table support. Use tabs for column alignment — set tab width in **Preferences**.
   Editor and viewer tabs align. Best for notes; export fidelity not guaranteed.

.. dropdown:: How do I force a line break when line breaks are ignored?
   :animate: fade-in-slide-down

   In **Manuscript Build Settings**, disable **Preserve Hard Line Breaks**, then insert ``[br]``
   where you need forced breaks (e.g., cover page address lines). These are never ignored.

.. dropdown:: How do I turn off first-line indent for a specific paragraph?
   :animate: fade-in-slide-down

   Add explicit alignment (e.g., ``<<`` at end for left-align). Aligned paragraphs skip first-line
   indent. See :ref:`docs_usage_align_indent`.


UmbraEdit-Specific Tips
=======================

.. dropdown:: How do I quickly assign a speaker to dialogue?
   :animate: fade-in-slide-down

   Enable **Annotate Mode** (:kbd:`Alt+Shift+A`). Click the gutter chip on a dialogue paragraph,
   or press :kbd:`Alt+S` to open the speaker picker. Press :kbd:`Enter` at paragraph end for
   automatic alternation/unclosed-quote proposals.

.. dropdown:: How do I create a character token in my text?
   :animate: fade-in-slide-down

   Type ``{char1}`` for the character in slot 1. Use ``{char1 fn}`` for first name, ``{char1 ln}``
   for last name, etc. Slots are assigned in **Character Sheets** (``@tag`` with ``slot`` attr).

.. dropdown:: How do I insert a manuscript variable?
   :animate: fade-in-slide-down

   Type ``{{book.title}}``, ``{{formats.paperback.isbn}}``, ``{{custom.myKey}}``. Insert via
   **Insert → Variable**. Resolved at manuscript build from metadata.

.. dropdown:: How do I add an image to my manuscript?
   :animate: fade-in-slide-down

   1. **Tools → Asset Manager** → **Add Asset** (role: Figure).
   2. Note the asset ID (e.g., ``abc12345``).
   3. In text: ``[image:abc12345|Caption text]``.
   4. Images are content-addressed (SHA-256), deduplicated, stored in ``umbra/assets/``.

.. dropdown:: How do I create an edition for translation?
   :animate: fade-in-slide-down

   **Tools → Translation → Create Edition**. Enter edition ID (e.g., ``zh-Hans``) and language.
   Creates a sibling project folder (``MyBook-ed-zh-Hans/``) with paragraph alignment, glossary,
   and translation prompt template.

.. dropdown:: How do I import a Word manuscript?
   :animate: fade-in-slide-down

   **Tools → Import Manuscript (DOCX)...** → Select .docx file. Review the generated plan
   (headings, scenes, characters, metadata, page types), then commit. Creates undo record.

.. dropdown:: How do I run quality checks before publishing?
   :animate: fade-in-slide-down

   **Tools → Run Checks** (or **Manuscript Build → Run Gates**). Checks: missing covers, invalid
   assets, unresolved tokens, open review notes, speaker assignments, etc. Gates can block
   publish/audio builds.


Other Tools
===========

.. dropdown:: How do I convert to/from yWriter format?
   :animate: fade-in-slide-down

   Use the web tool at `peter88213.github.io/yw2nw <https://peter88213.github.io/yw2nw/>`__ for
   converting between yWriter and UmbraEdit projects.