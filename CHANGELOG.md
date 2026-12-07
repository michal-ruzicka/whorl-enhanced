# Changelog

All notable changes to this project will be documented in this file. Versions
up to 1.0.11 are releases of the upstream [Whorl](https://github.com/dend/whorl),
which this fork starts from.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [v1.2.0] – 2026-12-07

The suggestion list can be driven from the keyboard alone, and picks
contacts into Bcc as well.

### Added

- Four actions at the bottom of the suggestion list, each with its shortcut,
  which can also be clicked: Enter mentions the contact and adds it to the
  default field (a setting, To unless changed), Shift+Enter to the other of
  To and Cc, Ctrl+Enter only mentions it, and Ctrl+Shift+Enter adds it to
  Bcc. On macOS, Command takes the place of Ctrl.
- With Alt, the To, Cc and Bcc shortcuts add the contact without the mention
  and remove the typed `@query`, which adds a recipient without leaving the
  message body. Holding Alt switches the list's labels to this.
- Tab or Shift+Tab moves between the contacts and the actions; among the
  actions the arrow keys choose one and Enter does it, so no key combination
  is needed.
- While Ctrl or Shift is held, the actions it leads to are highlighted, with
  the held keys in bold in their shortcuts, so the outcome shows before Enter
  is pressed.

### Changed

- The four actions replace the To, Cc and None buttons, which held for the
  whole message. Tab and Shift+Tab no longer pick a contact; Enter,
  Shift+Enter or a click does.
- A contact who is already a recipient moves to the field just chosen.
  Before, a mention into Cc left a contact in To where it was.
- A new icon, an @ opening into a whorl, in white line art on a black disc,
  sets the fork apart from the upstream Whorl. It is a single SVG used at
  every size, so the PNG icons are gone.

### Fixed

- The contact under the mouse pointer was highlighted as well as the one
  chosen with the arrow keys, so a pointer resting over the list left a
  second contact highlighted. Only the chosen one is highlighted now, and the
  list opening or changing under a pointer at rest no longer moves the choice
  to it; moving the mouse still does.
- Each letter typed after `@` starts its own contact lookup, and with a slow
  address book (CardBook, large books) a late answer could replace a newer
  one, or reopen the list after the contact had been picked or the `@query`
  deleted; that list then reacted to nothing until the window was closed.
  Only the answer to the latest lookup counts now. Ctrl+Enter or
  Ctrl+Shift+Enter pressed before the first answer waits for it and picks
  its first contact, instead of reaching Thunderbird, which would send the
  message with the bare `@query` in it.

## [v1.1.0] – 2026-12-02

First release of the Whorl Enhanced fork. It installs as a separate add-on
(`whorl-enhanced@ruzicka.mich`) next to, or instead of, the upstream Whorl.

### Added

- Contacts from the CardBook add-on, which keeps them outside Thunderbird's
  address books, are suggested too. A new option turns this source off.
- Mentioned contacts can go to Cc as well as To. The default is a setting
  (To, Cc or nowhere); the suggestion list has To, Cc and None buttons for the
  message being written, and Shift+Enter, Shift+Tab or Shift+click picks a
  contact for the other of To and Cc.
- Every address of a contact is suggested, not only the first two.
- The search ignores diacritics (`@ruz` finds Růžička), and every word of the
  query has to match (`@jan nov`). Matches at the start of a word come first.

### Fixed

- A contact whose name contains a comma ("Novák, Jan") or other special
  characters was added to the To field as several broken recipients. Names are
  now quoted.
- Addresses and names were missed in vCards with grouped properties
  (`item1.EMAIL`, as Google contacts use), parameters on `FN`, folded lines or
  escaped characters. A contact without `FN` takes its name from `N` or `ORG`.
- A bare trigger character listed no address book contacts at all.

### Changed

- Releases are GPG-signed XPIs named `whorl-enhanced.vX.Y.Z.xpi`, uploaded to
  GitHub Releases by hand. The XPI is reproducible: `pack-release` builds the
  same bytes from the same source on Linux, macOS and Windows, and CI checks
  that on every push. CI no longer publishes releases.

## [1.0.11] – 2026-11-22

### Fixed

- Mentions are `mailto:` links again in HTML messages. In plain-text messages they still read as just `@Name`.

## 1.0.10 – 2026-11-22

### Fixed

- In plain-text messages, mentions were followed by `<mailto:...>` and an invisible zero-width space.
- Deleting a mention with Backspace could lose the space before it, so typing `@` straight after didn't open the dropdown.
- Deleting a mention with text right after it left an invisible character behind.

### Added

- Deleting a mention with Backspace can be undone.

### Changed

- The autocomplete dropdown renders in a shadow root and is closed before a message is sent.
- Mentions are plain `@Name` text instead of `mailto:` links. (Reverted in 1.0.11.)

## 1.0.9 – 2026-11-22

### Fixed

- The autocomplete dropdown stayed in the message body after it closed. It's now removed when it closes, and copies left by older versions are removed from drafts, replies and forwards.

## 1.0.8 – 2026-01-30

### Fixed

- The background script could set itself up twice when a message woke it. It now records in session storage that setup has run.
- Added an empty `onStartup` listener so the background script runs when Thunderbird starts.

### Changed

- Script registration no longer retries or unregisters first.
- Removed the `onInstalled` listener. Setup runs at the top level of the background script.

## 1.0.7 – 2026-01-29

### Fixed

- The compose script didn't load when Thunderbird started. Added `onInstalled` and `onStartup` handlers, with retries.
- Custom contacts and blocklist entries weren't saved. They're now saved as soon as they're added or removed.

### Added

- 16 and 32 px icons for tabs and toolbars.
- Favicon links on the options page.

### Changed

- Script registration retries up to 3 times, 500 ms apart.
- Existing scripts are unregistered before they're registered again.


[Unreleased]: https://github.com/michal-ruzicka/whorl-enhanced/compare/v1.2.0...HEAD
[v1.2.0]: https://github.com/michal-ruzicka/whorl-enhanced/compare/v1.1.0...v1.2.0
[v1.1.0]: https://github.com/michal-ruzicka/whorl-enhanced/compare/1.0.11...v1.1.0
[1.0.11]: https://github.com/dend/whorl/tree/1.0.11
