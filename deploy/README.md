# Deployment

The site is a standalone host, not a subdirectory:

```
https://features.generalbots.org/
```

## DNS

`*.generalbots.org` resolves to SRV1 (`173.249.36.192`) through the zone's
wildcard, so `features.generalbots.org` needs no per-host record:

```console
$ dig +short features.generalbots.org A
173.249.36.192
```

## Proxy

The `features.generalbots.org` block lives in the source of truth
`/opt/gbo/config/Caddyfile` (symlinked from `/opt/gbo/conf/config`) in the
`proxy` container. See `features.generalbots.org.caddy` for the block and the
legacy `sites.pragmatismo.com.br/gb7features*` redirect.

Validate and reload:

```bash
incus exec proxy -- /opt/gbo/bin/caddy adapt \
  --config /opt/gbo/config/Caddyfile --adapter caddyfile >/tmp/config.json
incus exec proxy -- systemctl restart proxy.service
```

Do not use `/usr/bin/caddy` (2.6) — the running binary is
`/opt/gbo/bin/caddy` (2.10). Never hand-POST JSON to the admin API for this.

## Files

```
/opt/gbo/data/websites/features.generalbots.org
```

`site/` is copied there with owner `gbuser:gbuser`. The old
`sites.pragmatismo.com.br/gb7features` directory is no longer served; that URL
301s to the new host. The 30 Nov 2026 edition is also served from
`/archive/2026-11-30.html`.

## One source of truth

Keep `/opt/gbo/conf/config` symlinked to `/opt/gbo/config/Caddyfile`:

```bash
ln -sfn /opt/gbo/config/Caddyfile /opt/gbo/conf/config
```

botserver's reload path resolves `conf/config`; the symlink prevents the two
files from drifting and dropping this host block on the next reload.
