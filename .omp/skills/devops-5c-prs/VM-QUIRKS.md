# VM-QUIRKS.md — unexpected edge cases hit while provisioning devops-vm

Reference for the Multipass devops-vm stack (multipass + sshd + UFW + nginx + Docker + cloud-init). Every entry here was actually hit during provisioning, not theorized. Format: symptom → cause → fix.

## Multipass

- `snapshot failed: Invalid snapshot name: "01-clean-install"` → snapshot names must not start with a digit → prefix `snap-` (`snap-01-clean-install`); course snapshot numbers stay recognizable.
- `snapshot failed: Multipass can only take snapshots of stopped instances` → stop → snapshot → start cycle, ~15 s each: `multipass stop devops-vm && multipass snapshot devops-vm --name <n> && multipass start devops-vm`.
- Killing port 22 in the guest breaks `multipass exec` and the stop/snapshot cycle → multipassd drives the guest over its own SSH (user `ubuntu`, port 22). The VM runs a dedicated `multipass-ssh.service` (config `/etc/ssh/sshd_config_multipass`, `AllowUsers ubuntu`) just for this channel; the main sshd stays on 2222 only.

## sshd

- After writing the hardening config and restarting `ssh.service`, port 22 was still listening → an sshd spawned earlier by `ssh.socket` activation survives unit restarts as an orphan (`sshd -D`, PPID 1) → find via `sudo ss -tlnp`, kill the stale PID. Also `systemctl disable --now ssh.socket` — on Ubuntu 24.04 port 22 comes from socket activation.
- `sshd -T` reported port 2222 but two ports were bound → multiple `Port` directives make sshd bind ALL of them; per-port checks that read the first line then break. Keep exactly one `Port` in the effective config (`/etc/ssh/sshd_config.d/99-hardening.conf`).
- Multipass channel auth failed with `account is locked` → a bare `sshd -f <custom-config>` defaults to `UsePAM no`, and without PAM sshd refuses pubkey auth for password-locked accounts (cloud-image `ubuntu`) → `UsePAM yes` in the custom config.
- Changing sshd port: do it through `multipass exec devops-vm -- sudo …` (hypervisor channel, not sshd), verify, and only then flip the host `~/.ssh/config` port — otherwise you debug a lockout you caused yourself.

## UFW

- Bursts of separate `ssh devops` calls die with `Connection refused` → `ufw limit 2222/tcp` rejects after >6 connections / 30 s per source IP → batch remote work into one `ssh devops 'bash -s'` session; wait ~30 s if tripped.
- Enabling UFW with `deny incoming` also blocks the multipass control channel (port 22) → explicit `ufw allow from 192.168.252.0/24 to any port 22 proto tcp`.

## Hosts / DNS

- Hosts entries vanish at every boot → cloud-init `manage_etc_hosts: True` regenerates `/etc/hosts` from `/etc/cloud/templates/hosts.debian.tmpl`; persistent entries go into the template, not just the file. The template also strips the FQDN from the `127.0.1.1` line (hostname -f degrades).
- `curl -sk https://devops.local/…` silently returns nothing, exit 52 → without a hosts entry, `devops.local` resolves via mDNS to the home router (`devops.local.HomeDHCP` → 192.168.1.1), which accepts TCP :443 and never replies → check `getent hosts devops.local`; the hosts entry wins over mDNS.
- Hosts guard written as `grep -q "devops.local" || append both lines` skipped the second line (`kv.devops.local`) because the guard keyed on the first → grep exactly what you append, per line.

## Docker

- `curl: (22) 404` fetching the Docker apt key → correct URL is `https://download.docker.com/linux/ubuntu/gpg`; `…/key.gpg` does not exist. A missing key then poisons the repo (`NO_PUBKEY`, "no installation candidate").
- An install script without `set -e` kept echoing success (`docker-installed`) after every real step had failed → every remote install runs `sudo bash -c 'set -e …'`.
- Re-syncing repo `app/` → `~/app` with `rsync --delete` deletes the runtime `.env` → sync with `--exclude=.env`; `.env` is created once after the first sync, mode 600.

## nginx

- New server block returns 404 right after `systemctl reload nginx` → the request can hit the old worker before the graceful reload finishes swapping → `sleep 2` after reload before testing.
- nginx 404 page (not the app's) on a vhost URL → request landed on the wrong server block; debug with `curl -sk -H "Host: kv.devops.local" https://127.0.0.1/path` to separate routing from DNS.

## audit.sh

- False FAILs on `.env` and compose checks when run as `sudo bash audit.sh` → under sudo `$HOME=/root`, so `~/app/.env` and `~/kr2` resolve wrong; the script is written to run as `devops` (its privileged checks rely on NOPASSWD sudo): `ssh devops 'bash ~/devops-course-2026/scripts/audit.sh'`.
- `Контейнер БД в состоянии healthy: starting` right after VM boot → postgres healthcheck needs ~20 s post-boot; wait before judging.

## VPN route hijack (Cisco Secure Client) — hit 2026-12-07

- Symptom: `ssh devops` (.2:2222) times out, `multipass exec/info` fail with `Access denied for publickey`, host keys at .2:22/.3:22 look "changed" (they are VPN-side strangers: OpenSSH_9.9 and _8.0, not our guests) → first suspect the ROUTE TABLE, not the VMs: `route -n get 192.168.252.2` must say `interface: bridge100`.
- Cause: Cisco Secure Client (or any full/private-range VPN) routes `192.168.0/16` via its utun and clones `192.168.252/24` into it; host probes then land on random machines behind the tunnel. VMs themselves stay healthy (daemon SSH green, qemu running).
- Fix (host routes, /32 beats Cisco's /24 clone, survives VPN reconnects, lost on host reboot — re-add after reboot):
  `sudo route -n add -host 192.168.252.2 -interface bridge100`
  `sudo route -n add -host 192.168.252.3 -interface bridge100`
- Dead ends: `route delete -net 192.168.252.0/24` — Cisco re-clones instantly (`File exists` on re-add); interface-scoped tricks unnecessary.

## Snapshot chain mapping

Course name → actual Multipass snapshot: `01-clean-install`→`snap-01-clean-install`, `02-keys-configured`→`snap-02…`, `03-ssh-hardened`→`snap-03…`, `04-nginx-https`→`snap-04…`, `05-docker-compose`→`snap-05…`, `06-before-kr2`→skipped (state equals 05), `07-kr2`→`snap-07-kr2`.
