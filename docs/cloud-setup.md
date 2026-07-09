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
    raw/
        matches/           ← raw match API responses (.json.gz)
        telemetry/         ← raw telemetry CDN files (.json.gz)
        players_lifetime/  ← raw player lifetime responses (.json.gz)
    state/
        collection.db      ← SQLite pipeline state (uploaded from local)
    processed/             ← parquet tables (written by collect process)
```

---

## Running Services

Three `systemd` services run continuously and restart automatically on crash or when
the queue drains and the script exits:

| Service | Command | Log identifier |
|---|---|---|
| `pubg-matches.service` | `python3.11 collect.py collect matches --key 1` | `pubg-matches` |
| `pubg-players.service` | `python3.11 collect.py collect players --key 1` | `pubg-players` |
| `pubg-telemetry.service` | `python3.11 collect.py collect telemetry --workers 8` | `pubg-telemetry` |

All services are enabled (`WantedBy=multi-user.target`) — they restart automatically
if the instance reboots.

> **Rate-limit note:** Both `pubg-matches` and `pubg-players` share key 1
> (10 req/min limit). They each have their own in-process rate limiter, so they may
> collectively make up to 20 req/min and see occasional 429 responses. The API client
> backs off 60 s on a 429, so effective throughput is roughly 10 req/min shared.
> When additional API keys are available, run more services with `--key 2`, `--key 3`, etc.

---

## How to Check Progress

SSH in and tail the journal logs:

```bash
# Connect
ssh -i pubg-ec2.pem ec2-user@54.91.90.130

# Live tail — all three services interleaved
sudo journalctl -u pubg-matches -u pubg-players -u pubg-telemetry -f

# One service at a time
sudo journalctl -u pubg-matches -f
sudo journalctl -u pubg-players -f
sudo journalctl -u pubg-telemetry -f

# Queue status snapshot
cd /home/ec2-user/pubg
python3.11 collect.py debug status

# Disk usage
df -h /data
du -sh /data/raw/*
```

### Add a new API key

When you have an additional PUBG API key:

```bash
# On the EC2 instance, append to .env
echo "PUBG_API_KEY_2=<your-key>" >> /home/ec2-user/pubg/.env

# Create and start new service instances
sudo systemctl start pubg-matches@2  # (or copy the unit file and change --key)
```

Or simply copy-edit the existing unit files in `/etc/systemd/system/`.

---

## How to Download Data at the End

```bash
# On the EC2 instance — archive everything
tar -czf /home/ec2-user/pubg_data.tar.gz /data/

# Option A: scp directly (slow for large archives)
scp -i pubg-ec2.pem ec2-user@54.91.90.130:/home/ec2-user/pubg_data.tar.gz ./

# Option B: push to S3 first (faster, resumable)
aws s3 cp /home/ec2-user/pubg_data.tar.gz s3://<your-bucket>/pubg_data.tar.gz
# then download from S3 locally
aws s3 cp s3://<your-bucket>/pubg_data.tar.gz ./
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
