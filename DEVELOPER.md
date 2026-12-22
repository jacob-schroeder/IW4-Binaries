# PS3 multiplayer security notes - 2.7.0

These notes cover the PS3 multiplayer patch based on title update 1.14. See the [player summary](README.md#security-fixes-for-players) for changes that affect online play.

## CVE-2018-10718

**2.7.0 lists a mitigation for the Huffman overflow. Its effectiveness in the final `default_mp.self` remains unverified.**

[CVE-2018-10718](https://www.cve.org/CVERecord?id=CVE-2018-10718) describes a stack overflow that could allow remote code execution in Modern Warfare 2 before April 26, 2018. The record cites momo5502's work and makes no determination about this PS3 build.

The reported `SV_ExecuteClientMessage` case concerns the server receiving compressed client messages. The [2.6.7 notes](https://github.com/jacob-schroeder/IW4-Binaries/blob/b39c1651d003efc65b96e9702b2ab97e8994aa8e/README.md?plain=1#L57) and the [original 2.7.0 notes](https://github.com/jacob-schroeder/IW4-Binaries/blob/client-v2.7.0/DEVELOPER.md?plain=1#L7) describe the fix under `MSG_ReadBitsCompress`. It limits decompression on both the server and the client. The party-join checks address a separate issue.

The project's September 2, 2026 review linked the decoder checks to this CVE and confirmed their presence in an earlier TU1.14 build. That review predates the release file identified below.

## Identifying the release

The [`client-v2.7.0` manifest](https://github.com/jacob-schroeder/IW4-Binaries/blob/client-v2.7.0/release-mp/stable.txt) identifies the distributed [`release-mp/default_mp.self`](https://github.com/jacob-schroeder/IW4-Binaries/blob/client-v2.7.0/release-mp/default_mp.self).

| Property | Value |
| --- | --- |
| File size | 4,487,984 bytes |
| SHA-256 | `01c0570b0e1b19caf8122fc907bc37ce217c37ae87624aa1598642801d183c67` |

Compare the SHA-256 of your download with the value above before installing. A match confirms file identity. It cannot establish that the game is free of vulnerabilities.

## Documented mitigations

The table summarizes the project's TU1.14 patch history. Locations are PS3 virtual addresses for instructions or call sites unless otherwise labeled. They cannot be used as SELF file offsets.

| Function or subsystem | PS3 location(s) | Security flaw and mitigation |
| --- | --- | --- |
| Huffman decoder - `MSG_ReadBitsCompress` | `0x000B33C0`, `0x00215F28` | Limit decoded output to 2,048 bytes (`0x800`) on the server and 65,536 bytes (`0x10000`) on the client. Bound input reads and reject invalid decoder states. |
| `PartyHost_HandleJoinPartyRequest` | `0x000D6044`; callback descriptor `0x006FE5B0` | Missing count and request-structure validation could permit writes outside party storage. A count guard and callback wrapper validate the request before the original handler processes it. |
| `NET_DeferPacketToClient` | `0x0021F1A4` | Invalid message lengths could overflow a deferred packet slot. Reject invalid or oversized lengths before copying. |
| Connectionless relay handler | `0x000AEA00` | A relay destination was used before validating its member index. Reject invalid destinations before lookup or forwarding. |
| `CG_ParseScores` | `0x00078010` | Unchecked scoreboard client indexes could access outside the client table. Normalize invalid indexes to client zero before the affected access. |
| `SV_PacketEvent` | `0x0021ED9C` | A signed reliable-acknowledgment comparison could mishandle invalid sequence deltas. Use an unsigned comparison so invalid values follow the existing recovery path. |
| `Cmd_MenuResponse_f` | `0x001798F0` | Match-ending menu responses lacked host authorization. Require the sender’s engine-maintained `localClient` flag before forwarding those responses to script notification. |
| `BG_GetWeaponDef` | `0x00032898` | Unchecked weapon indexes could return invalid definition pointers. Validate against the live `bg_lastParsedWeaponIndex`; out-of-range values resolve to the canonical weapon-zero entry. The highest valid index remains accepted. |
| `BG_GetShellshockParms` | `0x0001BA28` | An unchecked index could read outside the shellshock table. Accept indexes `0–15`; otherwise use entry zero. |
| `SND_DeactivateEnvironmentEffects` / `SND_SetEnvironmentEffects` | `0x003376B0`, `0x00337830` | Invalid priorities could drive out-of-bounds sound-state writes. Accept priorities `1–4`; reject other values without modifying state. |
| `SND_DeactivateChannelVolumes` / `SND_SetChannelVolumes` | `0x003379E0`, `0x00338080` | Invalid priorities could drive out-of-bounds channel-state writes. Accept priorities `1–3`; reject other values without modifying state. |
| `DynEntCl_DestroyEvent` | `0x0012B730` | Unchecked draw types and entity IDs could produce invalid writes. Validate the type and ID against the current map’s loaded dynamic-entity counts; ignore invalid events. |
| `UI_ReplaceDirective` | `0x00247EE4` | An unbounded directive copy could overflow its local buffer. Bound the copy, preserve string termination, and discard excess directive characters. |
| `UI_ReplaceConversions` | `0x00236AC0`, `0x00236B6C` | Raw and substituted text could exceed the caller’s output capacity. Bound both output paths while reserving termination space. Restore the live CR7 comparison to avoid the earlier first-character truncation regression. |
| `CG_UpdateVoteString` | `0x0007A594`, `0x0007A5C0` | Both map-name and raw vote-text copies could overflow a 256-byte stack buffer. Bound both paths and preserve the terminating NUL. |
| `SEH_LocalizeTextMessage` | `0x00229858`, `0x002298DC` | Raw tokens and expanded localization output could exceed fixed buffers. Limit raw tokens to 1,023 bytes and exit through the existing safe finish when expanded output is exhausted. |
| `CL_DisconnectError` → `Com_Error` | `0x000A9E8C` | Remote disconnect text was used as a format string. Supply a fixed `%s` format and pass the message as data. |
| Client migration — `HandleStartMsg` | `0x000B24F0`; guard `0x006EDB40` | The handler could start a migration-screen transition while the local server was still hosting normally. Reject the transition when `sv_running` is enabled and server migration is inactive, before side effects occur. Non-host clients and already-active server migrations retain the original path. |

### Other client protections

**PS3 hardware report.** The maintainer encountered a host who tried to freeze the game and change the maintainer's displayed name. The game remained responsive and the name stayed unchanged.

- **Host settings.** The client ignores host requests to change `r_fullbright` through the server command handler. Local access to the setting is unchanged.
- **Local player name.** When a snapshot update matches the previous local player record, the client keeps the previous nonempty name. A full snapshot or reconnect can establish a new name.
- **Text rendering.** The [2.5.5 changelog](changelog.md#changes-in-255) records checks for malformed inline images that caused freezes.
