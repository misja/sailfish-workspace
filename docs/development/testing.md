# Testing an app

Three places, each for what the previous one cannot show:

| Where | Shows | Does not show |
| --- | --- | --- |
| Test suites in the SDK target | Logic, models, whether the QML loads with the target's Silica | Rendering, gestures, services of the phone |
| Sailfish OS emulator | Pages, dialogs, system services, installation | Behaviour and speed of real hardware |
| Phone | What the user gets | |

The rules for what to test and when to stop are in
[Checks that answer a question](principles.md#checks-that-answer-a-question).

## Suites in the SDK

Build the app first, then the tests:

```
sfdk build-shell sh -c "mkdir -p build/tests && cd build/tests && qmake ../../tests/tests.pro && make"
```

`make check` runs the suites one after the other. For `aarch64` and `armv7hl`
they run under emulation, and tests that wait for timers add up.
[run-qttests.sh](../../tools/run-qttests.sh) runs every test function in its
own process, four at a time:

```
sfdk build-shell sh /path/to/run-qttests.sh build/tests 4 qmlruntime
```

- The suites named at the end run whole. That is for suites whose test
  functions build on each other, such as `qmlruntime` in Swell: two of its
  functions fail when they run alone.
- Each suite needs its own ports and temporary directory: let a fake server
  listen on port 0 and use `QTemporaryDir`.
- Tests with short time limits can fail when more run at once than there are
  processor cores.
- The build engine has no display. A suite with QML sets
  `QT_QPA_PLATFORM=minimal` when it is empty; with `offscreen` Swell's
  QML suite aborts on 5.2.0.23.
- Compare the number of tests with the previous run. A suite that did
  not start also has no failures.
- C++ is tested with sanitizers too. In the emulator, `libasan` and `libubsan`
  can be installed with `pkcon`; in the `aarch64` target UndefinedBehaviorSanitizer
  works under emulation.

## Emulator

The SDK installs the emulator for VirtualBox; `sfdk emulator` starts it and
`sfdk deploy` installs packages on it. Its disk image also runs in QEMU, which
helps on a machine without VirtualBox or a display:

- Convert the image with `qemu-img convert -O qcow2`. Keep it unchanged and
  work in an overlay (`qemu-img create -f qcow2 -b stock.qcow2 -F qcow2
  run.qcow2`), so a clean system is one command away.
- It was started with a Debian 6.1 kernel and a small initrd that loads the
  virtio, ext4 and input modules, with
  `systemd.unified_cgroup_hierarchy=0` on the kernel command line.
- Mask the units that mount the VirtualBox shared folders, and add your own SSH
  key for `root` and `defaultuser`.
- `screendump` in the QEMU monitor takes a screenshot. Taps sent by QEMU reach
  apps, but not the system dialogs; those need a touch device made with
  `uinput` inside the emulator.

Use test data only: synthetic accounts, keys and passwords.

## Phone

Record the phone model and the Sailfish OS version with the result, and remove
test packages and copied files afterwards.
