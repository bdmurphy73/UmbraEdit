Images in Text
==============

.. _umbra_book_data_images_in_text:

**Images in Text** are inserted via the Asset Manager and referenced using the
``[image:assetId|Caption]`` shortcode. They are stored in the Asset Store (role: ``figure``)
and embedded in output formats during the manuscript build.


Inserting an Image
==================

**Method 1: Drag and Drop**

1. Drag an image file (PNG, JPEG, SVG, WebP) into the editor at the desired position.
2. UmbraEdit adds the file to the Asset Store (role: ``figure``).
3. Inserts ``[image:assetId|Caption]`` at the cursor position.
4. Edit the caption text between the ``|`` and ``]``.

**Method 2: Insert Menu**

1. Place cursor where you want the image.
2. **Insert → Image** (or toolbar button).
3. Select asset from Asset Manager or click **Add New** to upload.
4. Enter caption.
4. Shortcode inserted at cursor.

**Method 3: Manual Shortcode**

If you know the asset ID (from Asset Manager):

.. code-block:: md

   [image:a1b2c3d4|A beautiful sunset over the mountains]


Caption and Alt Text
====================

The text after ``|`` becomes both the **caption** (displayed below the image in output) and
the **alt text** (accessibility).

.. code-block:: md

   [image:a1b2c3d4|Figure 1: The protagonist's house]

If no caption is needed, omit the ``|`` and text:

.. code-block:: md

   [image:a1b2c3d4]


Image Placement
===============

Images are **block-level** — they appear on their own paragraph. Place the shortcode on its
own line between paragraphs:

.. code-block:: md

   The sun rose over the valley.

   [image:a1b2c3d4|Dawn over the valley]

   Birds began to sing.

Images **cannot** be placed inline within a paragraph.


Image Sizing and Alignment
==========================

The manuscript build uses the image's native dimensions. For print formats, images are
scaled to fit within the page margins while preserving aspect ratio.

**Alignment** can be controlled with the standard alignment tags on the same line:

.. code-block:: md

   >> [image:a1b2c3d4|Centered image] <<

   > [image:b2c3d4e5|Left-indented image]

   [image:c3d4e5f6|Right-indented image] <

See :ref:`docs_usage_align_indent` for details.


SVG Images
==========

SVG images are **sanitised** on upload (scripts, event handlers, external references,
javascript: URLs removed). They scale perfectly in all output formats (PDF, EPUB, HTML).

For best results:
- Use viewBox for responsive scaling
- Avoid embedded raster images (use PNG/JPEG for photos)
- Keep file size reasonable (< 500 KB for simple graphics)


Image Captions in Output
========================

| Format | Caption Rendering |
|--------|-------------------|
| **PDF** | Below image, italic, smaller font |
| **EPUB** | Below image, ``<figcaption>`` |
| **HTML** | Below image, ``<figcaption>`` |
| **Print** | Below image, per style template |

The caption text is also used as ``alt`` text for accessibility.


Image Validation
================

During manuscript build, images are validated:

- Asset exists in store (``assetMissing`` gate — block)
- SHA-256 matches index (``assetCorrupt`` gate — block)
- MIME type allowed for ``figure`` role
- SVG sanitised (no scripts, external refs)

Run **Tools → Run Checks** to validate before build.


Managing Images
================

**Asset Manager** (Tools → Asset Manager):

- View all images (role: ``figure``)
- See which documents reference each image (Used By)
- Find unused images (filter: Unused)
- Verify all (check missing/corrupt)
- Remove unused images

**Used By** column shows document handles referencing the image. Click to open.


Deleting an Image
=================

1. Asset Manager → Select image → **Remove**
2. Blocks if **Used By** > 0 (must remove references first)
3. Removes file from store, updates index


Next Steps
==========

- :ref:`umbra-book-data-assets` — Asset Store overview
- :ref:`umbra-book-data-covers` — Cover images (different role, validation)
- :ref:`docs_usage_align_indent` — Alignment tags for images
- :ref:`umbra_output_publishing` — Images in publish package