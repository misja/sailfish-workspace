# SDK setup

Install the SDK with the
[official guide](https://docs.sailfishos.org/Tools/Sailfish_SDK/Installation/);
on Linux its build engine runs in Docker. How to build is in
[Building packages](https://docs.sailfishos.org/Tools/Sailfish_SDK/Building_packages/).
This page adds what the projects here have run into, with SDK 3.14.2 and
Sailfish OS 5.2.0.23 (2026-12-25).

## Building

```
sfdk tools target list
sfdk -c target=SailfishOS-5.2.0.23-aarch64 build
sfdk check RPMS/<package>.rpm
```

- Name the target in the command or in the project's own configuration, so a
  build does not depend on what was selected before. Build `aarch64` and
  `armv7hl` for phones; `i486` is for the emulator.
- `sfdk check` runs the Harbour validator. Run it on every release package.
- `-c no-fix-version` uses the version in the spec file. Otherwise `sfdk` can
  take it from the latest git tag.
- `sfdk build-shell` needs a build tree: run `sfdk build` or `sfdk build-init`
  first.
- Use one checkout per architecture to build them at the same time.

## Updating

- An update can remove the targets of the previous Sailfish OS version; going
  from SDK 3.13.5 to 3.14.2 removed 5.1.0.11. Keep a copy or snapshot of the
  SDK if an older target is still needed.
- The update also replaced the SSH key that the SDK uses for devices: add
  the new key on the device.
- After an update, build the project and run its tests before changing its
  [release target](release-targets.md).

## SDK inside an LXD container

This is optional. Docker inside an unprivileged container cannot create the
device nodes in the SDK's archives.
[sdk-docker-wrapper.py](../../infrastructure/sdk/sdk-docker-wrapper.py) leaves
them out. Place it as `docker`, before the real one in `PATH`, when installing or
updating the SDK. It checks the hashes of the SDK's archives and stops on an SDK
version it does not know; check the new archives before changing the hashes.
