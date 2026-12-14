.. _umbra-reference-keywords:

Keywords
========

Keywords are special markers that start with ``@`` and appear at the beginning of document lines. They provide structured metadata about your project, scenes, and entities.

.. contents::
   :local:
   :depth: 2

.. _umbra-keywords-overview:

Overview
--------

Keywords serve several purposes:

- **Project references:** Link scenes to characters, locations, plot threads, etc. (e.g., ``@char``, ``@location``, ``@plot``)
- **Entity sheet data:** Store attributes, aliases, and pronunciations on character/entity notes (e.g., ``@attr``, ``@alias``, ``@pron``)
- **Document metadata:** Define book-level and format-specific metadata (e.g., ``@Title``, ``@ISBN``, ``@Cover``)
- **Guide directives:** Control translation and processing behavior (e.g., ``@guide``, ``@chapter``, ``@status``)

Keywords are typically placed in the "keyword block" at the top of a document, after the title and any ``+++`` front matter block.

.. _umbra-keywords-reference-table:

Keyword Reference
-----------------

The following table lists all supported keywords, their purpose, and whether they accept free-form values or project references.

.. list-table:: Keywords
   :header-rows: 1
   :widths: 20 30 25 25

   * - Keyword
     - Purpose
     - Value Type
     - Context
   * - ``@tag``
     - Document tag for cross-referencing
     - Free text
     - Any document
   * - ``@pov``
     - Point-of-view character for the scene
     - Character reference
     - Novel documents
   * - ``@focus``
     - Focus character for the scene
     - Character reference
     - Novel documents
   * - ``@char``
     - Characters appearing in the scene
     - Character reference(s)
     - Novel documents
   * - ``@speaker``
     - **Speaking characters** in the scene (for audio)
     - Character reference(s) or alias
     - Novel documents
   * - ``@alias``
     - Alternate name for a character/entity
     - Free text (+ optional pronunciation)
     - Entity notes
   * - ``@attr``
     - Entity attribute (built-in or custom)
     - ``key | value`` pair
     - Entity notes
   * - ``@pron``
     - Pronunciation guide for entity/alias
     - ``lang | respelling | /ipa/``
     - Entity notes
   * - ``@plot``
     - Plot thread associated with the scene
     - Plot reference
     - Novel documents
   * - ``@time``
     - Timeline event associated with the scene
     - Timeline reference
     - Novel documents
   * - ``@location``
     - Location/world where the scene takes place
     - World reference
     - Novel documents
   * - ``@object``
     - Object/item featured in the scene
     - Object reference
     - Novel documents
   * - ``@entity``
     - Organisation/entity featured in the scene
     - Entity reference
     - Novel documents
   * - ``@custom``
     - Custom reference type
     - Custom reference
     - Novel documents
   * - ``@story``
     - Story/novel reference
     - Novel reference
     - Novel documents
   * - ``@mention``
     - Generic mention reference
     - Any reference
     - Novel documents
   * - ``@guide``
     - Translation guide directive
     - Guide reference
     - Guide documents
   * - ``@chapter``
     - Chapter marker for guides
     - Chapter reference
     - Guide documents
   * - ``@srchash``
     - Source text hash for guides
     - Hash string
     - Guide documents
   * - ``@status``
     - Status marker for guides
     - Status value
     - Guide documents
   * - ``@lang``
     - Language code for guides
     - Language code
     - Guide documents
   * - ``@mark``
     - Review mark for guides
     - Mark value
     - Guide documents

.. _umbra-keywords-metadata:

Book Metadata Keywords (Free-form Values)
-----------------------------------------

These keywords hold free-form values rather than project references. They are used in the **Metadata** panel documents.

.. list-table:: Book Metadata Keywords
   :header-rows: 1
   :widths: 20 40 40

   * - Keyword
     - Description
     - Example
   * - ``@Title``
     - Book title
     - ``The Great Adventure``
   * - ``@Subtitle``
     - Book subtitle
     - ``A Journey Through Time``
   * - ``@Author``
     - Author name
     - ``Jane Doe``
   * - ``@Series``
     - Series name
     - ``The Chronicles``
   * - ``@Publisher``
     - Publisher name
     - ``Example Publishing``
   * - ``@Blurb``
     - Book description/blurb
     - ``An epic tale...``
   * - ``@BISAC``
     - BISAC subject code
     - ``FIC009000``
   * - ``@SrchTerm``
     - Search terms/keywords
     - ``fantasy, adventure``
   * - ``@ISBN``
     - ISBN (per format)
     - ``978-1234567890``
   * - ``@Cover``
     - Cover image filename
     - ``assets/img/cover.png``
   * - ``@icon``
     - Application icon
     - ``assets/icons/app.png``
   * - ``@Image``
     - Generic image reference
     - ``assets/img/map.png``

.. _umbra-keywords-speaker:

The @speaker Keyword
--------------------

.. versionadded:: 2026.12

The ``@speaker`` keyword designates which characters have **speaking roles** (vocal utterances) in a scene. This is distinct from ``@char``, which lists all characters present in a scene.

**Key differences from @char:**

- Every speaker is a character, but not every character is a speaker (e.g., a silent observer, an animal, a corpse).
- ``@speaker`` accepts either the character's primary name or an ``@alias`` — use whichever name the scene uses for that character.
- The audio generation system uses ``@speaker`` tags to build the cast list and align utterances to voices.

Syntax::

    @speaker: CharacterName
    @speaker: AliasName

Multiple speakers can be listed, comma-separated::

    @speaker: Jane, Bob, @alias: The Narrator

Example scene header::

    @tag: Scene1
    @pov: Jane
    @char: Jane, Bob, Spot
    @speaker: Jane, Bob
    @location: Living Room

    # Jane and Bob speak; Spot (the dog) is present but does not speak.

.. seealso::

   :ref:`umbra-tutorials-speakers-and-voices` — Speaker setup and voice design tutorial.
   :ref:`umbra-book-data-character-tokens` — Character tokens in manuscript text.

.. _umbra-keywords-entity-sheet:

Entity Sheet Keywords
---------------------

These keywords appear in entity notes (character, location, object, organisation sheets) within the keyword block.

.. list-table:: Entity Sheet Keywords
   :header-rows: 1
   :widths: 15 40 45

   * - Keyword
     - Purpose
     - Syntax
   * - ``@alias``
     - Alternate name for the entity
     - ``@alias: Name | pronunciation``
   * - ``@attr``
     - Entity attribute (built-in or custom ``x_``)
     - ``@attr: key | value``
   * - ``@pron``
     - Per-language pronunciation guide
     - ``@pron: lang | respelling | /ipa/``

**Built-in Character Attributes (``@attr``):**

The following built-in attributes are available for characters (defined in ``CHARACTER_COLUMNS``):

.. list-table:: Character Attributes
   :header-rows: 1
   :widths: 25 35 40

   * - Attribute Key
     - Description
     - Example
   * - ``kind``
     - Entity kind (character, narrator, oneoff)
     - ``character``
   * - ``slot``
     - Token slot number
     - ``1``
   * - ``fn`` / ``mn`` / ``ln``
     - First / middle / last name
     - ``John`` / ``Q`` / ``Public``
   * - ``nick``
     - Nickname
     - ``Johnny``
   * - ``title`` / ``suffix``
     - Title and suffix
     - ``Dr.`` / ``Jr.``
   * - ``race`` / ``race_detail``
     - Race/species
     - ``Human`` / ``Caucasian``
   * - ``age`` / ``height`` / ``hair`` / ``eyes``
     - Physical description
     - ``35`` / ``6'1"`` / ``Brown`` / ``Blue``
   * - ``lang_native`` / ``lang_alt``
     - Native/alternate languages
     - ``en`` / ``es``
   * - ``personality`` / ``quirks`` / ``mannerisms``
     - Personality traits
     - ``Introverted`` / ``Taps fingers``
   * - ``biggest_fear`` / ``biggest_confidence``
     - Core motivations
     - ``Failure`` / ``Intellect``
   * - ``voice``
     - General voice description (legacy)
     - ``Deep, calm``
   * - ``voice_demographics``
     - **Age, gender, accent**
     - ``middle-aged male, British RP``
   * - ``voice_timbre``
     - **Vocal texture/resonance**
     - ``gravelly, deep, resonant``
   * - ``voice_pacing``
     - **Speech speed/rhythm**
     - ``slow, deliberate, measured``
   * - ``voice_emotional``
     - **Default emotional tone**
     - ``weary, stoic, authoritative``
   * - ``voice_matrix``
     - Voice matrix asset code
     - ``jane_smith_voice``
   * - ``drop_attrib``
     - Drop attribution in audio
     - ``true``

The four voice description fields (``voice_demographics``, ``voice_timbre``, ``voice_pacing``, ``voice_emotional``) are used to document the voice design for audio generation. See :ref:`umbra-tutorials-speakers-and-voices` for detailed guidance.

.. _umbra-keywords-guide:

Guide Document Keywords
-----------------------

Guide documents (in the **Guides** root folder) support additional keywords for translation and processing control:

.. list-table:: Guide Keywords
   :header-rows: 1
   :widths: 15 40 45

   * - Keyword
     - Purpose
     - Syntax
   * - ``@guide``
     - Link to a guide document
     - ``@guide: GuideName``
   * - ``@chapter``
     - Chapter marker within a guide
     - ``@chapter: 1``
   * - ``@srchash``
     - Source text hash for change detection
     - ``@srchash: abc123...``
   * - ``@status``
     - Processing status
     - ``@status: translated``
   * - ``@lang``
     - Target language code
     - ``@lang: fr``
   * - ``@mark``
     - Review mark
     - ``@mark: needs-review``

.. _umbra-keywords-syntax:

Syntax Rules
------------

- Keywords must appear at the **start of a line** (after optional whitespace).
- The keyword and its value are separated by a colon (``:``).
- Multiple values are comma-separated.
- Keywords are case-sensitive (use exact casing as shown above).
- The keyword block ends at the first non-keyword, non-blank, non-comment line.
- Lines starting with ``%`` are comments and ignored by the parser.
- Lines starting with ``#`` are headings and end the keyword block.

Example keyword block::

    # Chapter 1: The Beginning
    @tag: Ch1
    @pov: Jane
    @char: Jane, Bob
    @speaker: Jane, Bob
    @location: Kitchen
    @plot: MainPlot
    % This is a comment
    @attr: voice_demographics | young adult female, American
    @attr: voice_timbre | bright, clear
    @attr: voice_pacing | conversational, energetic
    @attr: voice_emotional | warm, enthusiastic

    The morning light streamed through the kitchen window...
