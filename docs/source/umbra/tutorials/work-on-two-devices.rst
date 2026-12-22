Work on Two Devices
====================

.. _umbra_tutorials_work_on_two_devices:

This tutorial shows how to use UmbraEdit on two devices (e.g., desktop + laptop) with
**UmbraStore** sync, keeping your project in sync with conflict resolution.

Prerequisites
=============

- UmbraStore server running (see :doc:`../../admin/umbra_store_server`)
- Two devices with UmbraEdit installed
- UmbraEdit account (device ID + actor ID generated on first run)


Step 1: Set Up UmbraStore Server
================================

If you don't have a server yet:

1. **Deploy UmbraStore** (Docker, systemd, or binary):
   - ``docker run -d -p 8080:8080 umbrastore/server``
   - Or follow :doc:`../../admin/umbra_store_server` for production setup.
2. Note the server URL (e.g., ``https://store.example.com``).
3. Create a **project** on the server (web UI or CLI).

Step 2: Connect First Device
============================

1. Open UmbraEdit on Device A (your main machine).
2. Open your project (or create new).
3. **Tools → Sync → Connect to Store**
4. Enter:
   - **Store URL**: ``https://store.example.com``
   - **Project ID**: Your project's ID on the server
   - **Token**: Server auth token (from server UI)
5. Click **Connect**.
6. UmbraEdit generates a **Device ID** and **Actor ID** (saved locally).

The project is now linked to the store. Status bar shows **Synced** (green).


Step 3: Initial Push
====================

1. **Tools → Sync → Push** (or toolbar button).
2. UmbraEdit uploads:
   - All documents (``doc.put``)
   - Project tree (``tree.put``)
   - Sidecars: ``sheet.json``, ``metadata.json``, ``voices.json``, ``tones.json``,
     ``pages.json``, ``settings.json``, ``series.json``, ``edition.json``
3. Status bar: **Synced** ✓


Step 4: Connect Second Device
=============================

1. Install UmbraEdit on Device B (laptop).
3. **File → Open Project** → **From UmbraStore**
4. Enter same Store URL, Project ID, Token.
5. Device B generates its own Device ID / Actor ID.
6. **Tools → Sync → Pull**
7. All documents, sidecars, and tree downloaded.

Both devices now have the project. Status bars show **Synced** on both.


Step 5: Work on Both Devices
============================

**Normal workflow:**

1. Make edits on Device A → **Push** → Server updated.
2. On Device B → **Pull** → Changes applied.
3. Make edits on Device B → **Push** → Server updated.
4. On Device A → **Pull** → Changes applied.

**Auto-sync (optional):**

- **Settings → Sync → Auto-push on save** — Pushes after each document save.
- **Settings → Sync → Auto-pull interval** — Pulls every N minutes (default: 5 min).
- **Pull deferral** — If you're typing (key pressed in last 800ms), pull is deferred to
  avoid interrupting your flow.


Conflict Resolution
===================

If both devices edit the same document before syncing:

1. **Push** from Device A succeeds.
2. **Pull** on Device B → **Conflict detected**.
3. UmbraEdit performs **three-way merge** (base / yours / theirs):
   - **Auto-merge** if changes don't overlap (different paragraphs).
   - **Conflict** if same paragraph edited on both sides.
4. **Conflicts panel** opens (Tools → Sync → Conflicts):
   - Shows base / yours / theirs for each conflict.
   - Choose: **Accept Yours**, **Accept Theirs**, **Manual Merge**.
4. Resolve all → **Save** → **Push** resolved version.

**Sidecar conflicts** (sheet.json, metadata.json, etc.):
- Merged with **set-union** (all keys from both sides).
- Conflicting values → flagged in Conflicts panel.

**Structural conflicts** (tree changes):
- Document moves, renames, deletions merged.
- Conflicts if both sides move same document differently.


Sync Status Indicators
======================

Status bar icons:

| Icon | Meaning |
|------|---------|
| 🟢 **Synced** | Up to date with server |
| 🟡 **Pending Push** | Local changes not pushed |
| 🔵 **Pending Pull** | Server has newer changes |
| 🔴 **Conflict** | Unresolved conflicts |
| ⚪ **Offline** | No server connection |
| ⏳ **Syncing** | Push/pull in progress |

Hover for details (last push/pull time, pending counts).


Working Offline
===============

UmbraEdit works fully offline:

1. Make edits → saved locally.
2. Outbox queues operations (``doc.put``, ``tree.put``, etc.).
3. When online → **Push** sends queued operations.
3. **Pull** fetches changes since last cursor.

**Offline conflict risk:** If you edit offline on both devices, conflicts resolved when
both come online and sync.


Multi-Device Tips
=================

- **One writer per document** — Avoid simultaneous edits on same document.
- **Push before switching devices** — Reduces conflict chance.
- **Use "Also open on <device>" notice** — Soft notification when another device has
  the same document open (prevents accidental overwrites).
- **Review Conflicts panel regularly** — Don't let conflicts pile up.
- **Separate projects for separate books** — Each book = separate UmbraStore project.


UmbraStore Server Requirements
==============================

| Requirement | Specification |
|-------------|---------------|
| **Protocol** | HTTPS (TLS 1.2+) |
| **Auth** | Bearer token (per-project) |
| **API** | REST (documents, tree, sidecars, changes feed) |
| **Storage** | S3-compatible or local filesystem |
| **Auth** | Project-scoped tokens, device/actor IDs |

See :doc:`../../admin/umbra_store_server` for deployment details.


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Connection refused" | Check server URL, TLS cert, firewall |
| "Unauthorized" | Regenerate token on server; re-enter in UmbraEdit |
| "Conflict on pull" | Open Conflicts panel → resolve → Push |
| "Sync stuck" | Cancel → Pull again; check server logs |
| "Device ID conflict" | Delete local ``deviceId`` file (in project ``umbra/``) → reconnect |
| "Sidecar conflict" | Conflicts panel → merge manually → Push |


Next Steps
==========

- :doc:`../../admin/umbra_store_server` — Deploy your own UmbraStore
- :doc:`../../admin/connecting_to_a_store` — Connect existing project
- :doc:`../../umbra/safety-and-sync/sync-and-offline` — Sync internals
- :doc:`../../umbra/safety-and-sync/conflicts` — Conflict resolution details
- :doc:`translate_a_book` — Sync source + edition projects