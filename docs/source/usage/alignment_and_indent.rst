.. _docs_usage_align_indent:

***********************
Alignment and Indentation
***********************

Markdown doesn't have syntax for text alignment or indentation, so UmbraEdit adds its own.

Paragraph Alignment and Indentation
===================================

All documents default to left-aligned or justified text (set in **Preferences**).

Override individual paragraphs with **alignment tags** (double angle brackets):

| Syntax | Description |
|--------|-------------|
| ``>> Right aligned text`` | Right-aligned paragraph |
| ``Left aligned text <<`` | Left-aligned paragraph |
| ``>> Centred text <<`` | Centred paragraph |
| ``> Left indented text`` | Increased left margin |
| ``Right indented text <`` | Increased right margin |
| ``> Left/right indented text <`` | Both margins increased |

.. note::

   The editor doesn't show alignment live. The **Viewer** and **Manuscript Build** output (for
   formats supporting alignment) will reflect it.

Alignment with Line Breaks
==========================

If a paragraph has line breaks, markers on all lines combine for the whole paragraph:

:bdg-info:`Example`

.. code-block:: md

   >> I am the very model of a modern Major-General <<
   I've information vegetable, animal, and mineral
   I know the kings of England, and I quote the fights historical
   From Marathon to Waterloo, in order categorical

All lines become centred. With conflicting alignments, precedence is:

1. Left alignment
2. Right alignment
3. Centred text
4. Justified text (default)

.. note::

   Keep **Preserve Hard Line Breaks** enabled in Manuscript Build settings — it matches editor
   behaviour. See :ref:`docs_usage_align_indent_forced`.

Alignment with First Line Indent
================================

If **First Line Indent** is enabled in Manuscript Build settings, adding any alignment tag on a
paragraph disables first-line indent for that paragraph (useful for verses).

:bdg-info:`Example`

.. code-block:: md

   I am the very model of a modern Major-General <<
   I've information vegetable, animal, and mineral
   I know the kings of England, and I quote the fights historical
   From Marathon to Waterloo, in order categorical

This text will be left-aligned with no first-line indent.


.. _docs_usage_align_indent_forced:

Alignment with Forced Line Breaks
=================================

If **Preserve Hard Line Breaks** is **disabled** in Manuscript Build settings, force line breaks
with the ``[br]`` shortcode:

.. code-block:: md

   >> I am the very model of a modern Major-General[br]
   I've information vegetable, animal, and mineral[br]
   I know the kings of England, and I quote the fights historical[br]
   From Marathon to Waterloo, in order categorical <<

Lines on either side of ``[br]`` are combined into one logical line (trailing hard break ignored).
This affects alignment — the above becomes centred, not left-aligned.

.. caution::

   Due to this processing difference, **keep Preserve Hard Line Breaks enabled** for a better
   editor-to-output correspondence.

See also: :ref:`docs_usage_formatting_shortcodes_break`.