# Multiplayer Patch

**Version 2.7.5** for Modern Warfare 2 on PS3. The multiplayer executable is based on title update 1.14.

## How to install

Download the [3.55 non-NPDRM multiplayer SELF](release-mp/default_mp.self?raw=true) and copy it to
`/dev_hdd0/game/<TITLE_ID>/USRDIR/default_mp.self` on your PS3.
Use your installed title ID, for example `BLUS30377` or `BLES00683`. The same file is used on PS3, RPCS3 and PS5SX3.

If you already have the in-game updater, accept the 2.7.5 update when you start Multiplayer.

## Documentation

- [Changelog](changelog.md)
- [Developer notes](DEVELOPER.md)

## Features

- Supports online play.
- Native `.gsc` parsing, linking, and compilation.
- Supports region-unlocked fastfiles.
- Resolves a bug where PSN accounts created or changed after 2018 did not sync stats with the Activision DemonWare server.
- Reintroduces the peephole optimizer for VM bytecode.
- Supports the content manager and mod loader (see below).
- Resolves numerous security issues.
- Supports hot swapping patches.
- Includes an auto updater.

## Screenshots

Click a preview to open the full screenshot.

<table>
  <tr>
    <td width="50%">
      <a href="docs/images/multiplayer-main-menu.png"><img src="docs/images/multiplayer-main-menu.png" width="100%" alt="Multiplayer main menu with a Mods option below Options"></a><br>
      <strong>Multiplayer main menu</strong>
    </td>
    <td width="50%">
      <a href="docs/images/mods-menu.png"><img src="docs/images/mods-menu.png" width="100%" alt="Mods menu with Patch, Weapons, Server, and Content settings"></a><br>
      <strong>Mods menu</strong>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <a href="docs/images/content-browser-havana.png"><img src="docs/images/content-browser-havana.png" width="100%" alt="Content browser with Havana selected, a map preview, and Not installed status"></a><br>
      <strong>Content browser - Havana</strong>
    </td>
    <td width="50%">
      <a href="docs/images/selection-saved-notice.png"><img src="docs/images/selection-saved-notice.png" width="100%" alt="Notice dialog showing Selection saved and an Exit option"></a><br>
      <strong>Selection saved notice</strong>
    </td>
  </tr>
</table>

## Mod Loader

For streamed sounds, Mod Loader uses FileIndex `-1` to select `{mapname}_snd.pak`, alongside the image package `{mapname}.pak`.

## Quality of Life fixes

- Optional movement depatches: `g_bounce 1` enables bounces; `g_elevators 1` enables Normal elevators. Set either to `0` for stock behavior.
- Fixed a memory leak in native 1.14 matchmaking for long sessions.
- Increased allocation for larger gsc scripts patches.
- Restored custom GSC script loading. Stock weapons retain their stock ammo and clip indexes when custom weapons are loaded.

## Security fixes for players

The patch includes safeguards for online play. The project documents a fix for the remote code execution issue [CVE-2018-10718](DEVELOPER.md#cve-2018-10718), but its effectiveness in the final 2.7.0 build remains unverified. You can [check your download](DEVELOPER.md#identifying-the-release) against the published SHA-256.

- **Compressed messages and party joins.** The patch limits how much data a message can expand into and checks party-join requests before processing them.
- **Weapons and effects.** The game checks weapon and shellshock indexes, sound priorities, and destructible-object events before using them.
- **Text and menus.** The patch limits the length of messages, translations, and vote text. It treats disconnect notices as plain text and checks for malformed inline images.
- **Network traffic.** The game checks scoreboard entries, relay destinations, queued packet sizes, and message acknowledgments.
- **Match control.** The patched end-match menu actions require host authorization. The game ignores requests to show the host migration screen while the host is running a match normally.
- **Compatibility.** Weapon checks include custom weapons. Stock GSC host migration works as usual. When a host using custom GSC starts migration, the game ends the match.
- **Host freezes and name spoofing.** The client blocks host requests to change `r_fullbright` and preserves your displayed name during incremental updates.
- **Invalid characters.** The patch addresses a reported freeze when a game setting (dvar) contains invalid characters.

During [online play on PS3 hardware](DEVELOPER.md#other-client-protections), a host tried to freeze the game and rename the player. Neither attempt succeeded.
