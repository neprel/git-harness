# MIT / pinned Native selection comparison — source only

Compared retained MIT fefb719 formats/antigravity.py _summary_values,
_summary_proto, _trajectory_metadata, install_database and format documentation
against product history.py/selection.py and actual indexed-result facts.
No Native executable was run for this comparison.

- MIT writes conversation_summaries.db under its application directory and uses
  app_data_dir/source `antigravity-cli`, project `default-cli-project`, workspace
  file URI, last USER index and step count. Product uses the same values.
- MIT19columns plus raw_summary/group_id extension match the actual Native21
  schema captured on1.5.20. Product schema matches that exact fixture.
- Product trajectory type4/source17, summary IDLE1/source17/type4 and selected
  summary/map/root fields agree with the pinned1.5.20 descriptors. Product DB
  and summary/cache carry consistent conversation/trajectory identities/URI.
- MIT's cache publication is specifically qualified for1.4.12, and its documented
  jetbox_summaries_proto.pb subset is the product's adapted map structure.
  Descriptor agreement and filename presence do NOT prove1.5.20 cache runtime
  use, Native filtering criteria or complete resume state.
- MIT deliberately leaves cache/last_conversations.json unchanged because that
  file is current UI selection state. It is not current-owner/writer authority.
- Actual indexed case has one summary row and351-byte cache, but Native reports
  ListConversations0 and current-IDempty. Native-owned summary values, current
  workspace/source/profile filtering and first-run/normal-resume behavior are
  not established by that constructor case. Existing diagnostics do not select
  a cause. Do not change filters/cache variants speculatively.

The smallest useful next reference is a fresh Native-created known synthetic
conversation plus an ordinary receiving exact-ID resume in that same private
profile. Retain only known conversation/summary/cache (including documented
last_conversations) bytes, and coherent SQLite snapshots, after credential and
user-data checks. Compare actual fields offline before product format changes.
Normal local mock reference conversation is the explicit test objective; it is
not a prompt manufactured by the product for identity discovery. This source
plan follows manager e139d43f and needs original review/new finite run binding.
