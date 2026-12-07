<div align="center">
	<br>
	<br>
	<img src="src/icon.svg" alt="Whorl Enhanced" height="96">
	<br>
	<br>
	<h1>Whorl Enhanced</h1>
	<b>@-mention your contacts in Thunderbird.</b>
	<br>
	<br>
</div>

Whorl Enhanced is a fork of [Whorl](https://github.com/dend/whorl) by
[Den Delimarsky](https://den.dev), maintained by Michal Růžička. It is
installed under its own add-on ID (`whorl-enhanced@ruzicka.mich`), so it can
sit next to the original in the same Thunderbird profile; disable one of them,
or both will react to the trigger character.

## Features

- Type `@` in the message body to get a list of matching contacts.
- Contacts come from your address books, the message's current recipients, the [CardBook](https://addons.thunderbird.net/thunderbird/addon/cardbook/) add-on when it is installed, and a list of custom contacts you keep in the settings.
- Every address of a contact is offered, not only the first two, and the search ignores case and diacritics: `@ruz` finds Růžička. Several words narrow the search down (`@jan nov`).
- A blocklist keeps contacts out of the suggestions.
- The trigger character can be changed from `@` to something else.
- Every action has a shortcut, shown at the bottom of the suggestion list: Enter mentions the contact and adds it to the default field (To, unless the settings say otherwise), Shift+Enter to the other of To and Cc, Ctrl+Enter only mentions it, and Ctrl+Shift+Enter adds it to Bcc. On macOS, Command takes the place of Ctrl. While Ctrl or Shift is held, the actions they lead to are highlighted, the held keys in bold.
- Add Alt to the To, Cc or Bcc shortcut to add the contact to that field without the mention: the typed `@query` goes away, so you can add a recipient without leaving the message body. Holding Alt shows this in the list.
- A contact who is already a recipient moves to the field you chose.
- The dropdown and the settings page follow Thunderbird's light or dark theme.
- Arrow keys move through the list, Enter picks a contact (with the modifiers above), and Escape closes the list. Tab moves to the actions at the bottom of the list: the arrow keys choose one, Enter does it (Alt+Enter without the mention), and Tab (or Shift+Tab) goes back to the contacts. Clicking a contact or an action works too, with the same modifiers.

## Requirements

- Thunderbird 128 or later (tested with 153 ESR)
- HTML compose mode (mentions don't work when composing in plain text)

## Installation

### From a release

1. Download `whorl-enhanced.vX.Y.Z.xpi` and its signature
   `whorl-enhanced.vX.Y.Z.xpi.asc` from the GitHub Releases page, and
   [verify](#verifying-releases) the signature.
2. In Thunderbird, open Add-ons and Themes from the Tools menu.
3. Click the gear icon and choose Install Add-on From File.
4. Select the `.xpi` file.

The add-on is not on addons.thunderbird.net. Thunderbird does not require
add-ons to be signed by Mozilla, so it installs the XPI as it is, and keeps it
across restarts. An XPI you [build](#building) yourself installs the same way.

### Verifying Releases

Each release XPI comes with a detached GPG signature. Before installing,
check that the file has not been tampered with:

```
gpg --keyserver keys.openpgp.org --recv-keys 489C5EC80FD62BE89E59B4F719C13E8CE0F5DB61
gpg --verify whorl-enhanced.vX.Y.Z.xpi.asc whorl-enhanced.vX.Y.Z.xpi
```

GPG should report `Good signature from "Michal Růžička <ruzicka.mich@gmail.com>"`.
The full fingerprint of the signing key is `489C 5EC8 0FD6 2BE8 9E59  B4F7 19C1 3E8C E0F5 DB61`.

#### Reproducible Builds

The XPI is built reproducibly, so you need not trust the signature alone: run
`./pack-release` on the tagged commit (Python 3 is all it needs) and compare
the SHA-256 it prints with that of the released XPI, or with the hash printed
by the GitHub Actions build of that commit. The same source gives the same
bytes on Linux, macOS and Windows; [Reproducible
Builds](CONTRIBUTING.md#reproducible-builds) explains how.

### From source

1. Clone this repository.
2. In Thunderbird, open Add-ons and Themes from the Tools menu.
3. Click the gear icon and choose Debug Add-ons.
4. Click Load Temporary Add-on and select `src/manifest.json`.

## Usage

1. Start a new message or a reply.
2. In the body, type `@` and the start of a name or email address.
3. Choose a contact with the arrow keys and press Enter, or click it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dropdown-dark.png">
  <img src="docs/dropdown.png" alt="The suggestion list for @nov: four contacts, below them the actions To, Cc, Mention only and Bcc with their shortcuts" width="560">
</picture>

The bottom of the list shows what each shortcut does: Enter mentions the
contact and adds it to To (or to the field chosen in the settings),
Shift+Enter to Cc, Ctrl+Enter only mentions it, and Ctrl+Shift+Enter adds it
to Bcc. On macOS, Command takes the place of Ctrl. While you hold Ctrl or
Shift, the actions they lead to light up, with the held keys in bold, so you
see what Enter will do before you press it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dropdown-ctrl-dark.png">
  <img src="docs/dropdown-ctrl.png" alt="The same list with Ctrl held: Mention only and Bcc are highlighted, Ctrl in bold in their shortcuts" width="360">
</picture>

Hold Alt, and the same shortcuts add the contact to To, Cc or Bcc without the
mention: the typed `@nov` disappears, and the list says so.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dropdown-alt-dark.png">
  <img src="docs/dropdown-alt.png" alt="The same list with Alt held: Add to recipients, no mention; Mention only is greyed out" width="360">
</picture>

Rather not hold three keys at once? Press Tab to move to the actions, choose
one with the arrow keys and press Enter (Alt+Enter: without the mention).
Tab again goes back to the contacts; Shift+Tab works both ways too.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dropdown-actions-dark.png">
  <img src="docs/dropdown-actions.png" alt="The second contact selected and the Cc action chosen with the keyboard" width="360">
</picture>

The mention links to the person's email address, and they're added to the
chosen field, or moved there if they are in another one. If the message goes
out as plain text, the mention is just `@Name`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/mention-in-cc-dark.png">
  <img src="docs/mention-in-cc.png" alt="The message after picking Ivan Novotný for Cc: he is in the Cc field and mentioned in the text" width="560">
</picture>

Backspace right after a mention removes the last word of the name first ("@John Smith" becomes "@John"), then the whole mention.

## Settings

To open the settings, find Whorl Enhanced in Add-ons and Themes and click Options, or right-click it and choose Options.

<img src="docs/settings.png" alt="The Behavior and Contact Sources sections of the settings" width="600">

- Trigger character (default `@`)
- Maximum number of contacts in the list (default 10)
- What Enter does: add mentioned contacts to To or Cc, or only mention them
- Which sources to search: address books, current recipients, CardBook, custom contacts
- Custom contacts (name and email)
- Blocklist entries, matched against names and email addresses

## Files

- `src/` is the extension itself. `contacts.js` parses vCards and recipients and matches contacts against the query, `background.js` searches contacts and handles recipients, `compose-script.js` runs the dropdown and inserts mentions, `compose-styles.css` styles mentions, and `options.html`, `options.js` and `options.css` are the settings page.
- `pack-release` (Linux, macOS, WSL) and `pack-release.cmd` (Windows) build the XPI with `pack-release.py`.
- `src/icon.svg` is the add-on's icon, used at every size; it is the source, edit it directly.
- `tests/` has the unit tests.
- `docs/` has the screenshots in this README, taken in Thunderbird 153 with made-up contacts, in the light and the dark theme.
- `dist/` is where built XPI files go.

## Permissions

- `compose`: read and change the recipients of the message you're writing, and prepare it for sending
- `addressBooks`: search your address books
- `scripting`: add the autocomplete to compose windows
- `storage`: save your settings

## CardBook

CardBook keeps its contacts in its own storage, which Thunderbird's address book
API does not see. Whorl Enhanced asks CardBook directly instead, through the
search CardBook offers other add-ons (`simpleMailRedirection.contacts`). This
needs no extra permission and does nothing when CardBook is not installed.
CardBook is only asked once something has been typed after the trigger
character, so a bare `@` lists recipients, address book and custom contacts.

## Building

```bash
./pack-release          # Linux / WSL / macOS
pack-release.cmd        # Windows
```

The XPI goes in `dist/`, and its SHA-256 is printed. It needs nothing but
Python 3, and the build is reproducible: the same commit gives the same bytes
on every platform. See [Packaging](CONTRIBUTING.md#packaging) for how.

## Testing

The unit tests cover the helpers in `src/contacts.js` and, against a minimal
fake of the Thunderbird API (`tests/fake-browser.js`), the contact search and
recipient handling in `src/background.js`. They run on Node.js 26 with no other
dependencies:

```bash
node --test "tests/*.test.js"
```

## Releasing

CI builds the XPI on Linux and Windows on every push and checks that the two
are identical, but it publishes nothing. Releases are built locally, checked
against the CI build, signed with GPG and uploaded by hand: see [Release
Process](CONTRIBUTING.md#release-process).

## Authors

- Michal Růžička <ruzicka.mich@gmail.com>: Whorl Enhanced
- [Den Delimarsky](https://den.dev): the original [Whorl](https://github.com/dend/whorl),
  forked at commit `13bc984` (release 1.0.11)

## License

MIT, see [LICENSE](LICENSE). The upstream project is published under the MIT
license as well.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
