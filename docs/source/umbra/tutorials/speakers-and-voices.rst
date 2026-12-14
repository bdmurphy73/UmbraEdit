.. _umbra-tutorials-speakers-and-voices:

Speakers And Voices
===================

This tutorial covers how to designate speakers in your manuscript and design their voices for audio generation.

.. _umbra-speaker-tag:

The @speaker Tag
----------------

UmbraEdit provides a special ``@speaker`` keyword to designate which characters are speakers (i.e., characters who have vocal utterances in the text). This is distinct from the ``@char`` keyword, which marks any character appearing in a scene.

**Key distinction:** Every speaker is a character, but not every character is a speaker. For example, a dog named Spot may be a ``@char`` in a scene (performing actions), but would not be a ``@speaker`` since dogs don't speak dialogue.

The ``@speaker`` tag accepts either the character's primary name or an alias (defined via ``@alias``). This allows you to use the name appropriate for the current scene — for example, using "Bob" instead of "Robert" if the scene only refers to him as Bob.

Syntax::

    @speaker: CharacterName
    @speaker: AliasName

Example::

    @char: Robert
    @alias: Bob
    @speaker: Bob

    # In the scene text:
    "Bob," she said. "Are you coming?"

The audio generation system uses the list of ``@speaker`` tags to know which characters have speaking roles. This helps the system:

- Align utterances to possible speakers
- Flag unknown speakers (e.g., a random "Who goes there?" in the text) for user review
- Build a cast list for audio production

.. _umbra-voice-design:

Speaker Voice Design
--------------------

A voice design prompt translates acoustic and acting traits into natural language so the text-to-speech (TTS) model can synthesize a consistent vocal identity. Rather than relying on abstract personality labels, effective descriptions stack concrete attributes across four core dimensions: **demographics, timbre, pacing, and emotional delivery**.

Combine one or two descriptors from each category into a single, natural sentence.

.. list-table:: Voice Design Dimensions
   :header-rows: 1
   :widths: 30 35 35

   * - Dimension
     - What It Controls
     - Example Words & Phrases
   * - **Demographics & Accent**
     - Perceived age, gender, and regional inflection
     - Young adult, middle-aged, elderly, male, female, neutral, American, British (RP), Scottish, Australian, subtle Southern drawl, transatlantic
   * - **Timbre & Texture**
     - Vocal resonance, weight, and physical quality
     - Warm, gravelly, raspy, velvety, crisp, resonant, airy, breathy, nasal, deep, bright, rich, smooth, husky
   * - **Pacing & Cadence**
     - Speed, rhythm, and articulation
     - Measured, brisk, deliberate, unhurried, staccato, rhythmic, conversational, clipped, clear enunciation, drawling
   * - **Tone & Emotion**
     - Attitude, energy level, and emotional coloring
     - Authoritative, wry, melancholic, earnest, stoic, weary, enthusiastic, detached, soothing, urgent, sardonic

Example Prompt Formulas
~~~~~~~~~~~~~~~~~~~~~~~

- **Narrator / Documentary:** *"A middle-aged British male voice with a deep, resonant timbre, measured pacing, and a calm, authoritative tone."*

- **Character (Weary Veteran):** *"A gravelly, older male voice with a subtle American accent, slow deliberate cadence, and a weary, stoic delivery."*

- **Character (Energetic Youth):** *"A bright, crisp young female voice with a fast, conversational pace and an earnest, enthusiastic tone."*

Quick Rules for Users
~~~~~~~~~~~~~~~~~~~~~

- **Keep it acoustic:** Describe how the voice *sounds* (e.g., *"raspy and low"*), not the character's backstory (e.g., *"a retired detective"*).

- **Avoid contradictions:** Pairing *"whispered"* with *"booming"* or *"monotone"* with *"theatrical"* causes unstable synthesis.

- **Front-load key traits:** Place the most critical attributes (gender, age, accent) at the beginning of the prompt.

.. _umbra-voice-description-fields:

Voice Description Fields on Character Sheets
--------------------------------------------

Each character sheet in the **Characters** root folder now includes four dedicated fields for voice design, stored as ``@attr`` keywords:

.. list-table:: Voice Description Attributes
   :header-rows: 1
   :widths: 25 75

   * - Attribute Key
     - Purpose
   * - ``voice_demographics``
     - Perceived age, gender, and accent (e.g., "middle-aged male, subtle American accent")
   * - ``voice_timbre``
     - Vocal texture and resonance (e.g., "gravelly, deep, resonant")
   * - ``voice_pacing``
     - Speech speed and rhythm (e.g., "slow deliberate cadence, measured")
   * - ``voice_emotional``
     - Default emotional delivery (e.g., "weary, stoic, authoritative")

These fields appear in the character note's keyword block. For example::

    # Jane Smith
    @tag: Character
    @attr: voice_demographics | young adult female, neutral American accent
    @attr: voice_timbre | bright, crisp, clear
    @attr: voice_pacing | fast, conversational, energetic
    @attr: voice_emotional | earnest, enthusiastic, warm
    @attr: voice_matrix | jane_smith_voice

**Character example:** *"A gravelly, older male voice with a subtle American accent, slow deliberate cadence, and a weary, stoic delivery."*

The ``voice_matrix`` attribute links to a voice matrix asset (``.uvmx`` file) that contains the actual TTS model configuration. The voice description fields above serve as documentation and a prompt reference for creating or selecting the appropriate voice matrix.

.. _umbra-speaker-workflow:

Workflow: Setting Up Speakers for Audio
---------------------------------------

1. **Create character sheets** in the Characters root folder for all characters.

2. **Mark speakers** using ``@speaker:`` in scenes where they have dialogue. Use the name or alias appropriate for that scene.

3. **Design voices** by filling in the four voice description fields (``voice_demographics``, ``voice_timbre``, ``voice_pacing``, ``voice_emotional``) on each speaker's character sheet.

4. **Create or import voice matrices** for each speaker in the Voice Manager, referencing the voice descriptions as a guide.

5. **Run the audio generation** — the system will use the ``@speaker`` tags to build the cast list and match utterances to voice matrices.

.. seealso::

   :ref:`umbra-tutorials-prepare-an-audiobook` — Full audiobook production workflow.
   :ref:`umbra-reference-voice-matrix-format` — Voice matrix file format specification.
   :ref:`umbra-book-data-character-tokens` — Character token usage in manuscript text.
