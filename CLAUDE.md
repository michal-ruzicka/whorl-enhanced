# Whorl Enhanced

Thunderbird MailExtension (Manifest V3, Thunderbird 128+), a fork of
https://github.com/dend/whorl (forked at upstream commit 13bc984, 1.0.11).

## Commands

- Unit tests: `node --test "tests/*.test.js"` (Node 26; no npm dependencies).
- Syntax check: `for f in src/*.js; do node --check "$f"; done`.
- Build: `./pack-release` (Windows: `pack-release.cmd`) runs
  `pack-release.py` (stdlib only) and writes `dist/whorl-enhanced.vX.Y.Z.xpi`
  (or `...vX.Y.Z-devel.xpi` for manifest version `X.Y.Z-devel`, as tc-*
  keep `-devel` in pluginst.inf; CHANGELOG.md must then have `## [Unreleased]`,
  and a release `X.Y.Z` must have a dated heading - pack-release checks both).
  The release date cannot live in the manifest: Gecko (TB 153) warns about
  `version_name` and any custom key. CHANGELOG headings follow the
  tc-* projects: `## [vX.Y.Z] – YYYY-MM-DD` (en dash, ISO date) plus link
  references at the end. Byte-identical on every platform: entries STORED (no
  deflate - zlib vs zlib-ng), times = CHANGELOG release date, explicit sorted
  `FILES` list that must match `src/` exactly, LF checkout pinned by
  `.gitattributes`. A new file in `src/` must be added to `FILES`.

## Layout and constraints

- `src/contacts.js` holds pure helpers and exports nothing but the global
  `WhorlContacts`; it must not touch `browser.*`, so tests can load it with
  `tests/load.js`. The background page loads it before `background.js`
  (order in `manifest.json` matters).
- `tests/fake-browser.js` fakes only the parts of `browser.*` that
  `background.js` uses; extend it when the background script starts using
  another API. Values coming out of its vm context must go through `plain()`
  before `assert.deepStrictEqual`, which compares prototypes across realms.
- Local address books are read whole (`addressBooks.list()` +
  `contacts.list(id)`) and searched by Whorl itself, because Thunderbird's
  search covers only the first two addresses and is diacritics-sensitive.
  `contacts.query()` without a `searchString` returns nothing (checked in
  Thunderbird 153). Remote (LDAP) books can only be searched, never listed.
- CardBook contacts are not in Thunderbird's address books. They come from
  `runtime.sendMessage("cardbook@vigneau.philippe", {query:
  "simpleMailRedirection.contacts", search})`, an undocumented API that
  CardBook keeps for another add-on (see `background.js` in CardBook's XPI,
  `externalListener`). Its card shape is foreign data: validate every field.
- The compose window gets `contacts.js` too (`scripting.compose` registers
  it before `compose-script.js`), for the pick shortcuts (`pickFor()`).
- In the compose window Ctrl+Enter sends the message and Ctrl+Shift+Enter
  sends it later (`key_send`, `key_sendLater`): while the dropdown is open,
  the keydown handler must `preventDefault()` and `stopPropagation()` every
  Enter, or picking a contact sends the message. Checked in Thunderbird 153
  with trusted key events (Marionette `PerformActions`, after
  `SwitchToWindow` to the compose window - keys go to Marionette's current
  window, not the focused one).
- Contact lookups are asynchronous (CardBook and big books are slow), one per
  keystroke: `compose-script.js` numbers them (`lookupId`) and drops stale
  answers, and holds a Ctrl+Enter that comes before the list first opens.
  The e2e harness slows lookups by replacing `getContactsForCompose` on the
  background page (needs `extensions.webextensions.remote=false`).
- The add-on ID `whorl-enhanced@ruzicka.mich` must never change: Thunderbird
  keys the installed add-on and its stored settings by it.
- Thunderbird does not require signed add-ons; the XPI is installed with
  "Install Add-on From File". Releases are GPG-signed locally (detached
  `.asc`, the maintainer's key) and uploaded by hand; CI (`build.yml`) only
  tests, packs on Linux and Windows and compares the hashes - it must stay
  read-only and never publish. Release steps: CONTRIBUTING.md, "Release
  Process".
