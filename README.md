<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 760px)" srcset="assets/terminal-phone-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terminal-still.svg">
  <source media="(max-width: 760px)" srcset="assets/terminal-phone.svg">
  <img src="assets/terminal.svg" width="100%" alt="D1srupt3d: Liam Gamache, Infrastructure Engineer at Commonwealth Fusion Systems. A plane flies over a sunset skyline inside a zsh terminal showing GitHub activity, Strata for layered dotfiles, Skyledger for aircraft tracking, and my Kubernetes clusters: Cygnus, Lyra and Vega.">
</picture>

[strata](https://github.com/D1srupt3d/strata) · [skyledger](https://github.com/D1srupt3d/skyledger) · [flight dashboard](assets/crt-skyledger.png) · [d1srupt3d.dev](https://d1srupt3d.dev) · [LinkedIn](https://www.linkedin.com/in/liamgamache)

### `❯ cat ~/homelab/README.md`

Do I need three Kubernetes clusters to store my photos and run a Minecraft server? Probably not. But the photos are a pretty good reason to learn how to restore a backup.

I run virtual machines on **Proxmox**, use **OPNsense** for routing and firewall rules, and keep storage on **TrueNAS**. I describe the setup in one private Git repo. OpenTofu defines the infrastructure, and Ansible configures the machines.

**Why three clusters?** I'm moving my apps to a new home while keeping the tools that manage both environments in a third cluster.

- **Cygnus** runs my existing apps on K3s. I can move them one at a time instead of rebuilding everything in a weekend.
- **Lyra** is where they're headed: five nodes running Talos Linux, managed through Omni.
- **Vega** runs Omni and Argo CD. Keeping those tools separate means I can work on the app clusters without taking their management tools down with them.

**What happens when I ship a change?** Argo CD and Semaphore require a GPG-signed approval commit before they deploy. External Secrets pulls credentials from 1Password at runtime. Cilium blocks network traffic by default, so I have to spell out which services each app can reach.

**What I'm testing now:** I tag each virtual machine in OpenTofu to set its backup tier. Then I practice restoring it. The question I want to answer is simple: if I lose a machine tonight, what can I get back, and how long will it take?

<sub>[How this terminal works](scripts/terminal.py) · A simulated zsh session with a snapshot of public GitHub activity and releases.</sub>
