# Current native model catalog lead — reviewer/1

Source-only assessment of7580ff94 under owner008413e2 and manager's normal
launch/apply-selection investigation. Native executions0. Product/public
interfaces unchanged; no new execution/preflight PASS.

Independently read exact pinned ELF as data using existing descriptor helper.
Verified selected descriptor facts:

- GetCascadeModelConfigDataRequest at0x70d5b44 is empty, descriptorSHA
  10f928a84e33299bfe5eeabb59e9348f4cdda5d2fd95d462808cdee0fa972bfb.
- Method GetCascadeModelConfigData at0x70f628b, descriptorSHA
  87ebcc8d86e63a0db64ef967de1ed6812704bf64d5f7e1722b5a2555168adfec,
  input.exa.language_server_pb.GetCascadeModelConfigDataRequest, output
  .exa.codeium_common_pb.CascadeModelConfigData.
- CascadeModelConfigData at0x70a38b3, descriptorSHA
  232a4d25fc9be2c6cf28bbab7a5c59701f71a6b34495e8b277fda30e51782046:
  field1client_model_configs contains ClientModelConfig.
- ClientModelConfig at0x70a3269, descriptorSHA
  f480e27ef60c9ac15d114b9c0911ed324b07b4f406be5b48c70df0b6ec878adf:
  field21model_id string, field2model_or_alias, field4disabled bool.
- ModelOrAlias at0x709f974, descriptorSHA
  72dadc61b0e8ff45313e163184a1a96d534c0497aea81c86611e8cb16fec99fc:
  field1model is native Model enum.

Reproduce from works/ with uv run --locked Python, import descriptors from
../probes/TASK-026/inspect_incoming_schema.py and fields/one from existing wire
module; select these named messages/fields. The service method is a length-
delimited descriptor with name field1/input2/output3. Only selected metadata,
not vendor function bodies, was read/recorded.

These facts support a current selected-ID->native enum lookup candidate, without
previous conversation or slug guessing. They do NOT prove HTTP1/Connect listener
registration, handler source behavior, live catalog availability, full filtering
semantics, or a working current-launch apply-selection path. Missing/duplicate/
alias-only/disabled entries cannot justify a fallback history model.

Next concrete source check is normal CLI --model/apply-selection ordering and
native config mutation for the CURRENT launch before sending: can existing
adapter-local native API initialize its imported conversation without liveDB
overwrite, inference, new service or common/public interface? No demonstrated
need for a new common interface follows merely from write-before-launch API
shape while this native runtime path is unresolved. Developer is investigating;
review exact bounded call-path proof before any implementation assumption/run.

Owner rule remains: receiving launch owns model; no source/old selection restore,
manufactured inference/calibration, hardcoded model or opaque state copy.
53270749 same-model historical-pair gate remains unbound; fullTASK026/writer/
changed-model/virgin receiver/recovery/lifecycle remain open. ReviewerNative0.
