# Whorl Enhanced

Thunderbird MailExtension (Manifest V3, Thunderbird 128+), a fork of
https://github.com/dend/whorl (forked at upstream commit 13bc984, 1.0.11).

## Commands

- Unit tests: `node --test "tests/*.test.js"` (Node 26; no npm dependencies).
- Syntax check: `for f in src/*.js; do node --check "$f"; done`.
- Build: `./scripts/package.sh` packs every file under `src/` into
  `dist/whorl-enhanced-<version>.xpi`, reproducibly (fixed order, permissions
  and timestamps from the last commit).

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
- The add-on ID `whorl-enhanced@ruzicka.mich` must never change: Thunderbird
  keys the installed add-on and its stored settings by it.
- Thunderbird does not require signed add-ons; the XPI is installed with
  "Install Add-on From File".
