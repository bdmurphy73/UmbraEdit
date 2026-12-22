Installation
============

This guide covers installing UmbraEdit on Linux, macOS, and Windows.

System Requirements
-------------------

- **OS:** Linux (glibc 2.31+), macOS 12+, Windows 10/11
- **CPU:** x86_64 or ARM64
- **RAM:** 4 GB minimum, 8 GB recommended
- **Disk:** 500 MB for application + project space
- **Dependencies (bundled in releases):**
  - Python 3.12+
  - PyQt6 6.6+
  - Pandoc 3.x (required for DOCX import, EPUB/PDF export)
  - Tectonic or latexmk (for PDF via LaTeX)

Linux
-----

### AppImage (Recommended)

1. Download the latest ``UmbraEdit-*.AppImage`` from `GitHub Releases <https://github.com/bdmurphy73/UmbraEdit/releases>`_
2. Make executable: ``chmod +x UmbraEdit-*.AppImage``
3. Run: ``./UmbraEdit-*.AppImage``

The AppImage includes Python, Qt, Pandoc, and Tectonic — no system dependencies needed.

### Flatpak

.. code-block:: bash

   flatpak install flathub com.umbraedit.UmbraEdit

### From Source (Development)

.. code-block:: bash

   git clone https://github.com/bdmurphy73/UmbraEdit.git
   cd UmbraEdit
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   # Install system deps: pandoc, tectonic
   python -m umbraedit

**System dependencies (Ubuntu/Debian):**

.. code-block:: bash

   sudo apt install pandoc tectonic

**Arch Linux:**

.. code-block:: bash

   sudo pacman -S pandoc tectonic

**Fedora:**

.. code-block:: bash

   sudo dnf install pandoc tectonic

macOS
-----

### DMG Installer (Recommended)

1. Download ``UmbraEdit-*.dmg`` from `GitHub Releases <https://github.com/bdmurphy73/UmbraEdit/releases>`_
2. Open the DMG and drag UmbraEdit to Applications
3. **First launch:** Right-click → Open (bypasses Gatekeeper for unsigned builds)

### Homebrew

.. code-block:: bash

   brew install pandoc tectonic
   # Then run from source or download AppImage

### From Source

.. code-block:: bash

   git clone https://github.com/bdmurphy73/UmbraEdit.git
   cd UmbraEdit
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -e .
   python -m umbraedit

**Note:** On Apple Silicon, ensure you're using the native Python (not Rosetta).

Windows
-------

### Installer (Recommended)

1. Download ``UmbraEdit-Setup-*.exe`` from `GitHub Releases <https://github.com/bdmurphy73/UmbraEdit/releases>`_
2. Run the installer
3. Launch from Start Menu

The installer bundles Python, Qt, Pandoc, and Tectonic.

### Scoop

.. code-block:: powershell

   scoop bucket add extras
   scoop install umbraedit

### From Source (Development)

.. code-block:: powershell

   git clone https://github.com/bdmurphy73/UmbraEdit.git
   cd UmbraEdit
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   python -m umbraedit

**Prerequisites:** Install `pandoc` and `tectonic` via Chocolatey or Scoop:

.. code-block:: powershell

   choco install pandoc tectonic
   # or
   scoop install pandoc tectonic

Verifying the Installation
--------------------------

1. Launch UmbraEdit
2. Open **Help → About** — verify version matches the release
3. Open **Tools → Check Dependencies** — all should show green checkmarks
4. Create a test project: **File → New Project** → choose a folder → enter title/author

If Pandoc or Tectonic are missing, the dependency check will show a warning with install instructions.

Troubleshooting
---------------

| Issue | Solution |
|-------|----------|
| "Pandoc not found" | Install Pandoc 3.x from `pandoc.org <https://pandoc.org/installing.html>`_ |
| "Tectonic not found" | Install Tectonic from `tectonic-typesetting.github.io <https://tectonic-typesetting.github.io/en-US/install.html>`_ |
| AppImage won't run on Linux | ``chmod +x UmbraEdit-*.AppImage``; install ``libfuse2`` if needed |
| macOS "app is damaged" | ``xattr -cr /Applications/UmbraEdit.app`` then right-click → Open |
| Windows SmartScreen blocked | Click "More info" → "Run anyway" |
| Qt plugin errors | Ensure no conflicting Qt installations; use the bundled versions |

Updating
--------

- **AppImage/DMG/Installer:** Download the new release and replace
- **Flatpak:** ``flatpak update``
- **Source:** ``git pull && pip install -e .``

Projects are forward-compatible — opening a project in a newer version updates the project metadata automatically.

Uninstalling
------------

- **AppImage:** Delete the AppImage file
- **Flatpak:** ``flatpak uninstall com.umbraedit.UmbraEdit``
- **DMG/Installer:** Use system uninstaller or delete from Applications / Start Menu
- **Source:** Delete the clone directory and virtual environment

Your projects (``.md`` files + ``umbra/`` folder) are **never touched** by uninstall — they remain in your chosen project folders.

Next Steps
----------

- :doc:`tour` — Learn the interface
- :doc:`../tutorials/first-book` — Write your first book