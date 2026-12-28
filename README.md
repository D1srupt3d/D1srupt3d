<a href="https://d1srupt3d.dev"><img src="assets/radar.svg" width="100%" alt="D1srupt3d | Infrastructure Engineer at Commonwealth Fusion Systems. Visit my website."></a>

# Hey, I'm Liam 👋

I write Go and Python, run Kubernetes, and use OpenTofu and Ansible to make sure I can build it all again.

At home, I track planes with an antenna, run a small datacenter masquerading as a homelab, and occasionally remember that the Minecraft server was supposed to be the simple part.

[d1srupt3d.dev](https://d1srupt3d.dev) &nbsp; / &nbsp; [LinkedIn](https://www.linkedin.com/in/liamgamache)

## `01` Featured projects

### [Strata](https://github.com/D1srupt3d/strata) · Dotfiles in layers

I wanted my dotfiles repo to look like my home directory. Strata layers plain folders like `work/` over `base/` on macOS, Linux and Windows. If I've edited a file locally, it stops before overwriting it.

<a href="https://github.com/D1srupt3d/strata"><img src="assets/strata.svg" width="100%" alt="Strata refuses to overwrite a local edit. Running strata add .zshrc saves it to base, then strata apply and strata status confirm the files are in sync."></a>

### [Skyledger](https://github.com/D1srupt3d/skyledger) · A flight log for my antenna

My ADS-B receiver can tell me what's overhead right now. I wanted to know what flew over while I was asleep. Skyledger turns the receiver's history and live feed into a searchable flight log in TimescaleDB, with Grafana dashboards for traffic, range and signal quality.

<a href="assets/crt-skyledger.png"><img src="assets/flights.svg" width="100%" alt="Illustrated flight tracks. Open the Skyledger Grafana dashboard screenshot with demo data."></a>

[View the seven-day dashboard](assets/crt-skyledger.png) · Demo data

## `02` Homelab

Three Kubernetes clusters for photos and a Minecraft server? Absolutely. The fun part is figuring out how to put everything back together when something breaks.

<img src="assets/clusters.svg" width="100%" alt="My three Kubernetes clusters: Cygnus runs apps on K3s, Lyra has five Talos nodes, and Vega runs Omni and Argo CD for management.">

I keep the build in one private repo. OpenTofu defines the infrastructure and backup tiers, Ansible configures the hosts, and Argo CD deploys from signed commits. Cilium blocks network traffic until I explicitly allow it for an app.

## `03` Currently exploring

I'm moving workloads from Cygnus to Lyra, practicing restores, and learning Rust.

If you've got a homelab, [tell me what you built](https://www.linkedin.com/in/liamgamache). Bonus points if it also started with one perfectly reasonable server.

<a href="https://d1srupt3d.dev"><img src="assets/status.svg" width="100%" alt="All systems nominal | d1srupt3d.dev"></a>
