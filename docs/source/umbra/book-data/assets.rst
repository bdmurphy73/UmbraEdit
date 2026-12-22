Assets
======

.. _umbra_book_data_assets:

**Assets** in UmbraEdit are binary files (images, audio samples, voice matrices, fonts, etc.)
stored in a **content-addressed Asset Store**. Every asset is identified by its SHA-256 hash,
making the store naturally deduplicated — the same file added twice occupies space only once.

Assets live in ``umbra/assets/`` and are indexed in ``umbra/assets/index.json``.


Asset Roles
===========

Each asset has a **role** that determines its allowed MIME types and usage:

| Role | Purpose | Allowed MIME Types |
|------|---------|-------------------|
| ``figure`` | Inline images in text | ``image/png``, ``image/jpeg``, ``image/svg+xml``, ``image/webp`` |
| ``cover`` | Book covers (per format) | ``image/jpeg``, ``image/png``, ``application/pdf`` |
| ``voiceMatrix`` | Voice matrix binaries (``.uvmx``) | ``application/x-uvmx`` |
| ``audioSample`` | Pronunciation samples, voice auditions | ``audio/wav``, ``audio/flac``, ``audio/mpeg`` |
| ``other`` | Miscellaneous | Any (no validation) |


Adding Assets
=============

**Via Asset Manager (GUI):**

1. **Tools → Asset Manager**
2. Click **+ Add Asset**
3. Select **Role** (Figure, Cover, Voice Matrix, Audio Sample, Other)
4. Choose file(s) — multiple files can be added at once
5. UmbraEdit validates MIME type against role
6. For SVG: sanitisation removes scripts, event handlers, external refs, javascript: URLs
6. Asset added to store, indexed by SHA-256

**Via Drag-and-Drop in Editor:**

1. Drag an image file into the editor
2. UmbraEdit prompts for role (defaults to ``figure``)
3. Asset added, ``[image:assetId|Caption]`` shortcode inserted at cursor


Asset Identification
====================

- **Asset ID** = first 8 characters of SHA-256 (e.g., ``a1b2c3d4``)
- **Full SHA-256** used for file path: ``umbra/assets/ab/cdef1234.png``
- **Name** = original filename (stored in index)
- **Type** = detected MIME type
- **Size** = file size in bytes
- **Attributes** = role-specific metadata (dimensions for images, etc.)


Referencing Assets in Text
==========================

Use the ``[image:assetId|Caption]`` shortcode:

.. code-block:: md

   [image:a1b2c3d4|A beautiful sunset over the mountains]

- ``assetId`` = 8-char asset ID (from Asset Manager)
- ``Caption`` = optional alt text / caption


Asset Manager (GUI)
===================

**Tools → Asset Manager** provides:

- **List view** — All assets with role, name, type, size, used-by count
- **Filter by role** — Figure, Cover, Voice Matrix, Audio Sample, Other
- **Search** — By name, asset ID, or SHA-256
- **Used by** — Click an asset to see which documents reference it
- **Unused assets** — Filter to find assets not referenced anywhere
- **Verify** — Check all assets for missing files or SHA-256 mismatch
- **Remove** — Delete unused assets (blocks if in use)

Validation on Add:
- MIME type matches role's allowed types
- SVG sanitisation (scripts, on* handlers, external refs, javascript: URLs removed)
- Image dimensions extracted (Pillow)
- SHA-256 computed, deduplicated


Asset Store Structure
====================

.. code-block:: text

   umbra/
   └── assets/
       ├── index.json          # Asset index
       ├── ab/
       │   └── cdef1234.png    # SHA-256 sharded (first 2 chars = folder)
       ├── cd/
       │   └── ef567890.jpg
       └── ...

``index.json``:

.. code-block:: json

   {
     "v": 1,
     "assets": {
       "a1b2c3d4": {
         "sha256": "a1b2c3d4e5f6...",
         "file": "ab/cdef1234.png",
         "name": "sunset.png",
         "type": "image/png",
         "size": 245760,
         "role": "figure",
         "attrs": {"width": 1920, "height": 1080}
       }
     }
   }


SVG Sanitisation
================

All SVG assets are sanitised on add:

- Removed: ``<script>`` tags, ``on*`` event handlers, ``javascript:`` URLs, external
  references (``xlink:href="http://..."``)
- Preserved: Shapes, paths, gradients, text, standard SVG features
- If sanitisation fails, the asset is rejected


Asset Verification
==================

**Tools → Run Checks** includes asset verification:

- ``assetMissing`` — Referenced asset file missing from store
- ``assetCorrupt`` — File SHA-256 doesn't match index
- ``assetMissing`` gate (block) — Blocks publish if any referenced asset missing
- ``assetCorrupt`` gate (block) — Blocks publish if any asset corrupted

Run **Tools → Asset Manager → Verify All** to check entire store.


Asset Usage in Output
=====================

**Manuscript Build:**
- ``[image:assetId|Caption]`` → resolved to asset file, copied to output assets folder
- In EPUB: images embedded in ``OEBPS/images/``
- In PDF: images embedded via LaTeX/Typst
- In HTML: images copied to ``_images/``

**Publish Package:**
- All referenced assets copied to ``package/assets/`` with SHA-256 names
- Listed in ``manifest.json`` with SHA-256 and category

**Audiobook Package:**
- Voice matrices (``voiceMatrix`` role) copied to ``audio/voices/``
- Pronunciation samples (``audioSample`` role) copied to ``audio/samples/``
- Cover (``cover`` role) copied to ``audio/cover.{ext}``


Asset Deduplication
===================

Same file added twice → **same SHA-256** → **same asset ID** → **single file in store**.
The index entry is reused. This applies across the entire project (including editions).


Removing Assets
===============

1. **Asset Manager** → Select asset → **Remove**
2. Blocks if **Used By** count > 0 (asset referenced in documents)
3. Removes file from store, removes index entry
4. For ``cover`` role: also clears the cover slot in ``covers.json``


Next Steps
==========

- :ref:`umbra-book-data-images-in-text` — Using images in manuscript text
- :ref:`umbra-book-data-covers` — Cover management
- :ref:`umbra_output_publishing` — Assets in publish package
- :ref:`umbra_output_audiobook_package` — Assets in audiobook package