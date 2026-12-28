<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 760px)" srcset="assets/card-phone-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/card-still.svg">
  <source media="(max-width: 760px)" srcset="assets/card-phone.svg">
  <img src="assets/card.svg" width="100%" alt="Liam Gamache, D1srupt3d. Infrastructure Engineer at Commonwealth Fusion Systems. An amber terminal shows my stack, GitHub activity, Strata and Skyledger releases, and how I run Cygnus, Lyra and Vega. Full details and demos below.">
</picture>

[strata](https://github.com/D1srupt3d/strata) · [skyledger](https://github.com/D1srupt3d/skyledger) · [d1srupt3d.dev](https://d1srupt3d.dev) · [LinkedIn](https://linkedin.com/in/liamgamache)

<details>
<summary><strong>Open the boot log, project demos and homelab notes</strong></summary>

<a href="https://d1srupt3d.dev"><img src="assets/astra-hero.svg" width="100%" alt="D1srupt3d: Infrastructure, written like software. Beside an amber ringed planet, a terminal boots the homelab: opnsense, step-ca, pocket-id, argocd and cilium services start OK."></a>

Hey, I'm D1srupt3d 👋

I build infrastructure the way good software is built: versioned, tested, and shipped through a pipeline that refuses anything unsigned. Mostly Go and Python, on Kubernetes, with OpenTofu and Ansible underneath.

Off the clock I'm usually still at it, just at home: logging every plane my antenna can hear, keeping a Minecraft server or two alive, and watching a rack of blinking lights the way other people watch a fireplace.

<sub><i>The Great Disk Druid, Server Sentinel, Professional Light Blinker Observer.</i></sub>

<img src="assets/crt-projects.svg" width="100%" alt="ls ~/projects: strata, skyledger, strata-dots, dotfiles-arch">

<table>
<tr>
<td width="50%" valign="top">

#### [strata](https://github.com/D1srupt3d/strata)

<a href="https://github.com/D1srupt3d/strata"><img src="assets/crt-strata.svg" width="100%" alt="strata refusing to overwrite a locally edited .zshrc, keeping the edit with strata add, then applying cleanly"></a>

Layered dotfiles manager for macOS, Linux and Windows.

I wanted my dotfiles repo to look like my home directory, not a template language. So strata stacks plain folders (`work/` on top of `base/`), remembers what it last wrote so it never overwrites your local edits, and is tested on all three operating systems with the race detector and govulncheck. Releases are SSH-signed, and the installer checks before anything lands.

<sub>Go · GoReleaser · Homebrew tap</sub>

</td>
<td width="50%" valign="top">

#### [skyledger](https://github.com/D1srupt3d/skyledger)

<a href="https://github.com/D1srupt3d/skyledger"><img src="assets/crt-skyledger.png" width="100%" alt="skyledger's Grafana history dashboard: a flight log and a flights-per-hour heatmap for the last 7 days"></a>

Long-term memory for an ADS-B aircraft receiver.

My receiver hears every plane in range, then forgets most of it. skyledger decodes its binary history and live feed into TimescaleDB with exactly-once imports, and turns it into flights, range and signal health. CI runs integration tests against a real database with an 80% coverage gate and installs the Helm chart into a throwaway kind cluster.

<sub>Go · TimescaleDB · Grafana · Helm · amd64 + arm64 · dashboard shows the built-in demo</sub>

</td>
</tr>
</table>

### Homelab

A private, production-style platform: Proxmox and OPNsense underneath, three Kubernetes clusters on top, all of it in one repository. Is it overkill for my photos and a Minecraft server? Absolutely. It's also where I learn things properly, by running them for real.

I'm moving apps from **Cygnus** (K3s) to **Lyra** (five Talos nodes). **Vega** runs Omni and Argo CD separately, so I can rebuild an app cluster without taking its management tools down with it. In the night sky, Vega is the brightest star in Lyra. In my rack, it gets a cluster of its own.

<img src="assets/astra-homelab.svg" width="100%" alt="A star chart of Cygnus, Lyra and Vega beside the homelab terminal. Deploys require a GPG-signed commit. Secrets come from 1Password. Cilium blocks traffic by default, and OpenTofu sets backup tiers. Next up: restore drills and learning Rust.">

<sub>Proxmox · OPNsense · TrueNAS · OpenTofu · Ansible · Packer · K3s · Talos · Omni · Argo CD · Cilium · External Secrets · CloudNativePG · Prometheus · Grafana · Loki</sub>

If you made it this far, say hi. I'm always up for talking homelabs, Go, or why that one LED just turned amber.

<a href="https://d1srupt3d.dev"><img src="assets/crt-statusbar.svg" width="100%" alt="tmux status bar: d1srupt3d. Say hi at d1srupt3d.dev"></a>

</details>

<sub>[Card generator](scripts/card.py) · Activity and releases are a dated snapshot of public GitHub data.</sub>
