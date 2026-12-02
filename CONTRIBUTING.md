# Contributing to Whorl Enhanced

Whorl Enhanced is a fork of [Whorl](https://github.com/dend/whorl). Fixes that
are not specific to the fork are worth offering upstream as well.

Thank you for your interest in contributing! This guide will help you get started with development and explain how to submit your contributions.

## Understanding the Project

Whorl Enhanced is a Thunderbird extension built using the WebExtension API (Manifest V3). Before diving into the code, it helps to understand how Thunderbird extensions work.

### Recommended Reading

If you're new to Thunderbird extension development, these resources will help you get up to speed:

- [Thunderbird WebExtension API Documentation](https://webextension-api.thunderbird.net/en/stable/) - The official API reference for Thunderbird extensions
- [Thunderbird Extension Development Guide](https://developer.thunderbird.net/add-ons/mailextensions) - Getting started with MailExtensions
- [Manifest V3 Changes](https://webextension-api.thunderbird.net/en/stable/changes/128.html) - Important changes in Thunderbird 128+
- [Compose Scripts](https://webextension-api.thunderbird.net/en/stable/scripting.compose.html) - How compose scripts work (used heavily in this extension)

### Project Architecture

All source code lives in the `src/` directory. The extension consists of three main parts:

1. **Background Script** (`src/background.js`) - Runs persistently and handles contact lookups, settings management, and recipient manipulation via the Thunderbird APIs.

2. **Compose Script** (`src/compose-script.js`) - Injected into email compose windows. Handles the autocomplete UI, keyboard events, and mention insertion.

3. **Options Page** (`src/options.html`, `src/options.js`, `src/options.css`) - The settings interface where users configure the extension.

Understanding how these pieces communicate is important. The compose script sends messages to the background script to fetch contacts and trigger recipient updates. Settings are stored via `browser.storage.local` and synchronized across all components.

## Setting Up Your Development Environment

### Prerequisites

You'll need:
- **Thunderbird 128 or later** - The extension uses Manifest V3 features that require this version
- **Git** - For cloning and version control
- **A text editor** - Any editor works, but one with JavaScript support is helpful
- **Python 3.8 or later** - For packaging the XPI (standard library only)
- **Node.js 26** - For the unit tests (no npm packages)

### Getting the Code

Start by forking the repository on GitHub, then clone your fork locally:

```bash
git clone <url-of-your-fork> whorl-enhanced
cd whorl-enhanced
```

### Building the Extension

Before you can install the extension in Thunderbird, you need to package it as an XPI file:

```bash
./pack-release          # Linux / WSL / macOS
pack-release.cmd        # Windows (py launcher or python on PATH)
```

This creates `dist/whorl-enhanced.v<version>.xpi` and prints its SHA-256. See
[Packaging](#packaging) for how it is built.

### Installing in Thunderbird

There are two ways to load the extension for development:

**Option 1: Load Temporarily (Recommended for Development)**

This method is quick but requires reloading after each Thunderbird restart:

1. Open Thunderbird
2. Open Add-ons and Themes from the Tools menu
3. Click the gear icon and choose Debug Add-ons
4. Click Load Temporary Add-on
5. Navigate to the `src/` folder and select `manifest.json`

**Option 2: Install from XPI**

This persists across restarts but requires rebuilding the XPI after changes:

1. Build the XPI with `pack-release`
2. Open Add-ons and Themes from the Tools menu
3. Click the gear icon and choose Install Add-on From File
4. Select the XPI from `dist/`

### Development Workflow

When making changes:

1. Edit the source files in `src/`
2. For **background.js** or **options** changes: Click "Reload" in the Debug Add-ons page
3. For **compose script** changes: Open a new compose window (existing windows won't update)
4. Check the Error Console for errors (Tools menu, then Developer Tools)

## Packaging

Both wrappers run `pack-release.py` (Python standard library only), which
reads the version from `src/manifest.json`, the release date from the
`## [vX.Y.Z] – YYYY-MM-DD` heading of that version in `CHANGELOG.md`, and
writes `dist/whorl-enhanced.vX.Y.Z.xpi`: a ZIP archive with the files of
`src/` at its root.

The manifest version is the single source of truth for what is being built,
the way `pluginst.inf` is in the tc-* projects:

| `version` in `src/manifest.json` | `CHANGELOG.md` must have | `pack-release` builds |
|---|---|---|
| `X.Y.Z` (a release) | `## [vX.Y.Z] – YYYY-MM-DD`, and no `[Unreleased]` | `whorl-enhanced.vX.Y.Z.xpi`, its entries dated with that date |
| `X.Y.Z-devel` (the next version, in progress) | `## [Unreleased]`, and no dated `vX.Y.Z` | `whorl-enhanced.vX.Y.Z-devel.xpi`, its entries dated 1980-01-01 |

Anything else stops the build with a message saying what to change.
Thunderbird loads an `X.Y.Z-devel` version with a warning about its format
(only plain dotted numbers are expected) and shows it as `X.Y.Z-devel` in the
add-on manager, which is the point: a development build installed somewhere
says so. It counts as older than `X.Y.Z`, so the release installs over it as
an upgrade. The release date stays in `CHANGELOG.md` because the manifest has
no place for it: Gecko warns about any key it does not know, and a release
must load without warnings (checked with Thunderbird 153 ESR, which knows
neither `version_name` nor a custom key).

The files to pack are listed in `FILES` in `pack-release.py`. The script
refuses to build when a file in `src/` is missing from the list or a listed
file is missing from `src/`: add a new file to `FILES` in the same commit.

### Reproducible Builds

Every packaging run from the same source commit must produce a byte-identical
XPI, so anybody can verify that a published XPI was built from the published
source without having to trust the machine that built it. All platforms run
the same single implementation (`pack-release.py`), so cross-platform
byte-identity holds by construction; no system `zip` tool is involved. The
script normalizes every source of non-determinism:

| Source | Normalization |
|---|---|
| File modification times | Every entry carries the release date from `CHANGELOG.md`, 00:00:00 (a development build: 1980-01-01, the earliest a ZIP entry can hold) |
| Archive entry order | The explicit, sorted `FILES` list, no directory-walk order |
| Entry attributes | "Made by" Unix, mode `0644`, no extra fields, no archive comment (Python would otherwise record the platform it runs on) |
| Line endings | Taken as committed: `.gitattributes` checks text out with LF everywhere, and a CR in a text file stops the build instead of reaching the XPI |
| Compression | None: every entry is stored (see below) |

The XPI is deliberately not compressed: deflate streams are not stable across
compressor builds (classic zlib and zlib-ng emit different, equally valid
bytes for the same input), and for an add-on of about 80 KB the larger size
is a fair price for a byte-identity guarantee that cannot drift with any
toolchain. Thunderbird installs stored entries like any others (checked with
Thunderbird 153 ESR).

## Making Changes

### Testing Your Changes

Before submitting, verify your changes work correctly:

- **Theme support**: Test in both light and dark Thunderbird themes
- **Settings persistence**: Change settings, restart Thunderbird, confirm they persist
- **Edge cases**: Test with empty address books, no recipients, special characters in names
- **Keyboard navigation**: Ensure arrow keys, Enter, Tab, and Escape work in the dropdown
- **Error handling**: Check the console for errors or warnings

### UI Changes

If you're changing the options page or the dropdown, match Thunderbird's own settings UI: flat sections with thin dividers, 13px text, outlined buttons, and light and dark themes through `prefers-color-scheme`.

## Submitting Your Contribution

### Creating a Pull Request

1. Create a new branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and commit them with clear, descriptive messages

3. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

4. Open a pull request against the main repository

### Pull Request Description

Your PR description should include:

- **What** the change does
- **Why** it's needed (link to an issue if applicable)
- **How** you tested it
- Screenshots for any UI changes
- Any breaking changes or migration notes

### AI Disclosure Requirement

**If you used AI tools to help write code or documentation in your contribution, you must disclose this in your pull request description.**

This includes tools like GitHub Copilot, ChatGPT, Claude, Cursor, or similar AI assistants. Please specify:

- Which AI tool(s) you used
- What portions of the contribution were AI-assisted

This requirement exists for transparency and helps maintainers understand the origin and context of contributions. There's no penalty for using AI tools - I just ask that you're upfront about it.

## Reporting Issues

Found a bug or have a feature idea? Open an issue on GitHub.

For bug reports, include:

- Your Thunderbird version (from Help, About Thunderbird)
- Your operating system
- Steps to reproduce the problem
- What you expected to happen vs. what actually happened
- Any error messages from the console

For feature requests, describe the use case and why it would be valuable. Be open to discussion about whether and how to implement it.

## Getting Help

If you're stuck or have questions about contributing:

- Check existing issues and pull requests for similar discussions
- Open a new issue with your question
- Review the Thunderbird documentation linked above

## Code of Conduct

I'm committed to providing a welcoming environment for all contributors. Please:

- Be respectful and constructive in discussions
- Welcome newcomers and help them get started
- Focus on technical merits when reviewing contributions
- Assume good intentions

Thank you for contributing!
