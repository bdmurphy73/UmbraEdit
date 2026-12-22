Your First Book
===============

.. _umbra_tutorials_first_book:

Welcome! This tutorial walks you through creating your first book in UmbraEdit, from blank
project to a finished manuscript.

Prerequisites
=============

- UmbraEdit installed (see :doc:`../../introduction/installation`)
- Basic familiarity with Markdown (headings, bold, italic)


Step 1: Create a Project
========================

1. Launch UmbraEdit.
2. In the **Welcome** dialog, click **Create New Project**.
3. Enter:
   - **Title**: "My First Novel"
   - **Author**: Your name
   - **Language**: English (or your preferred language)
4. **Pre-fill project**: Select **"Create an example project"** to see a pre-populated
   structure, or leave as "Empty project" to start from scratch.
5. Choose a folder location and click **Create**.

UmbraEdit creates the project folder with:
- ``content/`` — Your manuscript documents
- ``umbra/`` — Metadata, sheets, settings (JSON sidecars)
- ``UEProject.UEx`` — Project tree (XML)


Step 2: Explore the Interface
=============================

- **Left: Project Tree** — Your documents, notes, and pages
- **Center: Editor** — Write your text here
- **Right: Viewer** — Live preview of the current document
- **Bottom: Status Bar** — Word count, sync status, gate status

Try clicking items in the project tree — the editor and viewer update.


Step 3: Set Up Your Book Metadata
=================================

1. Open the **Metadata** panel (left sidebar, book icon).
2. Fill in **Book** fields:
   - **Title**: "My First Novel"
   - **Author**: Your name
   - **Language**: en
   - **Copyright Year**: 2026
   - **Copyright Holder**: Your name
3. Enable formats you want to publish:
   - **Paperback** → Enter ISBN, publisher, publication date, trim size (5.5×8.5)
   - **EPUB** → Enter ISBN, publisher
   - **Audiobook** → Enter narrator (later), enable when ready
4. Add **Custom Fields** if needed (e.g., ``dedicationName``).


Step 4: Create Your First Chapter
=================================

1. In the Project Tree, right-click the **Novel** root folder → **Add Document**.
2. Name it "Chapter 1".
3. In the editor, write:

   .. code-block:: md

      ## Chapter 1: The Beginning

      The rain fell steadily on the cobblestones of Old Town.

      Detective Mara Voss pulled her collar tighter against the chill. Three years
      on the force had taught her that nothing good happened after midnight, but
      this case was different.

      ### Scene 1: The Call

      Her phone buzzed on the desk. *Unknown number.*

      %Voice: spk=mara tone=weary

      "Voss," she answered.

      ### Scene 2: The Crime Scene

      The alley smelled of copper and rain.

      "Detective Voss?" A uniformed officer approached.

      %Voice: spk=officer tone=professional

      "We found something you need to see."

4. Notice the **heading levels**:
   - ``##`` = Chapter
   - ``###`` = Scene
   - ``####`` = Section within scene


Step 5: Add Characters
======================

1. Right-click **Characters** root folder → **Add Document**.
3. Name it "Mara Voss".
4. Add:

   .. code-block:: md

      # Mara Voss

      @tag: mara | Mara Voss
      @attr: slot | 1
      @attr: fn | Mara
      @attr: ln | Voss
      @attr: nick | Voss

      Detective, 30s. Cynical but dedicated. Coffee addiction.

4. Repeat for "Officer" (slot 2).

Now you can use **character tokens** in your text:

.. code-block:: md

   {char1} pulled her collar tighter.  → Mara Voss pulled her collar tighter.
   {char1 fn} sighed.                   → Mara sighed.


Step 6: Try Annotate Mode (Speaker Authoring)
=============================================

1. Open your chapter document.
2. Press :kbd:`Alt+Shift+A` → **Annotate Mode** toggles on.
5. Gutter chips appear on dialogue paragraphs.
6. Click a chip → **Speaker Picker** opens.
7. Select "Mara Voss" → ``%Voice: spk=mara`` inserted.
8. Press :kbd:`Enter` at end of dialogue → **Machine proposes** next speaker (alternation).

Try it on your dialogue lines!


Step 7: Build Your Manuscript
=============================

1. **Tools → Manuscript Build** (or :kbd:`Ctrl+B`).
6. Choose **Format**: Paperback, EPUB, or HTML.
7. Click **Build**.
8. The output opens in your default viewer.

Check the output — you should see:
- Title page (``#!`` heading)
- Chapter 1 with scenes
- Scene separators
- Character tokens resolved (``{char1}`` → "Mara Voss")


Step 8: Run Quality Checks
==========================

**Tools → Run Checks** runs the gate engine:

- Missing metadata for enabled formats
- Unresolved character tokens
- Missing covers
- Invalid cross-references
- Open review annotations

Fix any **Block** issues before publishing.


What's Next?
============

| Topic | Tutorial |
|-------|----------|
| Organise a larger project | :doc:`organising_project` |
| Speaker authoring in depth | :doc:`../umbra/names-and-voices/speakers` |
| Character sheets & tokens | :doc:`../umbra/names-and-voices/entity-sheets` |
| Front/back matter pages | :doc:`../book-data/front-and-end-matter` |
| Build & publish | :doc:`../../output/publishing` |
| Audiobook production | :doc:`prepare_an_audiobook` |
| Translation workflow | :doc:`translate_a_book` |
| Multi-device sync | :doc:`work_on_two_devices` |


Common Issues
=============

| Problem | Solution |
|---------|----------|
| "Token unresolved" | Check slot number in character sheet matches ``{charN}`` |
| "Cover missing" | Add cover in Metadata → Format → Cover field |
| "Gate blocked: coverMissing" | Add cover image in Metadata → Format → Cover |
| "Speaker unassigned" | Use Annotate Mode (Alt+Shift+A) to assign speakers |
| "Chapter not numbered" | Check heading is ``## Chapter Title`` (level 2) |


Congratulations! 🎉
===================

You've created your first book in UmbraEdit! You now have a project with metadata, chapters,
characters, speaker annotations, and a built manuscript. Explore the other tutorials and
reference pages to go deeper.