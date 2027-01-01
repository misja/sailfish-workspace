# Sailfish UI

What the projects here add to Jolla's own guides. The rules every app follows
are in [Sailfish app conventions](principles.md#sailfish-app-conventions).

| Read | For |
| --- | --- |
| [Navigation](https://sailfishos.org/design/navigation/) | Page hierarchy, gestures, pulley menus, dialogs |
| [UI and gestures](https://docs.sailfishos.org/Develop/Apps/UI/) | Page actions and item actions |
| [Definition of Done](https://docs.sailfishos.org/Develop/Apps/UI/Definition_of_Done/) | The checklist before a release |
| [Common pitfalls](https://sailfishos.org/develop/docs/silica/sailfish-application-pitfalls.html/) | Covers, colours, touch targets, text fields |
| [Scalable layouts](https://sailfishos.org/develop/docs/silica/sailfish-application-scalability.html/) | Theme sizes and different displays |
| [ContextMenu](https://sailfishos.org/develop/docs/silica/qml-sailfishsilica-sailfish-silica-contextmenu.html/), [Dialog](https://sailfishos.org/develop/docs/silica/qml-sailfishsilica-sailfish-silica-dialog.html/) | Component reference |

The documentation can be behind the component. The QML files in the SDK target,
under `usr/lib64/qt5/qml/Sailfish/Silica`, show what the version in use does.
Sailfish OS 5.2.0.23 has Silica 1.2.157.

## Pages and actions

- Let PageStack handle back and forward. No second back button and no edge
  swipes of your own.
- A normal tap on a ListItem does its main action; secondary actions are in its
  `menu`, opened by holding. Let the menu set its own height and animation.
- Save a Dialog's input only when it is accepted. Use `canAccept` for what is
  really required.
- An attached page fits content that belongs beside the page. It is not a
  second menu.
- Use `Theme.dp()` for a size that Theme does not have.

## State

- A page keeps its own folder, search text and selection. Going back shows them
  as they were.
- Design the idle, busy, empty, error, retry and cancelled states. Cancel does
  what the service behind it really does.
- Requests do not block the page. An answer can arrive after the page is gone.
- A setting that can be set again shows the choice at once and stays usable. It
  returns to the real value when the request fails. An action that runs once,
  such as an update, is disabled while it runs.
- An action that is only reachable by holding or revealing has a visible label
  or hint somewhere.

## Sensitive content

- Decide per feature when a secret is shown and when it is cleared, and tie the
  action to the item it was asked for.
- Use the platform's authentication. A text does not promise protection that
  the service behind it does not give.
- A preview with invented data says so, and does not claim that something was
  copied, saved or unlocked.

## Checking

A test without a display shows that QML loads and that handlers work. Swipes,
holds, the keyboard, animations and appearance are checked in the emulator or on
a phone, with long texts and in both orientations. See [Testing](testing.md).
