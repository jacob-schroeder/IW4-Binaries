# Multiplayer Patch

**Version 2.7.0** for Modern Warfare 2 on PS3. The multiplayer executable is based on title update 1.14.

## How to install

Download the [3.55 non-NPDRM multiplayer SELF](release-mp/default_mp.self?raw=true) and copy it to
`/dev_hdd0/game/<TITLE_ID>/USRDIR/default_mp.self` on your PS3.
Use your installed title ID, for example `BLUS30377` or `BLES00683`.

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

## Security fixes — player summary

This release includes several rounds of protection against malicious network traffic and in-game messages.

- **Stronger protection against crashes and unauthorized code execution.** Unsafe compressed messages and malformed party-join requests are rejected before they can corrupt game memory.
- **Safer weapons and effects.** Invalid weapon data, shellshock settings, sound settings, and destructible-object events are handled safely.
- **Safer text and menus.** Oversized messages, translations, vote text, and disconnect notices can no longer overrun the buffers covered by these fixes.
- **More robust network handling.** Added checks for malformed scoreboard entries, invalid relay destinations, oversized queued packets, and invalid message acknowledgments.
- **Protection against forced match disruption.** Non-host players cannot abuse the patched end-match menu actions or force an active host onto the host-migration screen.
- **Compatibility preserved.** Weapon validation follows the current weapon registry, including custom weapons. Stock GSC host migration retains its normal path; outgoing migration from a custom GSC host ends the match.
- **Host freezes.** `r_fullbright` dvar access is blocked.
- **Name spoofing.** Hosts cannot rename you on client-facing screens.
- **Invalid characters.** Setting a dvar with invalid characters no longer freezes your console.
