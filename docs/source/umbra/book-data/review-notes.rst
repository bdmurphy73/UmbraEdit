Review Notes
============

.. _umbra_book_data_review_notes:

**Review Notes** (annotations) let you add collaborative feedback, editorial comments, and
revision tracking directly in your manuscript. They use the ``[mark]`` syntax and are stored
in ``umbra/review-notes.json`` and ``umbra/cache/review.json``.

Review notes are designed for **writer–editor collaboration** and **self-editing**, with
support for threading, status tracking, and export.


Creating a Review Note
======================

**Method 1: Selection + Shortcut**

1. Select text in the editor.
2. Press :kbd:`Alt+N` (or **Insert → Review Note**).
3. A ``[mark:id]`` shortcode is inserted at the selection boundaries.
4. The **Review** panel opens — type your note.

**Method 2: Right-Click Menu**

1. Select text → right-click → **Add Review Note**.
2. Same as above.

The generated mark ID is unique (ULID) and links the annotation to the text location.


Annotation Structure
====================

Each annotation has:

| Field | Description |
|-------|-------------|
| ``id`` | Unique ULID |
| ``handle`` | Document handle |
| ``start`` | Character offset in document |
| ``end`` | Character offset |
| ``text`` | Annotated text (snapshot) |
| ``kind`` | ``note``, ``comment``, ``suggestion``, ``question`` |
| ``status`` | ``open``, ``resolved``, ``rejected`` |
| ``author`` | Author ID |
| ``createdAt`` | ISO timestamp |
| ``replies`` | List of reply objects |

Replies support threading (reply to reply).


Review Panel
============

**View → Review Panel** (or **Tools → Review Notes**) shows all annotations:

- **Filter by**: Status (open/resolved/rejected), Kind, Author, Document
- **Sort by**: Date, Position, Status
- **Jump to location** — Click an annotation to open the document at that position
- **Inline actions**: Reply, Resolve, Reopen, Delete

The panel also shows **orphaned marks** (``[mark:id]`` with no matching annotation record) —
flagged by the ``annotationOrphan`` gate (advisory).


Annotation Kinds
================

| Kind | Icon | Use Case |
|------|------|----------|
| ``note`` | 📝 | General editorial note |
| ``comment`` | 💬 | Collaborative comment |
| ``suggestion`` | ✏️ | Suggested change |
| ``question`` | ❓ | Clarification needed |

Set kind when creating or edit in the Review panel.


Status Workflow
===============

.. code-block:: text

   OPEN → RESOLVED
     ↘ REJECTED

- **Open** — Active, needs attention
- **Resolved** — Addressed (change made or decision recorded)
- **Rejected** — Not accepted (with reason)

Change status in the Review panel or via right-click on the mark in the editor.


Reply Threading
===============

Click **Reply** on any annotation to add a threaded response. Replies support all kinds and
statuses. The thread is displayed chronologically in the Review panel.


Jump to Location
================

In the Review panel, click an annotation's **document handle** or **position** to open the
document in the editor at that exact position (scrolls to the mark).


Export to Markdown
==================

**Review Panel → Export** → saves all annotations (or filtered subset) as a Markdown file:

.. code-block:: markdown

   # Review Notes Export

   ## Document: chapter-01 (handle: ch01)

   ### [mark:01H...] — OPEN — note — Jane Doe — 2026-01-15

   **Selected text:** "The mist hung low..."

   **Note:** Consider adding more sensory detail here.

   **Reply (John Smith, 2026-01-16):** Good point. Added fog description.


Review Gates
============

| Gate | Severity | Description |
|------|----------|-------------|
| ``reviewOpen`` | Advisory / Block | Open annotations exist (blocks publish if ``review.blockPublishOnOpen`` on) |
| ``annotationOrphan`` | Advisory | ``[mark:id]`` with no matching annotation record |

Configure ``review.blockPublishOnOpen`` in **Settings → Review** to block publishing when
open annotations exist.


Orphan Handling
===============

An **orphan** is a ``[mark:id]`` in the text with no matching annotation in
``review-notes.json``. This can happen if:

- Annotation was deleted but mark left in text
- Document was merged/split and mark position shifted
- JSON file corrupted

The ``annotationOrphan`` gate flags these. In the Review panel, orphans appear in a separate
**Orphans** section with **Repair** button (creates a new annotation with the mark's position
and text).


Merge Behaviour
===============

When merging documents (P13) or syncing (P17):

- Annotations merge by **ID** (union of both sides).
- Conflicting fields (different status, different text) → **conflict** recorded in
  ``conflicts.json``.
- Orphaned marks on one side but not the other → flagged.

See :doc:`../safety-and-sync/conflicts` and :doc:`../safety-and-sync/merge`.


Commands
========

| Shortcut | Action |
|----------|--------|
| ``Alt+N`` | Add review note on selection |
| ``Ctrl+Shift+R`` | Toggle review flag on paragraph |
| Review Panel | View/manage all annotations |


Export for External Tools
=========================

The Markdown export format is designed for import into external review tools (Google Docs
comments, GitHub issues, etc.). The format preserves:

- Document handle and position
- Selected text snapshot
- Full thread with authors and timestamps
- Status and kind


Next Steps
==========

- :doc:`../safety-and-sync/conflicts` — Annotation merge conflicts
- :doc:`../safety-and-sync/merge` — Document merge with annotations
- :ref:`umbra-reference-annotation-syntax` — ``[mark]`` syntax reference