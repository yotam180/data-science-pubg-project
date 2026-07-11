# Cloud Setup Reference

This document records every AWS resource created for the long-running data collection job.
Keep it up to date and use it as a teardown checklist when the run is complete.

---

## AWS Region

**us-east-1** (N. Virginia) — all resources below are in this region.

---

## Resources

### EC2 Instance

| Field | Value |
|---|---|
| Name | `pubg-data-science-collector` |
| Instance ID | `i-0ddbcedfedfbf9ba2` |
| Type | `t3.small` (2 vCPU, 2 GB RAM) |
| AMI | Amazon Linux 2023 (`ami-07ab13a91f7d7a8af`) |
| Public IP | `54.91.90.130` *(elastic IPs not used — this may change on stop/start)* |
| Key pair name | `pubg-data-science` |
| Tag | `Project=pubg-data-science` |

### EBS Data Volume

| Field | Value |
|---|---|
| Name | `pubg-data-science-data` |
| Volume ID | `vol-0548902972fc58dcc` |
| Size | 200 GB gp3 |
| Availability Zone | `us-east-1a` |
| Attached device | `/dev/sdf` → shows up as `/dev/nvme1n1` |
| Mount point | `/data` |
| Tag | `Project=pubg-data-science` |

> The root EBS volume (`/dev/xvda`, 20 GB, `DeleteOnTermination=true`) is separate and
> does **not** hold research data. Only `/dev/nvme1n1` → `/data` matters for teardown.

### Security Group

| Field | Value |
|---|---|
| Name | `pubg-data-science-sg` |
| Group ID | `sg-0e10c37e6b4ac76ac` |
| VPC | `vpc-06fbc96acbb326c2d` |
| Inbound rule | SSH (port 22) from `147.235.195.46/32` only |
| Tag | `Project=pubg-data-science` |

### SSH Key Pair

| Field | Value |
|---|---|
| Name | `pubg-data-science` |
| Local file | `pubg-ec2.pem` (project root, gitignored) |
| SSH command | `ssh -i pubg-ec2.pem ec2-user@54.91.90.130` |

---

## GitHub Repository

**https://github.com/yotam180/data-science-pubg-project**

- Public repository
- Contains only code and docs — no data, no `.env`, no `.pem`
- The EC2 instance clones this repo at `/home/ec2-user/pubg`

---

## Instance Layout

```
/home/ec2-user/pubg/       ← git clone of the GitHub repo
    collect.py
    src/
    docs/
    .env                   ← uploaded via scp, NOT in git
    data -> /data          ← symlink to EBS mount

/data/                     ← EBS volume (200 GB)
    state/
        collection.db      ← SQLite pipeline state (WAL mode, multi-process safe)
    raw/
        matches/           ← raw match API responses (.json.gz)
        telemetry/         ← raw telemetry CDN files (.json.gz)
        players_lifetime/  ← raw player lifetime responses (.json.gz)
    processed/             ← parquet tables (written by `collect process`)
        knocks.parquet
        game_state.parquet
        matches.parquet
        positions/         ← one .parquet file per match
    logs/
        samples.log
        samples-cron.log
        process.log
        build_player_queue.log
```

> **CRITICAL:** All processes (both systemd services and manual commands) MUST run with
> `WorkingDirectory=/home/ec2-user/pubg`. The code uses `Path("data")` relative paths,
> which only resolves correctly via the symlink from that directory. Running from any
> other directory creates a spurious empty DB in the wrong location.

---

## Pipeline Flow

Match IDs → metadata → telemetry download → parse to parquet
Player IDs are extracted from match metadata and fetched in parallel.

### Match status states

```
pending_meta → in_progress_meta → skipped          (filtered: wrong game mode etc.)
                                → pending_telem → in_progress_telem → telem_fetched → processed
                                                                     → skipped       (CDN 403, URL expired after ~14 days)
```

### Player status states

```
pending_fetch → in_progress → fetched
                            → not_found
```

---

## Running Services

Three `systemd` services run continuously. They restart automatically on crash, and also
on clean exit (when queue drains) — so they keep polling for new work.

| Service | Command | Log identifier |
|---|---|---|
| `pubg-matches.service` | `python3.11 collect.py collect matches --key 1` | `pubg-matches` |
| `pubg-players.service` | `python3.11 collect.py collect players --key 1` | `pubg-players` |
| `pubg-telemetry.service` | `python3.11 collect.py collect telemetry --workers 2` | `pubg-telemetry` |

All services have `PYTHONUNBUFFERED=1` set so logs appear in journald immediately.
All are enabled (`WantedBy=multi-user.target`) and survive reboots.

> **Workers:** Telemetry is set to `--workers 2` (not 8). Each JSON file expands from
> ~5 MB compressed to ~50 MB in memory; 8 workers OOM'd the 2 GB instance.

> **Rate-limit note:** `pubg-matches` and `pubg-players` both use key 1 (10 req/min).
> Each has its own in-process rate limiter so they may collectively hit 20 req/min and
> see 429 responses. The API client backs off 60 s on a 429. Effective throughput is
> roughly 10 req/min shared between the two. Each additional key doubles this.

---

## Cron Jobs (ec2-user crontab)

| Schedule | Command | Log |
|---|---|---|
| Every Sunday 2am UTC | `collect samples` | `/data/logs/samples-cron.log` |
| Every day 4am UTC | `collect build_player_queue` | `/data/logs/build_player_queue.log` |

`collect samples` scans the PUBG samples API to add fresh match IDs (recent days).
`collect build_player_queue` extracts player IDs from newly-fetched match metadata and
adds them to the `players` table.

> Run `collect samples` manually whenever the `pubg-matches` service shows
> "Queue is empty" — don't wait for the Sunday cron.

---

## How to Check Progress

```bash
# Connect
ssh -i pubg-ec2.pem ec2-user@54.91.90.130

# Live tail — all services interleaved
sudo journalctl -u pubg-matches -u pubg-players -u pubg-telemetry -f

# One service at a time
sudo journalctl -u pubg-players -f

# Queue counts (run from correct directory)
cd /home/ec2-user/pubg
python3.11 -c "
import sqlite3
db = sqlite3.connect('data/state/collection.db')
print('=matches=')
for r in db.execute('SELECT status, COUNT(*) FROM matches GROUP BY status ORDER BY COUNT(*) DESC'): print(r)
print('=players=')
for r in db.execute('SELECT status, COUNT(*) FROM players GROUP BY status ORDER BY COUNT(*) DESC'): print(r)
"

# Disk usage
df -h /data
du -sh /data/raw/*
```

---

## Adding More API Keys

When you have additional PUBG API keys, follow these steps to scale up throughput.
Each additional key adds a full 10 req/min for matches AND players.

### Step 1 — add the key to `.env`

```bash
# On the EC2 instance
echo 'PUBG_API_KEY_2=<your-new-key>' >> /home/ec2-user/pubg/.env
# Verify
grep PUBG_API_KEY /home/ec2-user/pubg/.env
```

### Step 2 — create service unit files for key N

Replace `2` with the key number throughout.

```bash
# matches service for key 2
sudo tee /etc/systemd/system/pubg-matches-2.service > /dev/null << 'EOF'
[Unit]
Description=PUBG match metadata collector (key 2)
After=network.target
[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/pubg
ExecStart=/usr/bin/python3.11 collect.py collect matches --key 2
Restart=always
RestartSec=30
StandardOutput=journal
StandardError=journal
SyslogIdentifier=pubg-matches-2
Environment=PYTHONUNBUFFERED=1
[Install]
WantedBy=multi-user.target
EOF

# players service for key 2
sudo tee /etc/systemd/system/pubg-players-2.service > /dev/null << 'EOF'
[Unit]
Description=PUBG player lifetime stats collector (key 2)
After=network.target
[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/pubg
ExecStart=/usr/bin/python3.11 collect.py collect players --key 2
Restart=always
RestartSec=30
StandardOutput=journal
StandardError=journal
SyslogIdentifier=pubg-players-2
Environment=PYTHONUNBUFFERED=1
[Install]
WantedBy=multi-user.target
EOF
```

### Step 3 — enable and start

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now pubg-matches-2.service pubg-players-2.service

# Verify
sudo systemctl status pubg-matches-2 pubg-players-2
sudo journalctl -u pubg-matches-2 -u pubg-players-2 -f
```

Repeat for key 3, 4, etc. — change the `2` to the appropriate number everywhere.

---

## Running `collect process` (telemetry → parquet)

`collect process` is not a persistent service — run it manually (or via cron) after
telemetry has accumulated:

```bash
nohup bash -c 'cd /home/ec2-user/pubg && python3.11 collect.py collect process' \
  > /data/logs/process.log 2>&1 &
tail -f /data/logs/process.log
```

The parquet output lands in `/data/processed/`. Run this periodically (e.g. daily)
while telemetry is accumulating.

---

## How to Download Data

```bash
# On the EC2 instance — archive raw data only (parquet can be re-derived)
tar -czf /tmp/pubg_raw.tar.gz /data/raw/ /data/state/

# Option A: scp directly
scp -i pubg-ec2.pem ec2-user@54.91.90.130:/tmp/pubg_raw.tar.gz ./

# Option B: push to S3 first (faster, resumable)
aws s3 cp /tmp/pubg_raw.tar.gz s3://<your-bucket>/pubg_raw.tar.gz
aws s3 cp s3://<your-bucket>/pubg_raw.tar.gz ./
```

---

## Teardown Checklist

When the data collection run is complete, delete ALL of the following to avoid
ongoing charges:

- [ ] Stop and terminate EC2 instance `i-0ddbcedfedfbf9ba2`
- [ ] Delete EBS volume `vol-0548902972fc58dcc` (the 200 GB data volume)
  - The root volume (`DeleteOnTermination=true`) is removed automatically on terminate
- [ ] Delete security group `sg-0e10c37e6b4ac76ac`
- [ ] Delete key pair `pubg-data-science` from EC2 → Key Pairs
- [ ] Delete local `pubg-ec2.pem` file
- [ ] (Optional) Delete S3 bucket if one was created for the archive

**Verify in AWS Console:** EC2 → Instances, EC2 → Volumes, EC2 → Security Groups,
EC2 → Key Pairs — confirm all are gone.
