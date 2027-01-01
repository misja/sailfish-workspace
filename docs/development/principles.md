# Engineering principles baseline

Version: 1.12.1 (2027-01-02). Adopted 2026-10-10 from the accepted Phase A constitution proposal; git has the history. This is a shared baseline, not a generated Spec Kit constitution.

1. **Evidence before assertion.** Separate supplied observations, dated external facts, recommendations and unknowns. Pin build inputs; maintain source/patch/license provenance. Absence of search results is not proof of absence.
2. **System coexistence.** Community packages must not replace Jolla components. Private runtime isolation covers loader paths, binaries/helpers, RPM resolution, configuration, IPC and upgrade/removal. Demonstrate it through independent evidence.
3. **No real secrets in engineering systems.** Agent, CI and test artifacts use synthetic keys/stores and published test vectors only. Never inspect or log real private keys, passwords, OTP URIs/seeds or recovery material.
4. **Native, bounded secret handling.** Prefer supported APIs and maintained crypto implementations. Validate paths/input, avoid secret argv/env and persistent plaintext, control cache/clipboard/lifecycle exposure. Document limits rather than claim absolute protection.
5. **Independent release verification.** Builders self-test; an independent reviewer checks crypto behavior, packaging isolation and release-critical exposure. Unresolved failures are explicit blockers; no self-approved security/release sign-off.
6. **Reproducible and maintainable inputs.** Sources, targets and patches are reviewable/pinned. Compare clean builds before claiming byte reproducibility. Security dependency changes require analysis and regression evidence.
7. **Clear ownership, minimal process.** One accountable task owner; role activation must add value. One blocker clarification round-trip, then decision-owner escalation. Concise artifact handoffs; one shared spec/plan/task set.
8. **Sparse firm human gates.** Follow the approved scope; do reversible routine work autonomously. Architecture bootstrap, exceptional security/system/destructive changes, device changes and external publication require explicit scoped authorization.
9. **Independent projects.** Apps/packages own their histories, tests and releases. Shared infrastructure serves unrelated Sailfish projects; create common runtime/UI libraries only after demonstrated reuse.

## Platform conventions

Use existing Sailfish, RPM and upstream lifecycle facilities before adding
project-specific mechanisms. Normal users must not inspect or kill processes to
install, update or remove packages. Check the actual target versions and macro
implementations: a familiar macro name is not proof it performs the required
action. Any departure from maintained platform/upstream practice needs a concrete
justification and maintainer agreement before implementation.

Research comes before a new constraint or mechanism; see
[Research before proposing new mechanisms](agent-governance.md#research-before-proposing-new-mechanisms).

## Platform mechanisms in code

Code is written to be reviewed, maintained and learned from by people. Use the
platform's own mechanisms instead of tricks or home-made replacements.

- **Look first:** before writing a component, model, loader or workaround,
  check the target SDK for the standard one and cite where it was found. The
  `qmldir` of `Sailfish.Silica` and the Qt headers of the target version are
  the evidence; the documentation alone is not.
- **Prefer the standard mechanism:**
  - Silica components (for example `ExpandingSection`) over look-alikes;
  - Qt model classes (for example `QSortFilterProxyModel`) over hidden or
    zero-height rows;
  - properties with NOTIFY signals over binding tricks or counters that force
    re-evaluation;
  - explicit parameters over behaviour derived from string contents;
  - reacting to the actual change (a height, a signal) over timers that guess
    when layout is done.
- **Known patterns first:** besides the platform's mechanisms, use the
  established design patterns and standard solutions of software
  engineering where they fit (Swell #96, 2026-11-30: a queue model that
  compared the player's status id with the queue's own id needed guard
  after guard; edge-triggered change detection and a version check at the
  data source, as in optimistic concurrency, made them unnecessary). A
  familiar name is not evidence of behaviour. A design that keeps needing
  guards and special cases is a sign the model is wrong; look for the
  pattern before adding guards.
- **No standard mechanism?** State the gap and ask the maintainer before
  building an own solution.
- **Name what remains:** list any remaining own solutions in the pull request,
  unprompted, with the reason.
- **Reviews check this:** independent reviewers name tricks and own solutions
  explicitly. Replacing them later costs more than avoiding them.

## Library and app

An app that talks to a device or service keeps the protocol in a library and
the app's choices in the app (Swell #88, 2026-11-28: a library that offered
only the actions the app used then hid the player's Delete and Shuffle, and
moving them out later costs more than keeping them out).

- **The library passes on what the device or service sends:** every item,
  action and value, not only the ones the app uses today.
- **The app decides** what it offers, with which text, and what follows (a
  notice, a remorse, a reload), in its own model subclasses or in QML. Ask:
  does the device send this, or does the app decide it?
- **An app choice that stays in the library** because moving it would need
  code of our own is an option the app sets (a property with a NOTIFY
  signal), named as such.
- **Moves between the layers** use the platform's model/view mechanisms
  (`data()` and `roleNames()` in a subclass, a proxy model where rows are
  filtered); see "Platform mechanisms in code".
- **Layering is the maintainer's decision.** A change that moves a
  responsibility between library and app states the options and their cost
  before it is built.

## Measured behaviour

A test double built from expectations passes while the real device does
something else (Swell spec 006, 2026-11-25: an installed update stayed on
offer). Assumptions are not evidence (principle 1).

- **Measure first:** before a test double, demo or fixture models a device
  or service, measure that behaviour on the real one where it can be
  repeated. Read-only measurements come first; changes to the device need
  the maintainer's approval (principle 8). Record it in the spec's evidence
  with the date, model and version; the raw log stays local. The double
  cites the measurement. What can only be seen once is marked invented until
  the event has been watched (below).
- **Measured is the default:** a double behaves as measured, including
  delays, silences and requests that get no answer. Friendlier behaviour
  (instant, complete answers) is an option for speed, never the default.
- **Name what is invented:** behaviour that was not measured carries a
  comment calling it invented, in the double, and an open-risk entry in the
  spec, until a measurement replaces it. When a measurement contradicts a
  double, correct every double, demo and fixture that shares the
  assumption.
- **Others' observations are sources, not measurements:** another project's
  findings, often on another model, inform the spec. They become test
  behaviour only once checked on the device in use, or are marked invented.
- **End states are acceptance criteria:** for a feature with states (an
  update, a sync, a connection), the spec has a table of every state,
  including after it finished, failed or was done elsewhere: what the user
  sees and which actions are possible. A value read from a device holds
  only while what it depends on holds; the spec says when it lapses.
- **Watch a one-time event whole:** when a device action cannot be repeated
  (a firmware update, a migration), record both the device's answers and the
  app's state, through to the state after the end.
- **Say what was checked against what:** a result names what ran against the
  real device and what only against a double. A test added for a fault is
  seen to fail before the fix.
- **Reviews ask:** which behaviour of a double is measured and which assumed,
  and which state each end leaves.

## Checks that answer a question

A check is worth its time when its result can change what we do next.

- **Reach the change:** read whether the test runs the changed code before
  starting it. On 2026-12-25 a flaky test was repeated for a fix it hardly
  touched; reading the code would have shown that.
- **Small while building, full at the end:** run the suites the change touches,
  on the fastest target. Run the full set, scaled to the change, when the
  review findings are in. After that, repeat what a change can affect, and all
  of it when shared code changes.
- **Scripts over rules:** what a script can check, such as line length or a
  missing translation, goes into a test or a check before the push.
- **Repeat for a reason:** an intermittent fault is compared with the same
  setup and number of runs before and after the change. More runs do not make
  another test's result stronger.
- **Show that zero means zero:** a search, a counter or a sanitizer that
  reports nothing may be looking in the wrong place (2026-12-25: the reports
  were in another log file). Let it find a known case first.
- **A review finding is a lead:** measure it, or show it in the source,
  before it is fixed, published or passed on.
- **C and C++:** run the tests with AddressSanitizer, LeakSanitizer and
  UndefinedBehaviorSanitizer, and ThreadSanitizer where the platform has it.
  Attribute every report: our change, code that was there, or a library. Name
  what was not measured. A separate agent reviews the whole diff for style,
  resource and thread safety, and undefined behaviour.
- **Target versions only:** support for an older version is a decision, not a
  precaution. Conditional code and skipped tests for it hide what is tested.
  Package version requirements and upstream's own conditions stay.

## Pull requests

A pull request costs the reviewer more than the author, most of all upstream.

- **Agreed first:** the maintainer reads the diff and the text before the pull
  request is opened or changed. Approval of one step is not approval of the
  next.
- **Independent:** open pull requests merge cleanly in any order and each
  passes its tests alone. A small fix that several need goes into each of them
  with the same lines. Check the overlap with `git merge-tree`.
- **Few:** a correction goes into the open pull request it concerns. A new one
  has a purpose of its own. Upstream, plan the number, size and order around
  the reviewer's time.
- **Short:** the problem, the fix, how it was tested and what remains. One
  figure that carries the argument, no tables of measurements.

## Personal information

Repositories and everything published from them are public. The local
machine is not. This boundary is firm: local facts stay local.

- **What is public:** anything that leaves the machine. That covers:
  - git objects: commits, tags, branch names and tag annotations;
  - everything on GitHub: issues, pull requests, comments, reviews,
    releases and their assets, and the project board;
  - built packages and their metadata;
  - OBS and Chum;
  - any shared artifact or link.
- **Roles, not people:** project artifacts name roles: "the maintainer", "a
  contributor", "a reviewer". Decisions and quotes are attributed to "the
  maintainer", with a date. No possessives or personal descriptions: write
  "the test player", not "the maintainer's player", and use no gendered
  pronouns.
- **No third parties from our own process:** what we write ourselves never
  names or identifies other people: helpers, account holders, household
  members, other users. Use their role, for example "an OBS account". The
  only names that appear are the ones in information that comes from
  outside and is reproduced as it is: a licence or copyright notice, or a
  cited upstream source (`owner/repo@commit`). Upstream projects,
  organisations and trademarks (for example Jolla, Lenbrook, BluOS) may be
  named.
- **No local values:** never record a value observed on the maintainer's
  network or devices. That covers:
  - IP and MAC addresses;
  - host, container-instance and share names;
  - player and room names, and Wi-Fi names;
  - account names on devices, and serial numbers;
  - e-mail addresses.

  Examples use reserved values: IPv4 from `192.0.2.0/24` (RFC 5737), MACs
  such as `02:00:00:00:00:0A`, `example.invalid`. Otherwise use placeholders
  such as `<player>`, `<phone>` or `<host>`.

  These may be named, as reproducibility evidence: device models, OS and
  firmware versions, and the SDK's own default users and paths (for example
  `/home/ubuntu/...` in the SDK container). Aggregate counts are allowed;
  titles from a library are not.

  The real values and the session handoff live in files outside every
  repository on the maintainer's machine. Agents read it when they need it, and never quote it
  into project artifacts or commit messages.
- **Screenshots, logs and fixtures:** screenshots, logs and evidence are
  published only after they have been checked for these details. Raw logs
  stay local. Fixtures are synthetic or scrubbed captures.
- **Required identity stays, and only there:**
  - copyright and licence notices (LICENSE, LICENSING.md, THIRD_PARTY.md,
    file headers);
  - packaging metadata (`DeveloperName`, the changelog author);
  - git author and committer identity;
  - the account name in repository URLs, and in identifiers derived from it
    (`io.github.<account>`).

  Prose elsewhere (README, CONTRIBUTING, specs, code comments) uses
  "the maintainer". The git author e-mail is the maintainer's choice; agents
  do not change it or copy it into files.
- **Check before publishing:** check for names and local values before
  every push, pull request, issue or release. If one was published anyway,
  remove it from current files and texts at once, and report it to the
  maintainer. Only the maintainer decides whether history is rewritten.

## Writing

Text is written for its reader. AI tools produce recognisable patterns ("AI
tells"), which make text longer and vaguer. Fix the cause, usually an unclear
purpose or missing facts; a text free of the patterns can still say nothing.
The test for every sentence: would the reader miss it?

- **Leave out what the reader already knows:** what the title, the purpose
  or the platform makes clear. For example, a "Requirements" list saying that
  a controller for network players needs a phone and a player, a note that a
  network app uses the network, or that permissions can be declined. Do not
  open by restating the title or heading, and do not close by summarising
  what was just said.
- **Say what is:** no intentions or pre-announcements ("not in a store yet",
  "coming soon"; outside release notes also "new", "now", "currently"), no
  praise of the work itself ("powerful", "seamless", "robust"), no inflated
  significance ("a pivotal step"). Write "is", not "serves as". Avoid "not
  just X, but Y", closing "-ing" clauses that add weight ("…, ensuring a
  smooth experience"), stock words where a plain one exists (delve, leverage,
  showcase, utilize), reassurance ("simply", "easy") and filler ("it is worth
  noting"). A list has as many items as there are things to say.
- **No hand-maintained detail in user-facing text:** no version numbers, test
  notes ("tested on 5.2") or third-party names unless the reader needs them.
  Release notes and changelogs are versioned by nature; generated versions
  and required notices are not stale detail. A limitation the reader must
  know, with its reason, is a warning, not a test note: "the armv7hl build
  is untested".
- **Keep the audiences apart:** text for users (README of an app, About
  pages, release notes, store or Chum descriptions) says what the software
  does for them, and nothing about how we work. Developer-facing text
  (CONTRIBUTING, the workspace README, specs and the handoff) may describe
  process, and may be dense. Disclosures that the platform or the law
  requires (licence, trademark, Chum's AIRating and AINote) say what they
  must, in one line.
- **Formatting serves reading:** headings in sentence case and never over a
  single sentence; lists only for things a reader scans; no bold for
  emphasis in running prose, and no decorative emoji. UI text follows the
  platform: short labels, no ellipsis in menu items or buttons, and status
  texts that say what is happening. A dialog or notice is one short,
  businesslike sentence with what the user needs, like Jolla's own text for
  the same case. What we measured, such as a duration, goes in the spec's
  evidence. Each project keeps its own word choices
  in its CONTRIBUTING.
- **No chat residue:** commit messages, pull requests and handoffs give the
  change and its reason. No "Here is…" or "I hope this helps", no running
  commentary, and no claims of compliance ("follows best practices") in place
  of the check that was run.
- **Reviews check user-facing text** for these patterns and for the audience
  boundary. Formal or plain prose is not a tell; judge what the reader gets,
  not pattern counts. A descriptive catalogue is Wikipedia's "Signs of AI
  writing" (https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing,
  read 2026-11-09).

## Sailfish app conventions

For native apps, follow the platform's published practice rather than project
habits. Read the upstream page for each topic instead of copying it here; the
points below are the ones checked against SDK 3.13.5 / Sailfish OS 5.1 on
2026-11-06.

- **Code style:** [Sailfish OS Coding Conventions](https://docs.sailfishos.org/Develop/Apps/Coding_Conventions/).
  - QML: order the id, properties, signals, then bindings/functions/handlers,
    then children; put braces on one-line conditionals; omit redundant default
    values and unused ids; group properties (`anchors {}`); prefix private API
    with `_`.
  - C++: Qt5 connect syntax, ranged-for, CamelCase namespaces, Qt coding
    style; the app stub is named after the app, not `main.cpp`.
  - Tests: prefer compare over verify, and signal spies over fixed waits.
- **Navigation and components:** Silica pages, page stack, attached pages and
  pulley menus as in the [navigation guideline](https://sailfishos.org/design/navigation)
  ("below five" pulley options). Pages default to portrait: set
  `allowedOrientations` on each page that should rotate.
- **Agree the UI before building it:** before writing screens, agree the
  whole-app structure and navigation with the maintainer using mockups,
  covering later features as well as the current one. Record the agreed
  structure in the feature spec. A changed structure is a scope change.
- **Compare before designing:** the design of a screen names the page of
  Jolla's apps and the pages of the app itself that do the same, shows
  screenshots of them, and lists each difference with its reason (Swell,
  2027-01-01: new settings pages lacked the mini player, one page asked to
  accept where the others changed at once, and a settings row did not look
  like one. Each was found on the phone; a comparison shows them in the
  design). Without such a page, the design says where was looked. What holds
  for every screen of an app is a short list in its CONTRIBUTING.
- **Design for a slow answer:** the design says what the user sees and can do
  while a request runs, after it fails, when no answer comes and when the
  value is changed elsewhere (Swell, 2027-01-01: controls were disabled until
  the player answered, and a reset did not show on the open page). Tests
  cover these with a double that answers late.
- **UI quality:** use the [UI Definition of Done](https://docs.sailfishos.org/Develop/Apps/UI/Definition_of_Done/)
  as the checklist and the [Silica common pitfalls](https://sailfishos.org/develop/docs/silica/sailfish-application-pitfalls.html)
  as rules.
  - Fonts, colours, margins and item sizes come from `Theme`: text margins
    `Theme.horizontalPageMargin`, touch targets at least `Theme.itemSizeSmall`.
  - Interactive items use the primary colour and turn highlight when pressed;
    static labels and headers use the highlight colour.
  - Images sit flush with the page edges.
  - Every view that can overflow has a scroll decorator.
  - Use gestures and pulley menus instead of toolbars or back/home buttons,
    with no more than four pulley items, hidden when all are disabled.
  - Dialogs accept and cancel through `DialogHeader`. Text fields have a
    `label` and `placeholderText`, and an EnterKey that is enabled only for
    valid input.
  - The cover summarises state and offers shortcuts for common actions.
  - No empty or unfinished states. The user can recover from errors such as no
    network.
  - Transitions are smooth, and memory use is reasonable (measure on a device).
  - Develop and check on a real device.
- **Sailfish UI check in reviews:** no separate UX role. The existing
  separate reviews also check UI against the Sailfish guidelines and Silica
  components above.
  - **Design review:** the agreed mockups.
  - **Result review:** the built pages.
  - **What is checked:** navigation and attached pages; pulley, context-menu
    and remorse use; empty, error and offline states; landscape; Theme sizes
    and colours; and reuse of Silica components rather than own replacements.
  - **Generic web UI/UX checklists and skills** do not know these conventions
    and are not a substitute.
  - **The maintainer's device check** remains the final UI judgement.
- **App icons:** follow the [app icon guidance](app-icons.md): an official
  base shape from the Sailfish icon template, one clear metaphor, and an
  editable SVG as the single source from which the PNGs are rendered. The
  maintainer chooses the design and checks it in the launcher on a device.
- **Localisation:** use libsailfishapp's `sailfishapp_i18n` (`lupdate
  -noobsolete`, `lrelease -nounfinished`, catalogues in
  `/usr/share/<app>/translations`, loaded for the system locale at start). Do not
  build an own translation loader. English is the source. libsailfishapp
  loads only the system locale's catalogue and has no English fallback
  (sailfishapp_priv.cpp, checked 2026-11-08); apps do not add one.
  `qsTr` is the SDK template default; `qsTrId` with `//%`/`//:`
  (`sailfishapp_i18n_idbased`) is what Jolla's own apps use. Choose per app and
  record the choice. The community [L10n process](https://docs.sailfishos.org/Develop/L10n/)
  (Pootle) covers platform strings, not third-party apps.
- **Packaging:** start from the SDK's own app template. Run the SDK's Harbour
  validator (`sfdk check -s harbour`) on every release RPM. It rejects files
  outside `/usr/share/<app>` and the desktop/icon paths (including `%license`),
  so tests and fixtures are never packaged.

