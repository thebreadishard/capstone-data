#!/bin/bash
# sync_help.sh (29 Dec 2026) — copies the labels that split_help_dft354 has finished to each molecule's home server
# (split1, split2: /root/split/molecules/<id>), so the home run finds it 'labelled already' and skips it. Through this
# laptop: the servers cannot reach each other. A molecule whose labels have started at home is left alone there (the
# home run's own files win); it is listed as 'home has it'. Synced ids are kept in synced.txt beside this script.
# Run from plan 05, as often as wanted:   bash probes/results_m1/split_help_2026-12-29/sync_help.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. tools/hosts.sh
IDS=$HERE/ids.txt; SYNCED=$HERE/synced.txt
touch "$SYNCED"
# finished on dft354: both analytic Hessians, neither pending (labels_batch_ccx53.sh's own test)
finished=$(host_ssh dft354 'cd /root/splithelp/molecules && for id in $(cat ../ids.txt); do b=$id/hessian_b3lyp_analytic.npz; w=$id/hessian_wb97x_analytic.npz; [ -f $b ] && [ -f $w ] && ! grep -qa low_mode_pending.npy $b && ! grep -qa low_mode_pending.npy $w && echo $id; done; true')
for home in split1 split2; do
  new=""
  for id in $finished; do
    grep -qx "$id" "$SYNCED" && continue
    [ "$(awk -F'\t' -v i="$id" '$1 == i {print $2}' "$IDS")" = "$home" ] && new="$new $id"
  done
  [ -n "$new" ] || { echo "$home: nothing new"; continue; }
  echo "$home: copying$new"
  files=$(for id in $new; do echo -n "$id/hessian_b3lyp_analytic.npz $id/hessian_wb97x_analytic.npz $id/labels.log "; done)
  extras=$(host_ssh dft354 "cd /root/splithelp/molecules && ls $(for id in $new; do echo -n "$id/dipole_b3lyp_cphf.npz $id/analytic_check.json $id/pyscf.log "; done) 2>/dev/null | tr '\n' ' '; true")
  host_ssh "$home" 'rm -rf /root/split/help_in && mkdir -p /root/split/help_in'
  # host_ssh checked the pins just above; a binary stream cannot pass through its text capture (as in fetch_server_full.sh)
  $HOSTS_SSH "root@$(host_ip dft354)" "cd /root/splithelp/molecules && tar czf - $files $extras" > "$HERE/sync_$home.tgz"
  $HOSTS_SSH "root@$(host_ip "$home")" 'tar xzf - -C /root/split/help_in' < "$HERE/sync_$home.tgz"
  result=$(host_ssh "$home" "cd /root/split && for id in $new; do if grep -q \"  \$id labels started\" split_dft_$home.log || [ -f molecules/\$id/hessian_wb97x_analytic.npz ]; then echo \"\$id home-has-it\"; else for f in help_in/\$id/*; do case \$f in *hessian_*) ;; *) mv \$f molecules/\$id/;; esac; done; mv help_in/\$id/hessian_b3lyp_analytic.npz help_in/\$id/hessian_wb97x_analytic.npz molecules/\$id/ && echo \"\$id placed\"; fi; done")
  echo "$result" | sed 's/^/  /'
  echo "$result" | awk '{print $1}' >> "$SYNCED"
done
echo "synced so far: $(grep -c . "$SYNCED") of $(grep -vc '^#' "$IDS")"
