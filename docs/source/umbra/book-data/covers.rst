Covers
======

.. _umbra_book_data_covers:

**Covers** in UmbraEdit are managed through the **Cover Store** system. Each enabled format
(paperback, hardback, EPUB, audiobook) can have its own cover image with format-specific
validation (aspect ratio, resolution, DPI, file type).

Covers are stored as **assets** in the Asset Store (content-addressed by SHA-256, role:
``cover``) and referenced from the metadata via ``umbra/covers.json``.


Cover Requirements by Format
============================

| Format | Required | Allowed Types | Key Constraints |
|--------|----------|---------------|-----------------|
| **EPUB** | Yes | JPEG, PNG | Aspect 1:1.6 (±2%), min 2560×1600px, max 10 MB |
| **Audiobook** | Yes | JPEG, PNG | **Square** (1:1), 2400–3200px, max 10 MB |
| **Paperback** | Yes | PDF, JPEG, PNG | 300 DPI, wraparound (spine + bleed) |
| **Hardback** | Yes | PDF, JPEG, PNG | 300 DPI, wraparound (spine + board + bleed) |

.. note::

   A cover is **required** for each enabled format. The publishing gates (``coverMissing``,
   ``coverInvalid``) will block the build if a required cover is missing or invalid.


Adding a Cover
==============

1. Open the **Metadata** panel in the Project Tree.
2. Select the format (e.g., **Paperback**) in the formats tree.
3. In the format's fields, find the **Cover** field.
4. Click **Browse** or drag an image file onto the field.
5. UmbraEdit validates the image against the format's requirements.
6. If valid, the image is added to the Asset Store (role: ``cover``) and the asset ID is
   stored in ``umbra/covers.json``.

Alternatively, use the **Asset Manager** (**Tools → Asset Manager**) to add a cover asset
(role: ``cover``), then select it in the format's Cover field.


Cover Validation
================

When you add a cover, UmbraEdit validates:

**EPUB:**
- JPEG or PNG only
- Aspect ratio 1:1.6 (±2% tolerance)
- Minimum 2560×1600 pixels (long side × short side)
- Maximum 10 MB file size

**Audiobook:**
- JPEG or PNG only
- Must be square (width = height ±1 pixel)
- Minimum 2400×2400 pixels
- Maximum 3200×3200 pixels
- Maximum 10 MB

**Paperback / Hardback (Print):**
- PDF (preferred for print), JPEG, or PNG
- **Wraparound** layout: front + spine + back in one image
- **Spine width** calculated from:
  - Page count × paper thickness (e.g., 0.0635 mm/page for cream60)
  - Hardback adds 2× board thickness (2.5 mm each side)
- **Bleed** (3.175 mm on all sides) added to wraparound dimensions
- **300 DPI** minimum (validated via PDF MediaBox or image pixel dimensions)
- For image covers: DPI calculated from pixel dimensions vs. expected mm size

.. admonition:: Print Cover Dimensions
   :class: tip

   UmbraEdit calculates the required wraparound size from your format metadata:
   
   - **Trim size** (e.g., 5.5×8.5 inches) → convert to mm
   - **Spine width** = pageCount × paperThickness (+ board thickness for hardback)
   - **Wraparound width** = 2 × trimWidth + spine + 2 × bleed
   - **Wraparound height** = trimHeight + 2 × bleed
   
   At 300 DPI, convert mm to pixels for image validation.


Adding a Cover via Asset Manager
================================

1. **Tools → Asset Manager**
2. Click **+ Add Asset**
3. Select **Role: Cover**
4. Choose the format (Paperback, Hardback, EPUB, Audiobook)
5. Select image file
6. UmbraEdit validates against format requirements
6. Asset added to store with role ``cover`` and format attribute
7. In Metadata panel, select the asset in the format's Cover field


Using a Source Project's Cover (Editions)
=========================================

For translation editions, copy the cover from the source project:

1. In the edition project's Metadata panel, select the format.
2. Click **Use Source Cover** (or right-click the Cover field → **Use Source Cover**).
3. UmbraEdit copies the asset file to the edition's Asset Store, adds a new entry in the
   edition's ``covers.json`` with ``source: main``.
4. The cover is now independent — changes to the source cover don't affect the edition.


Cover Slots JSON (umbra/covers.json)
====================================

Covers are tracked in ``umbra/covers.json``:

.. code-block:: json

   {
     "v": 1,
     "slots": {
       "paperback": { "assetId": "a1b2c3d4" },
       "epub": { "assetId": "e5f6g7h8" },
       "audiobook": { "assetId": "i9j0k1l2" }
     },
     "requirements": { ... }
   }

Each slot stores the asset ID. The ``requirements`` object contains the validation rules
(shown in the table above).


Cover Gates (Publishing)
========================

| Gate | Severity | Trigger |
|------|----------|---------|
| ``coverMissing`` | Block | Enabled format has no cover |
| ``coverInvalid`` | Block | Cover fails validation (type, size, aspect, DPI, etc.) |
| ``coverSizeMismatch`` | Block | Print cover dimensions don't match calculated wraparound |

Run **Tools → Run Checks** (or **Manuscript Build → Run Gates**) to validate covers before
publishing.


Covers in Publish Package
=========================

The **Publish Package** (``tools/publish.py``) includes covers in the package:

.. code-block:: text

   package/
   ├── covers/
   │   ├── paperback.jpg
   │   ├── epub.png
   │   └── audiobook.jpg
   ├── manifest.json
   ├── metadata.json
   ├── checks.json
   └── manuscript.md

Each cover is renamed to ``{format}{ext}`` and listed in ``manifest.json`` with SHA-256.


Covers in Audiobook Package
===========================

The **Audiobook Package** (``audio.py``) includes the audiobook cover:

.. code-block:: text

   audio/
   ├── manifest.json
   ├── cover.jpg
   ├── chapters/
   ├── voices/
   └── lexicon.en.pls


Best Practices
==============

- **EPUB**: Use a high-quality PNG or JPEG, 2560×1600 minimum, 1:1.6 ratio.
- **Audiobook**: Square, 3000×3000 px recommended, clean at small sizes (thumbnail).
- **Print**: Provide a **PDF** with correct wraparound dimensions. If using an image, ensure
  300 DPI at the calculated wraparound size.
- **Series consistency**: Use the same cover concept across formats; adapt layout per format.
- **Asset deduplication**: Same cover file used across formats = single asset in store.


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Cover missing for format X" | Add a cover in the format's Metadata panel |
| "Cover invalid: aspect ratio" | Crop/resize to 1:1.6 (EPUB) or square (audiobook) |
| "Cover invalid: DPI too low" | For print, ensure 300 DPI at wraparound size; use PDF |
| "Cover too large" | Compress image (max 10 MB); reduce dimensions if needed |
| "Spine width mismatch" | Verify pageCount, paper type, and trim size in format metadata |


Next Steps
==========

- :ref:`umbra-book-data-metadata` — Format metadata (trim, pageCount, paper)
- :ref:`umbra-output-publishing` — Publishing package structure
- :ref:`umbra-output-print-pdf` — Print PDF generation
- :ref:`umbra-output-epub` — EPUB generation
- :ref:`umbra-output-audiobook-package` — Audiobook package structure