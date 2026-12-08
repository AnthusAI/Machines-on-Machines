# Pacing for @0nmachines

Leave an hour between announcements on the account. Leave at least twelve hours between Article announcements. Posts share the account's one-hour minimum but do not reset the Article clock. The existing one-hour editorial window is separate and stays in place.

The publication determines the group: `ops/x-announcement-pacing.json` matches MoM's Article source metadata to the `longform` group. Papyrus enforces the two clocks without a content-type rule of its own.

## Rollout

Do not apply this on a Papyrus version that only accepts integer spacing. Wait until the approved engine release has reached the MoM announcement settings handler and scheduled sender. Use a signed-in administrator to preview the change:

```sh
papyrus --site https://newsroom.machines-on-machines.anth.us announcements settings check --input-file ops/x-announcement-pacing.json
```

Check that the only change is the spacing for @0nmachines, then use `settings set` with the same input file when production cutover is approved. Verify with `settings show`. The JSON file is the intended configuration; committing it does not write newsroom settings. Do not force or retry a live announcement to test it. Inspect normal queued deliveries and send receipts instead. An announcement already waiting on the previous policy checks the new policy at its scheduled wake. The last pre-cutover send is treated as a possible member of the longform group until its cooldown expires.

Rollback: restore the earlier numeric value `{"spacing":{"x#2121333232503341056":720}}` before rolling back the engine.
