# sinesterrr personal SideStore source

<p align="center"><img src="icon.png" width="140" alt="SideStore icon"></p>

One SideStore source listing both personal forks:

- **iBuilder Fork** (`dev.ibuilder.app`) — Force iPhone rumble per game
- **Madeira Fork** (`com.willfaust.madeora`) — Force iPhone rumble
- **Manic EMU** (`com.aoshuang.manicemu`) — Force iPhone rumble (SideloadJIT iOS)

## Add in SideStore

SideStore → Sources → `+` → paste:

```
https://raw.githubusercontent.com/sinesterrr/sidestore/main/apps.json
```

The workflow refreshes `apps.json` every 5 minutes from each fork's `sidestore`
branch, and each fork build also refreshes it directly when a new IPA is published.
The IPA downloads themselves stay on each fork's GitHub releases
(`sinesterrr/iBuilder`, `sinesterrr/Madeira` and `sinesterrr/ManicEMU`); this repo only holds the
combined SideStore catalog.

No game, firmware or key is included. Not affiliated with Nintendo, Apple,
Absenti, or willfaust.
