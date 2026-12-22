.. _docs_usage_basics:

****************
Basic Formatting
****************

.. _Markdown: https://en.wikipedia.org/wiki/Markdown

The basic text formatting syntax of UmbraEdit is based on Markdown_. It is only a subset of the
Markdown syntax though. Images are not supported (use ``[image:assetId|caption]`` instead), and
list support is limited to single level.


.. _docs_usage_basics_paragraphs:

Text Paragraphs
===============

A text paragraph is indicated by a blank line. That is, you need two line breaks to separate two
fragments of text into two paragraphs. Single line breaks are treated as line breaks within a
paragraph.

It is important that you actually follow this rule. You should not, for instance, mimic indented
paragraphs manually in the editor. This, and a lot of other formatting options that can be
applied to text paragraphs in the :ref:`Manuscript Build <docs_ui_manuscript>` depend on paragraphs
being separated by blank lines.

:bdg-success:`Correct`

.. code-block:: md

   ### Scene

   This is a text paragraph.

   This is another text paragraph.

:bdg-danger:`Incorrect`

.. code-block:: md

   ### Scene

   This is a text paragraph.
       This is meant to be another text paragraph.

If you do as shown in the "Incorrect" example, UmbraEdit will understand this as a single
paragraph with two lines.


.. _docs_usage_basics_emphasis:

Text Emphasis with Markdown
===========================

A minimal set of Markdown text emphasis styles are supported for text paragraphs.

``_text_``
   The text is rendered as emphasised text (italicised).

``**text**``
   The text is rendered as strongly emphasised text (bold).

``*text*`` (optional)
   The text is also rendered as strongly emphasised text (bold). This is a common notation in
   many user interfaces. It can be enabled in **Preferences → Text Editing**. Enabling this will
   not disable ``**text**`` as bold, but will allow both formats. It will change the format button
   and :kbd:`Ctrl+B` to use a single asterisk.

``~~text~~``
   Strike through text.

``==text==``
   The text is highlighted (mark style).

In UmbraEdit, the following rules apply:

1. **No spaces between words and tags.** ``**text**`` is valid, ``**text **`` is not.
2. **Delimiters on word boundaries.** ``some **text in bold** here`` is valid,
   ``some** text in bold** here`` is not.
3. **Underscore inside asterisk.** If using both ``**`` and ``_`` on the same text, the underscore
   must be the **inner** wrapper (``**_text_**``) because underscore is a valid word character.
4. **No emphasis across line breaks.** Apply emphasis to each line/paragraph separately.
5. **Only in paragraphs and comments.** Headings and meta data tags don't allow formatting —
   markup will display as-is.

.. tip::

   UmbraEdit supports standard escape syntax: ``\*``, ``\_``, ``\#``, ``\~`` generate plain
   ``*``, ``_``, ``#``, ``~`` without markup interpretation.


.. _docs_usage_basics_links:

Markdown Links
==============

Bare URLs starting with ``http``, ``https``, or ``file`` are automatically highlighted and
clickable. In the editor, hold :kbd:`Ctrl` and click to follow.

You can also use Markdown link syntax for clickable text:

:bdg-info:`Example`

.. code-block:: md

   Text with a [link](https://example.com) in it.

   It can also link to a [local file](file:///path/to/a/file) on your computer.

.. note::

   Links cannot contain spaces or parentheses. Replace with ``%20``, ``%28``, ``%29``. The link
   button in the format toolbar handles this automatically.


.. _docs_usage_basics_lists:

Markdown Lists
==============

UmbraEdit supports **single-level** lists with bullet or numbered style. Nested lists are not
supported.

- Press :kbd:`Enter` on a list item → next line gets the same marker.
- Press :kbd:`Enter` on an empty item → ends the list.
- List items must be consecutive. An empty line closes the list.
- Numbered lists always start at 1. A new list restarts at 1.

:bdg-info:`Example`

.. code-block:: md

   Bullet point list:

   * List item 1
   * List item 2
   * List item 3

   Numbered list:

   #. List item 1
   #. List item 2
   #. List item 3


.. _docs_usage_basics_images:

Images
======

UmbraEdit does **not** support Markdown image syntax (``![alt](url)``). Instead, images are managed
through the **Asset Store** and referenced by their content-addressed ID:

.. code-block:: md

   [image:abc12345|A beautiful sunset]

See :ref:`docs_usage_assets` for how to add and manage images.