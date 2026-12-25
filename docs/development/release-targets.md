# Release targets

A release target is a Sailfish OS version and architecture that a project
supports. The [manifest](../../manifest.yml) lists them. The default for new
work is `sailfishos-5.2.0.23-aarch64`, built with
`SailfishOS-5.2.0.23-aarch64` from SDK 3.14.2.

- Each project records the targets it supports and checks its own build and
  runtime. A target in the manifest says what we intend, not that an app works
  there.
- The build target (`sdk_build_target`) and the release target can differ. One
  package can serve more than one release target once it is checked on each.
- A new version or architecture is a new entry with its own ID. It does not
  retire the older one; the maintainer decides the default and when a target
  retires. Retired entries stay, because older releases refer to them.
- For a release, record the source revision, the project version, the target
  IDs, the build target used, the hashes of the packages and the results.
- The project version and the Sailfish OS version are independent. Nothing
  follows `latest` automatically.
