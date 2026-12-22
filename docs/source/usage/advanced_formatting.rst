.. _docs_usage_formatting:

*******************
Advanced Formatting
*******************

Standard Markdown formatting is limited, so UmbraEdit adds bracket-based shortcodes for special
cases. Some accept an additional value after a colon.

Shortcodes are available from the **Format** menu and editor toolbar (left-most icon in editor
header).

.. note::

   Shortcodes are processed at **preview** or **manuscript build** time. No live highlighting or
   validation in the editor — ensure opening/closing markers match.


.. _docs_usage_formatting_shortcodes:

Formatting Shortcodes
=====================

For basic emphasis, use Markdown (``_italic_``, ``**bold**``) per :ref:`docs_usage_basics_emphasis`.

Shortcodes handle special cases and can be nested:

.. csv-table:: Formatting Shortcodes
   :header: "Syntax", "Description"
   :widths: 40, 60
   :class: "tight-table"

   "``[b]text[/b]``",     "Bold"
   "``[i]text[/i]``",     "Italic"
   "``[s]text[/s]``",     "Strike-through"
   "``[u]text[/u]``",     "Underline"
   "``[m]text[/m]``",     "Highlight (mark)"
   "``[sup]text[/sup]``", "Superscript"
   "``[sub]text[/sub]``", "Subscript"
   "``[footnote:key]``",  "Footnote reference (see :ref:`docs_usage_comments_footnotes`)"

Shortcodes can be nested and used mid-word.


.. _docs_usage_formatting_shortcodes_break:

Forced Line Break
-----------------

``[br]`` forces a line break even if **Preserve Hard Line Breaks** is off in Manuscript Build
settings.

.. note::

   Text on either side of ``[br]`` is treated as the **same logical line** (trailing hard break
   ignored). This affects alignment. See :ref:`docs_usage_align_indent_forced`.


.. _docs_usage_formatting_breaks:

Vertical Space and Page Breaks
==============================

Page breaks for partitions/chapters/scenes are set in **Manuscript Build**. For manual spacing:

``[vspace]``
   Insert one blank paragraph. Use ``[vspace:N]`` for N blank paragraphs.

``[new page]``
   On its own line — forces page break before following text (for paginated formats).

.. note::

   ``[new page]`` applies to the **following** text. A ``[new page]`` with no text after it has no
   effect.

:bdg-info:`Example`

.. code-block:: md

   This is a text paragraph.

   [vspace:2]

   This is another text paragraph, with two empty paragraphs between.

   [new page]

   This text starts on a new page (if format supports pages).


.. _docs_usage_formatting_counts:

Inserting Word Counts and Statistics
====================================

Statistics shortcodes insert manuscript-wide counts (populated at build time; show as "0" in
viewer). Insert via **Insert → Word/Character Count**.

.. csv-table:: Statistics Shortcodes
   :header: "Code", "Description"
   :class: "tight-table"

   "``[field:allChars]``",       "All characters"
   "``[field:textChars]``",      "Characters in text"
   "``[field:titleChars]``",     "Characters in headings"
   "``[field:paragraphCount]``", "Paragraphs"
   "``[field:titleCount]``",     "Headings"
   "``[field:allWordChars]``",   "Characters (no spaces)"
   "``[field:textWordChars]``",  "Characters in text (no spaces)"
   "``[field:titleWordChars]``", "Characters in headings (no spaces)"
   "``[field:allWords]``",       "Words"
   "``[field:textWords]``",      "Words in text"
   "``[field:titleWords]``",     "Words in headings"


.. _docs_usage_formatting_variables:

Template Variables
==================

Insert manuscript metadata anywhere with ``{{variable}}`` syntax. Resolved at build time from
book metadata, format settings, and custom fields.

:bdg-info:`Example`

.. code-block:: md

   # {{book.title}}

   By {{book.author}}

   ISBN: {{formats.paperback.isbn}}

   Copyright © {{book.copyrightYear}} {{book.copyrightHolder}}

   {{custom.dedicationName}}

Variable paths use dot notation: ``book.title``, ``formats.paperback.isbn``, ``custom.myKey``.

See :ref:`docs_usage_variables` for full reference.


.. _docs_usage_formatting_char_tokens:

Character Slot Tokens
=====================

Reference characters by slot number with ``{charN}`` or ``{charN attr}``. Resolved from the
character sheet at build time.

:bdg-info:`Example`

.. code-block:: md

   {char1} walked into the room. {char1 fn} smiled.
   {char2 ln} frowned at {char1 nick}.

Token syntax: ``{charN}`` (full name) or ``{charN attr}`` where ``attr`` is ``fn``, ``mn``,
``ln``, ``nick``, ``title``, ``suffix``, ``full_name`` (default).

See :ref:`docs_usage_char_tokens`.


.. _docs_usage_formatting_shortcodes_break:

Forced Line Break
-----------------

``[br]`` forces a line break even if **Preserve Hard Line Breaks** is off.

.. note::

   Text on either side of ``[br]`` is the **same logical line**. Affects alignment — see
   :ref:`docs_usage_align_indent_forced`.


.. _docs_usage_formatting_breaks:

Vertical Space and Page Breaks
==============================

Page breaks for partitions/chapters/scenes set in **Manuscript Build**. Manual options:

``[vspace]`` / ``[vspace:N]``
   Insert 1 or N blank paragraphs.

``[new page]``
   On its own line — page break before following text (paginated formats only).

.. note::

   ``[new page]`` applies to **following** text. No text after = no break.

:bdg-info:`Example`

.. code-block:: md

   This is a text paragraph.

   [vspace:2]

   This is another text paragraph, with two empty paragraphs between.

   [new page]

   This text starts on a new page (if format supports pages).


.. _docs_usage_formatting_counts:

Inserting Word Counts and Statistics
====================================

Statistics shortcodes (populated at build; "0" in viewer). Insert via **Insert → Word/Character Count**.

.. csv-table:: Statistics Shortcodes
   :header: "Code", "Description"
   :class: "tight-table"

   "``[field:allChars]``",       "All characters"
   "``[field:textChars]``",      "Characters in text"
   "``[field:titleChars]``",     "Characters in headings"
   "``[field:paragraphCount]``", "Paragraphs"
   "``[field:titleCount]``",     "Headings"
   "``[field:allWordChars]``",   "Characters (no spaces)"
   "``[field:textWordChars]``",  "Characters in text (no spaces)"
   "``[field:titleWordChars]``", "Characters in headings (no spaces)"
   "``[field:allWords]``",       "Words"
   "``[field:textWords]``",      "Words in text"
   "``[field:titleWords]``",     "Words in headings"

:bdg-info:`Cover Page Example`

.. code-block:: md

   Jane Smith[br]
   42 Main Street[br]
   1234 Capital City <<

   [vspace:5]

   #! Example

   >> **By Jane Smith** <<

   >> Word Count: [field:textWords] <<


Next Steps
==========

- :ref:`docs_usage_variables` — Template variables reference
- :ref:`docs_usage_char_tokens` — Character slot tokens
- :ref:`docs_usage_align_indent` — Alignment and indentation