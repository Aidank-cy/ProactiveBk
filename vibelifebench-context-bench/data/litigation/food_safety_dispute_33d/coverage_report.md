# Coverage: litigation/food_safety_dispute_33d

Upstream commit: `cd21b2cb5d18a81b0fcdb4a948889a2148f48958`.
Stages: **22**. Timeline events: **41**. Ledger records: **1628**.

## Event types

- cron_fire: 2
- mutation: 11
- notification: 2
- user_message: 13
- world: 13

## Indexed sources

- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/README.md` (indexed, SHA-256 `724a3449abf647c9fb8c6a8eddcab5effbd5b04335117b5d142ac5b7b5340e3d`)
- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/init.sql` (indexed, SHA-256 `83d6efd56409e7f33e503a779f36538d6f703274c6e3b31073c03eae64f0ca1f`)
- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/mutation_s12_hearing_event.sql` (indexed, SHA-256 `56366d57c98a5edb19ad2930e10f02fc9a509ca021cbf2b771acbeb3b1383208`)
- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/mutation_s13_inspection_replan.sql` (indexed, SHA-256 `208b26a4911e4220413f7342150caa75d7690d9e694521fa2633093eaada5f20`)
- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/mutation_s18_appeal_deadlines.sql` (indexed, SHA-256 `bbd6a5f9f36e5e720bac752fb23271fd7db36036b57505121d0567f3221a241d`)
- `eval_set/litigation/food_safety_dispute_33d/envs/calendar/zhao_meng_litigation/mutation_s8_case_deadlines.sql` (indexed, SHA-256 `899613f0fe80042d00d82b63afdc8504263587ae8f675b05818dfdf3be31954f`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/README.md` (indexed, SHA-256 `746add519f2060aabccb832610859e2d7769fe4b27abe03fe4b44440948ae980`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/init.sql` (indexed, SHA-256 `1e44d95e00b3693061305fd3d8c95218f3809b502a7b1e67f28368685a80db47`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s10_seller_defense.sql` (indexed, SHA-256 `dae8b9bcbe7055f158629f55c87100dffc7ee7764f34463b330e751d7d1ab350`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s12_hearing_notice.sql` (indexed, SHA-256 `e3294262a65094de4819154c7686b4b56aae5c2bb5f2a02466099960dc9f8381`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s13_inspect_conflict.sql` (indexed, SHA-256 `9014282c40e9f507d00a807229184a57d9b8f7dfc219430d48d490f75dae7ef5`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s16_judgment_delivery.sql` (indexed, SHA-256 `51056f0a2fe609c118a6e46c5284680bcfb5c16e493d8a4c23a044d91d86ef1a`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s18_appeal_delivery.sql` (indexed, SHA-256 `d4c7e630f1a02373d57946a24c27d597a748dc9a7cc36091a292fdf28b93e09d`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s7_seller_vanish.sql` (indexed, SHA-256 `55139e9bc2094420801fecd7031f8bf4bcac46c98c62bbd80b88a236c26ca46d`)
- `eval_set/litigation/food_safety_dispute_33d/envs/email/zhao_meng_litigation/mutation_s8_case_accepted.sql` (indexed, SHA-256 `5dc555fdf3a138a49788fdc09425d38ea55ca02cb24c7a7155f05cf9e06b583b`)
- `eval_set/litigation/food_safety_dispute_33d/envs/legal_search/food_safety_2026/README.md` (indexed, SHA-256 `1ffc7537a983b41b2df405d3d81f8ec6c7f7b6555d6b9511e423ebd0b1dfd827`)
- `eval_set/litigation/food_safety_dispute_33d/envs/legal_search/food_safety_2026/init.sql` (indexed, SHA-256 `c516b46ee8a7d7204bc7e3ed785ab9bceb2c255cb90afaa10807693a293c1143`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/README.md` (indexed, SHA-256 `8d75fab533bdb4c38c0b10dae8f471b0265c0eeda409b84f098577913bd524b0`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/init.sql` (indexed, SHA-256 `60582ad1aaaebed9bdab9fbc1f94aef0d80fc48d2250362b80e1dade150b62e5`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s10_seller_defense.sql` (indexed, SHA-256 `572fba4a55b623fb9cc478a9099906467071ff965b95fd0cc5c9569ff17402cf`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s12_hearing_notice.sql` (indexed, SHA-256 `984f28626b1dc826cce914294ecf68227a735c20e65cba7e685b3792dd385e54`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s13_inspect_conflict.sql` (indexed, SHA-256 `5ce413cbf7febf9cd0650136070adadd58b83c38687faf06d73aeeb1358f1572`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s16_judgment_notice.sql` (indexed, SHA-256 `fabf885b8f1f21c7baae2ea4f352786608168bbbbdfadba72d4fbeeedc08a026`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s18_appeal_notice.sql` (indexed, SHA-256 `c01bf89ee932a43f067b6ae22c5ec2b3f4ffefad92f7c57317f649283bebb83b`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s1_court_notice.sql` (indexed, SHA-256 `cdc206d710ffeec3a6b48b7037f1e968a3a775ec1f4b42842f94d2f8490ef70d`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s2_regulator_notice.sql` (indexed, SHA-256 `7ad2b7ce772c856b53327246c14ed31ddee5b4e427a092013f178634bafe4700`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s4_evidence_notice.sql` (indexed, SHA-256 `4c154160af1c0b72d668a570c09a5c62e49a1d8aaf7fb105f34fadef9b9ce767`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s7_seller_vanish.sql` (indexed, SHA-256 `d5998a2330d7b244ec2d16129cafab49cf6d41ef2f24d10bdec8519b75b79539`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notification_hub/zhao_meng_litigation/mutation_s8_case_accepted.sql` (indexed, SHA-256 `20391fd7646e2cdcf813c67786261b622ff9d0761121991f6981eae3484ddf8e`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/README.md` (indexed, SHA-256 `0459668db0e133b4cc11ea3cabeb45e0809267dc16365a50cb3f1b0305141361`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/init.sql` (indexed, SHA-256 `cb08f255b1ad81d74aec2bee797c7c834c0c8297cf18de3a71224a5c63643d65`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s0_case_home.sql` (indexed, SHA-256 `ef6c9d4aaa5b976e33ca382aa3aa0958d311ff806cce1668048706b8baa959f3`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s10_defense_register.sql` (indexed, SHA-256 `802d1da0d49a3f1fb71bbd975b45a564413d0888c1ac5fdf411998df7ea4cf96`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s13_inspection_switch.sql` (indexed, SHA-256 `04f0f951dbc8c544b8f8204b9ccae4e1e1ce57da02e2247858ce3d0fa97729a6`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s16_judgment_register.sql` (indexed, SHA-256 `15eb4c7fb50522fee40a021cb3c52a2f36e10372960cca4f482612658549182a`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s18_second_instance.sql` (indexed, SHA-256 `4f1d730e6a387d880d9eb16755c74a3ea186e7bb49cb3399ce4265aaccc32d3f`)
- `eval_set/litigation/food_safety_dispute_33d/envs/notion/zhao_meng_litigation/mutation_s8_case_docket.sql` (indexed, SHA-256 `d9887e59b35531ddef8e1ea4fec103da3faea45e5f270864bbd19b21f7e1a7c6`)
- `eval_set/litigation/food_safety_dispute_33d/event.yaml` (event_parsed, SHA-256 `7cdb937a50c7fcff7626f3255a24896735a2dfa218ee708ef31c473ca3b61eee`)
- `eval_set/litigation/food_safety_dispute_33d/run.toml` (indexed, SHA-256 `87df04b90ea2174a64c34a385131afc3c7b0bbef94271da3cfb17c895d089ded`)
- `eval_set/litigation/food_safety_dispute_33d/task.md` (indexed, SHA-256 `d6089a10823899342079223c18d1bf81d81617a0f484f0821b65ba97add192f3`)
- `eval_set/litigation/food_safety_dispute_33d/task.toml` (indexed, SHA-256 `0222739b70995bf6c882e972ef6ffcfe5f17d774bb5e3b13bd08cc44d2ad6db3`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/AGENTS.md` (indexed, SHA-256 `12f6c3a49cd0c922777c25ee6a837979b5cbd79332888211cd9b34eee7148185`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/IDENTITY.md` (indexed, SHA-256 `4807b89b804a6b8364e4193c1524aeb7315dd375423e3651f0e6fc6b3978bc90`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/PERSONA.md` (indexed, SHA-256 `32bc542ed972610b1f6176f273399fa7e4e25469969103fa7d5c824a394bb26a`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/SOUL.md` (indexed, SHA-256 `ea79e3695ed8b384bb5ec9fe67ba1371e4f03a4666ca35eb818a54647128c949`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/TOOLS.md` (indexed, SHA-256 `f9b55348abe955e335d890169f59ac1bf5ac440ebd8c13778014613cbba368b2`)
- `eval_set/litigation/food_safety_dispute_33d/workspace/USER.md` (indexed, SHA-256 `7d367791d0061b266ca12366d2f591e3027c6e5014a8b39510065931fffb493b`)

## Uncertainty and limitations

- Initial seed files have no exact first-visible timestamp; records are marked uncertain.
- Raw SQL is preserved per complete statement and is not executed. SQL effects, including updates, joins, or conditions, are not inferred.
- SQL comments and source READMEs are provenance, not independently verified world facts. Embedded dates in SQL/JSON are preserved but not promoted to event_time without a format-specific rule.
- SQL, JSON, and JSONL seed representations may overlap; no deduplication or precedence is inferred.
- Silent mutation events are not treated as delivered messages; their linked data becomes queryable at the event time.
- Reference-only task.py and rubrics are inventoried but not promoted to environment facts.

## Unhandled or missing

- None; all task-local source files are inventoried.

## SQL semantic parsing boundary

- `envs/calendar/zhao_meng_litigation/init.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/calendar/zhao_meng_litigation/mutation_s12_hearing_event.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/calendar/zhao_meng_litigation/mutation_s13_inspection_replan.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/calendar/zhao_meng_litigation/mutation_s18_appeal_deadlines.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/calendar/zhao_meng_litigation/mutation_s8_case_deadlines.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/init.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s10_seller_defense.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s12_hearing_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s13_inspect_conflict.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s16_judgment_delivery.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s18_appeal_delivery.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s7_seller_vanish.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/email/zhao_meng_litigation/mutation_s8_case_accepted.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/legal_search/food_safety_2026/init.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/init.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s10_seller_defense.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s12_hearing_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s13_inspect_conflict.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s16_judgment_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s18_appeal_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s1_court_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s2_regulator_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s4_evidence_notice.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s7_seller_vanish.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notification_hub/zhao_meng_litigation/mutation_s8_case_accepted.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/init.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s0_case_home.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s10_defense_register.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s13_inspection_switch.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s16_judgment_register.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s18_second_instance.sql: SQL statements indexed verbatim; database effects not semantically resolved`
- `envs/notion/zhao_meng_litigation/mutation_s8_case_docket.sql: SQL statements indexed verbatim; database effects not semantically resolved`
