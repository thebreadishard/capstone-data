#!/bin/bash
# stage_help.sh (29 Dec 2026) — copies the optimised molecule folders that choose_help.py chose from their home server
# (split1, split2: /root/split/molecules/<id>) through this laptop to dft354:/root/splithelp/molecules, with the ids file.
# Refuses a molecule whose labels have started at home, or one without an optimised geometry. Run from plan 05:
#   bash probes/results_m1/split_help_2026-12-29/stage_help.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. tools/hosts.sh
IDS=$HERE/ids.txt
[ -f "$IDS" ] || { echo "no $IDS"; exit 1; }
host_ssh dft354 'mkdir -p /root/splithelp/molecules /root/splithelp/probes'
for home in split1 split2; do
  list=$(grep -v '^#' "$IDS" | awk -F'\t' -v h="$home" '$2 == h {print $1}' | tr '\n' ' ')
  n=$(echo $list | wc -w)
  echo "$home: $n molecules"
  host_ssh "$home" "cd /root/split && for id in $list; do grep -q \"  \$id labels started\" split_dft_$home.log && { echo \"\$id has started at home\"; exit 1; }; [ -f molecules/\$id/geometry.json ] || { echo \"\$id has no geometry\"; exit 1; }; done; echo checked"
  # host_ssh checked each machine's pin just above; a binary stream cannot pass through its text capture (as in fetch_server_full.sh)
  $HOSTS_SSH "root@$(host_ip "$home")" "cd /root/split/molecules && tar czf - $list" > "$HERE/stage_$home.tgz"
  $HOSTS_SSH "root@$(host_ip dft354)" 'tar xzf - -C /root/splithelp/molecules' < "$HERE/stage_$home.tgz"
done
grep -v '^#' "$IDS" | cut -f1 | host_ssh dft354 'cat > /root/splithelp/ids.txt.tmp && mv /root/splithelp/ids.txt.tmp /root/splithelp/ids.txt'
host_ssh dft354 'cd /root/splithelp && wc -l < ids.txt && ls molecules | wc -l && for id in $(cat ids.txt); do [ -f molecules/$id/geometry.json ] && [ -f molecules/$id/job.json ] || echo "$id incomplete"; done; ls molecules/$(head -n 1 ids.txt); head -c 600 molecules/$(head -n 1 ids.txt)/job.json'
