# PS3 client publication

The updater checks `https://cdn.iw4studio.org/client/stable.txt` and downloads
`https://cdn.iw4studio.org/client/<version>/default_mp.self`. GitHub Releases
provides a versioned mirror. The CDN serves the updater even if GitHub is down.
During a temporary public offer, the same updater URL serves a signed candidate
manifest. The signed manifest and versioned SELF URL do not change format.

## Signed candidate

The updater-enabled 2.7.0 candidate is in the sibling MW2 workspace under
`default_mp releases/2.7.0 updater candidate/`. Its parent build is the
hardware-validated `2.7.0 matchmaking candidate/non-npdrm-app/3.55/default_mp.self`.
Clients already running an earlier 2.7.0 need the updater-enabled file installed once by hand.

To reproduce the bootstrap from the IW4-Binaries directory on the signing Mac:

```sh
work_dir=$(mktemp -d)
export IW4_PS3_KEYS="$(cd ../ps3/ps3keys-master && pwd)"
PS3="$IW4_PS3_KEYS" oscetool -d "../MW2/default_mp releases/2.7.0 matchmaking candidate/non-npdrm-app/3.55/default_mp.self" "$work_dir/base.elf"
python3 -B ../MW2/scripts/client-update/build.py --base "$work_dir/base.elf" --out "$work_dir/module"
python3 -B ../MW2/scripts/client-update/integrate.py --base "$work_dir/base.elf" --module "$work_dir/module" --version 2.7.0 --out "$work_dir/default_mp.elf"
scripts/prepare-client-release.py "$work_dir/default_mp.elf" --version 2.7.0
```

For the planned 2.7.1 upgrade with the same game code, use `2.7.1` for both
`--version` arguments. The integrator sets the in-game label, and release
preparation checks it before signing. To repeat the same offer after pressing
No, remove `USRDIR/iw4_client.dismissed` on the test console and relaunch
multiplayer while the older client is installed.

Prepare a single 3.55 APP, non-NPDRM `default_mp.self` from the approved ELF on
the trusted signing machine with
`scripts/prepare-client-release.py <candidate.elf|candidate.self> --version X.Y.Z`.
This creates local candidate files; it does not publish them. Review and stage
these three files in the commit to tag:

- `release/default_mp.self`: exact update payload, 1 through 16 MiB.
- `release/stable.txt`: the signed updater manifest produced for that SELF.
- `version.txt`: the same `X.Y.Z` version.

The canonical ASCII manifest is exactly five newline-terminated lines:

```
IW4UPDATE1
X.Y.Z
<decimal SELF byte length>
<64 lowercase hex SHA-256 of SELF>
<512 lowercase hex RSA-2048 PKCS#1 v1.5 SHA-256 signature>
```

The signature covers the first four lines, including their final newline.
Version components are 0 through 999 without leading zeroes. The public key
is `release-keys/client-update.pem`. The local private key is
`~/.config/iw4studio/client-release/signing.pem`; keep a separate secure
offline backup under operator control. Neither the GitHub runner nor CDN host
needs the private key. Do not use an existing regional CFW/HEN SELF as the
single update payload.

Current 2.6.7 regional downloads predate the updater. The first
updater-enabled 2.7.0 client is a manual one-time installation for existing
users. The 2.7.1 temporary offer is for anyone running that updater-enabled
2.7.0 client; publishing the tag makes it visible to all such clients.

## Tag promotion

For the temporary 2.7.1 offer, review the commit containing its signed
`release/stable.txt`, exact SELF, and matching `version.txt`, then create the
protected tag `client-test-v2.7.1` on that commit. The workflow verifies the
manifest version against the tag, sends the same signed bundle with the SSH
command `candidate`, and creates a non-latest GitHub prerelease. The CDN keeps
the existing stable pointer independent and serves the candidate first at the
same updater feed URL. A later stable version equal to or newer than the
candidate removes the temporary offer. To withdraw it sooner, use the
version-matched operator command in the website publisher guide. Withdrawing
does not delete the versioned SELF or GitHub prerelease.

Review the candidate commit and signed manifest, then create a protected tag
`client-vX.Y.Z` on that exact commit. Configure a repository ruleset for
`client-v*` and `client-test-v*` so only trusted maintainers may create tags,
and prevent updates and deletion. Limit the `client-production` environment to
matching release tags and the default branch. To dispatch an existing tag,
open Actions → Publish PS3 client → Run workflow, select `main`, and enter
the exact tag. Both dispatch and tag push use the public key
to verify the candidate, publishes to the CDN, then mirrors the exact SELF to
a stable, explicitly non-latest GitHub Release. Runs are grouped by tag so a
different pending version is not canceled. The CDN archives signed versions
even if they arrive out of order, while its `stable.txt` always points to the
highest published version. Rerunning a failed job safely retries missing steps.

Configure the `client-production` environment:

- Secret `CLIENT_PUBLISH_SSH_KEY`: dedicated, passwordless deploy key whose
  server entry has the forced publisher command shown in the website operator
  guide. It can publish client payloads only.
- Variables `CLIENT_PUBLISH_HOST`, `CLIENT_PUBLISH_USER`, and
  `CLIENT_PUBLISH_HOST_KEY`: the CDN SSH host, dedicated user, and full verified
  `known_hosts` line. Record the host key fingerprint through a separate
  trusted channel before adding it.

The workflow never runs code from the candidate commit on a signing machine.
Only the offline preparation process can create a valid signature. The CDN
server independently verifies the same signature, refuses a rollback of
`stable.txt`, and rejects different bytes under an existing version.
