# Accessibility

Everyone taking the course should be able to use these notes. We aim for level AA of the [Web Content Accessibility Guidelines (WCAG) 2.1](https://www.w3.org/TR/WCAG21/). The site doesn't fully meet it yet, and the gaps we know about are listed below.

## What works

- **Keyboard.** The top bar, the home page and search work with <kbd>Tab</kbd> and <kbd>Enter</kbd>, with a clear outline on the item you're on. Press <kbd>/</kbd> to search and <kbd>Esc</kbd> to close it.
- **Small screens and zoom.** The main pages fit a screen 320 pixels wide without scrolling the whole page sideways.
- **Light and dark.** The site follows your device setting, and a button in the top bar switches it.
- **Less motion.** Animations are reduced if your device is set to reduce motion.
- **Easier reading.** The main text uses Atkinson Hyperlegible, a font designed for readers with low vision, and explanations start in plain words.
- **Diagrams.** The main diagrams have text descriptions for screen readers.

## Known limitations

- When search is open, <kbd>Tab</kbd> can move to the page behind it. Press <kbd>Esc</kbd> to close search first.
- There is no "skip to content" link, so keyboard users have to tab through the top bar.
- Some small labels have slightly low contrast, mostly the web addresses on the Resources page and a few labels in light mode.
- The flashcard, and some diagrams with buttons inside them, may be announced in a confusing way by a screen reader.
- Videos are on YouTube and made by other people, so captions and transcripts vary.

## What has been tested

Last checked in December 2026.

- An automated check (axe-core, WCAG 2.1 A and AA rules) of the home, topic A1.1, flashcards, practice, specimen papers, glossary, exam and resources pages, in light and dark mode.
- Keyboard use and a 320 pixel wide screen, in Chromium.

It hasn't been tested with a screen reader yet, and not every topic page has been checked. Automated checks miss things, so reports from real use are very welcome.

The site needs a current version of a browser such as Chrome, Edge, Safari or Firefox, with JavaScript on. The [plain copy of the notes](https://d1v4nchik.github.io/dpcomputerscience27/notes/glossary.html) is simpler and may suit some tools better.

## Report a barrier

If something is hard or impossible to use, [tell us about it](https://github.com/d1v4nchik/dpcomputerscience27/issues/new?template=accessibility.yml). It helps to say which page you were on, what you were trying to do, and which device, browser or assistive tool you use. You don't need to share anything about your health or a disability.

Barriers that stop someone from studying come first. If you're changing the site yourself, please check your change with the keyboard, in light and dark mode, and on a narrow screen.
