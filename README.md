# UmbraEdit

<img align="left" style="margin: 0 0 4px 0;" src="https://github.com/bdmurphy73/UmbraEdit/blob/main/UmbraEdit.svg">

UmbraEdit is under active development. It changes every day. while you can start, edit and use the product it isn't stable enough to commit your book project yet.

UmbraEdit is a plain text editor designed for writing novels assembled from many smaller text documents. It uses a minimal formatting syntax inspired by Markdown, and adds a meta data syntax for comments, synopsis, and cross-referencing. It's designed to be a simple text editor that allows for easy organisation of text and notes, using human readable text files as storage for robustness. The project format is well suited both for version control software and file synchronisation tools.

UmbraEdit is based on novelWriter 26.3 by Veronica Berglyd Olsen (novelwriter.io) and is licensed under the same GPL v3.0 license.

B.D. Murphy is modifying the original using AI to make it part of his Umbratools publishing system.

The ideas:

1) Write the novel. Make it simple while writing. Formatting is later.
2) Have the entire project together. Not the novel text here and metadata you need somewhere else. All together. 2.a) ePub, paperback (print pdf), audio all start with the same story text, but each needs something different. Put everything into one project (ISBNs, book blurb, search terms, genere/categories BISAC codes, cover, etc)
3) With everything together formatting and publishing is simpler
4) The goal is to write (human written) a novel, then use AI to help with everything else. At the end of the process there will be ePub, Paperback/Hard cover, audio versions in 10 languages.

##UPDATE 12/18/2026
I needed to add book metadata and I wanted to align front matter and back matter. This turned into a bigger project. I put the basic Level-1.txt doc into the documents folder. I want to have the entire book project in one spot. Not multiple files to make a book. Front matter items are obvious, but what about what isn't inside. The cover image, the blurb, the Amazon search terms, BISAC genre codes, etc. This update is trying to enhance the top level what is available. After this is built I have to test all the features. Yes the AI will build and run its tests. Then I will try them, find the issues and have the AI fix them. At some point, when I'm not making big changes and big fixes I will being putting every issue into GitHub. 

Not being an expert on everything can be mitigated with AI (IN SOME CASES). I didn't know about the GitHub actions to create releases. I was pleased when it started, made the release packages so I could try them. I found issues. My frustration is when multiple systems need to be in sync and each uses different words/statements to describe their version. Documentation isn't up to date, so what I search for doesn't match. What I need to do is showing the old version. Action secrets, variables, environment variables. I know what each is, but getting each detailed variable setup by the AI on the mac, to Github, to then updated the website through an action. I'm the broken part in the middle.

For more details, and how to install and use UmbraEdit, please see the main website and documentation. [UmbraTools](https://umbratools.com) 
B.D. Murphy's website is [authorbdmurphy](https://authorbdmurphy.com)

This project is a fork of novelWriter. Taking the great start and extending it. I use AI to help.

**Project Links**

* Website: [UmbraEdit](https://umbratools.com/edit)
* Documentation: [UmbraEdit Docs](https://umbratools.com/edit/docs)


## Implementation

UmbraEdit is written in Python and uses Qt6 with PyQt6 Python binding as the UI framework. It runs on Linux, Windows and MacOS. It can in principle run on any Operating System that also supports Qt, PyQt and Python.

<p align="center">
  <img width="80%" src="https://github.com/bdmurphy73/UmbraEdit/blob/main/UmbraEdit_MainScreen.png">
</p>


## Project Contributions

****** Issues need to be - github ****
Please don't make feature pull requests without first having discussed them with the maintainer.
You can make a feature request in the [issues tracker](https://github.com/bdmurphy73/UmbraEdit/issues),
or if the idea isn't fully formed, start a [discussion](https://github.com/bdmurphy73/UmbraEdit/discussions).

Please also don't make pull requests to reformat or rewrite existing code unless there is a very good reason for doing so. 

See our [AI Policy](https://github.com/bdmurphy73/UmbraEdit/blob/main/AI_POLICY.md) for details on using AI.

Fixes and patches are welcome. Contributions related to packaging and installing UmbraEdit will also be appreciated. Before contributing any code, please read the full
[Contributing Guide](https://github.com/bdmurphy73/UmbraEdit/blob/main/CONTRIBUTING.md).

## Original Credits

Project credits are available in [CREDITS.md](https://github.com/bdmurphy73/UmbraEdit/blob/main/CREDITS.md).

**Note:** New features and most pre-releases are made on the `main` branch. Full releases are made from the `release` branch. So if you're submitting a fix to a current release, **including changes to documentation**, they must be made to the `release` branch.


## Licence

This is Open Source software, and UmbraEdit is licensed under GPLv3. See the
[GNU General Public License website](https://www.gnu.org/licenses/gpl-3.0.en.html) for more details, or consult the [License](https://github.com/bdmurphy73/UmbraEdit/blob/main/LICENSE.md)
document. Bundled assets and their licenses are listed in the
[Credits](https://github.com/bdmurphy73/UmbraEdit/blob/main/CREDITS.md) document.

## Far future ideas
* How do I make collaboration possible? If you want to send the book to an editor they want word with tracking on. UmbraEdit doesn't support anything like that now. It would take an export to word then import it back - I don't like that. Change tracking is the easy part right now.
* Can this functionality be online - The data is secure online - in your storage - and you share it with a collaborator or editor. Everyone uses a common web interface.
* If a webpage interface isn't practical how about just the storage. Each user loads the app and then points to a common line storage location to view and edit. 
* Multiple people editing will have issues that need to be resolved, file locking, versions. How / who resolves conflicts. Roles will need to be enabled and enforced (big change). Author vs Editor vs Beta Reader (They can only add comments).	


