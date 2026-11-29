# BF OSD Text Editor — shared project status
By Squadding Quads and FPSteVe

## Collaboration
Read this file and inspect current branch/commits before working. Update this file after each investigation or change; fetch its latest blob SHA before editing, reconcile concurrent edits, and prefer feature branches/PRs for substantial changes. Never force-push. Record evidence, test results, unresolved questions and commit IDs. Do not publish firmware as safe without hardware validation.

## Current baseline
- Public repository: https://github.com/alfonsogordon/bf-osd-text-editor
- Pages: https://alfonsogordon.github.io/bf-osd-text-editor/
- v0.2 (commit 3e91dfd1b2228cf606bb5c67f124604e6ab4b86b): browser-local Intel HEX parsing/checksums, SHA-256, candidate scanning, duplicate addresses, editable plain-text preview, JSON report. Format strings locked; firmware export disabled. Deployment/browser testing not independently verified here.
- Original research build: Betaflight 4.5.5 STM32F722 FLYWOOF722PROV2 b5a42002. Original firmware not published in this repo. Second target and hardware test pending.
- Current v0.3 preview permits 30 ASCII characters; original lengths remain conservative in-place budgets, not verified patch limits.

## Source-confirmed findings (4.5.5)
- [osd.h](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/osd/osd.h): OSD_ELEMENT_BUFFER_LENGTH = 32.
- [osd_warnings.h](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/osd/osd_warnings.h): OSD_WARNINGS_MAX_SIZE = 12; OSD_FORMAT_MESSAGE_BUFFER_SIZE = 13.
- [osd_elements.c](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/osd/osd_elements.c#L940): DISARMED uses tfp_sprintf(element->buff, "DISARMED"); static elementBuff at line 246; warning renderer receives element->buff at line 1718.
- [osd_warnings.c](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/osd/osd_warnings.c#L144): CRASH FLIP SWITCH (17 characters) writes directly to warningText. At lines 272–287 the ESC warning uses a separate 13-byte temporary buffer and 12-character formatting logic. Therefore 12 is not a universal warning cap. The 32-byte element buffer implies at most 31 single-byte characters plus NUL for that buffer, not a guaranteed safe per-message or display limit.
- Literal format strings must not gain percent directives. Preserve all existing formatting and warning semantics.

## Binary observations reported in earlier research (reproduce before use)
DISARMED candidates 0x0805B760 and 0x08062C86; LOW BATTERY 0x08063007; LAND NOW 0x08062FC2; LINK QUALITY 0x08061E90 and 0x08062FB5. Earlier analysis reported raw pointer matches, not verified instruction references. Extra zero bytes are not proof of available storage. Candidate scanner can also match suffixes of longer strings.

## Next investigations
1. Reproduce original HEX analysis and distinguish OSD references from unrelated duplicates using Thumb disassembly, including literal pools and computed addresses.
2. Trace element buffer assignment and display backends; establish per-message limits and clipping.
3. Obtain exact target linker layout and flash reservations; absent HEX bytes are not proof of free flash.
4. Prefer verified in-place DISARMED test first; then investigate relocation only with proven references and reserved storage. No universal relocation or 24/31-character claim yet.
5. Verify byte-level changes, record checksums, address map, format strings, integrity checks and original recovery path. Test on spare FC with props removed.
6. Add regression tests and share results here. Keep export disabled until verification gates are implemented.

## Hardware test log
None confirmed yet.

## Change log
- Initial v0.1 inspector and joint branding.
- v0.2 unlocked plain-text preview fields, including duplicates.
- Shared status document: source-level buffer and ESC formatting findings; no firmware or app changes in this investigation.

## Further character-limit research — 4.5.5
- [osd_elements.c](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/osd/osd_elements.c#L2104): activeElement.buff = elementBuff confirms the 32-byte destination for ordinary foreground elements.
- [displayport_msp.c](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/io/displayport_msp.c#L109): MSP_OSD_MAX_STRING_LENGTH = 30; writeString clamps strlen to 30 before transmission.
- [max7456.c](https://github.com/betaflight/betaflight/blob/4.5.5/src/main/drivers/max7456.c#L502): analog writes stop at CHARS_PER_LINE, so visible length depends on starting column. Digital receiver layout also needs verification.
- 30 ASCII characters is a theoretical MSP transmission ceiling for ordinary direct-rendered messages, not verified binary patch capacity. Keep export disabled; v0.3 now permits extended preview only; no hardware tests performed.

## v0.3 editor update
- Commit 73653b223342a93eb3faf0dce1e20411af0b5ea3: 30-character plain-text preview, original byte budget, live extended-storage indicator, JSON metadata, percent directives excluded from new plain text. Dynamic formats remain locked. Export remains disabled. No browser or hardware test confirmed.

## v0.4 experimental export
- Commit 6230ffc1e824fc1e18159b0a5b4bbce97df73f20 enables exactly one same-length (8 ASCII bytes) DISARMED candidate edit, with explicit bench-test acknowledgement. Preserves original record types and addresses, recomputes changed checksums, reparses output and compares every byte/address. Candidate identity and firmware runtime safety remain unverified. No browser or hardware tests confirmed.
- JSON includes aligned raw pointer candidates for each string; these are not proven code references. Extended relocation/export remains blocked pending target flash layout and disassembly. Earlier export-disabled statements describe previous versions.

- v0.4.1 aligned columns and clarified export eligibility. v0.4.2 hides format placeholders in labels and displays illustrative dynamic values; raw strings preserved in analysis and firmware. Browser testing pending.

## First exported HEX comparison
Both uploaded original and experimental files independently parsed: 397979 bytes, 24886 records each, identical addresses, all checksums valid, one changed record and seven changed bytes. Export at 0x0805B760 changed NOT_DISARMED to NOT_FPSteVe! (suffix false positive); do not flash this export. Standalone DISARMED at 0x08062C86 has preceding and trailing NUL. v0.4.3 requires preceding NUL to conservatively reject suffixes; may miss valid strings. Actual OSD reference and hardware test remain unverified.

## Second export independent binary comparison
Original b5a42002(1).hex versus EXPERIMENTAL (1).hex: both 397979 data bytes, 24886 records, all record checksums valid, identical address sets, exactly one changed record and seven changed bytes. At 0x08062C86 standalone DISARMED becomes FPSteve! (8 bytes), surrounding bytes and NUL preserved. NOT_DISARMED at 0x0805B760 unchanged. Binary comparison passed; actual OSD behavior and hardware safety still unverified. Bench test only on spare FC with props removed and recovery backup.

## Agreed next milestone: v0.5 TEST (planned, not implemented)
FPSteVe approved preparing the UI and validation while awaiting the first spare-FC DISARMED hardware test. Keep current experimental export restrictions intact: one verified candidate, eight printable ASCII bytes, no percent directives, explicit bench-test acknowledgement. Do not unlock other messages or relocation yet.

### Limits and implementation plan
- Betaflight 4.5.5 standard OSD element buffer is 32 bytes including NUL; MSP DisplayPort caps strings at 30 characters; MAX7456 row width is 30. ESC warning formatting has a separate 12-character limit. These are not universal per-message permissions. See upstream osd.h, osd_warnings.h, osd_warnings.c, osd_elements.c, io/displayport_msp.c and drivers/max7456.c at tag 4.5.5.
- Provide up to 30-character previews for ordinary messages, with lower verified per-path limits where applicable; clearly distinguish preview/display limit from original allocated storage and export eligibility. Preserve dynamic format directives and account for worst-case rendered length; keep dynamic exports locked until verified. Do not allow blanking critical warnings.
- Add mandatory visible pre-download verification report: original/output byte counts, intentional and unexpected byte changes, address differences, checksum failures, PASS/FAIL and hardware-unverified notice. Fail closed. Existing export reparses output and compares every mapped byte/address against the intended patch.
- Longer replacements require verified flash/linker layout, reserved-region protection, actual ARM code reference analysis, and safe storage allocation; raw pointers, zero padding and HEX gaps are not proof of safe relocation. Verify each message's OSD-only references and rendering path before unlocking. Test shorter replacements and multiple edits separately, then expand across versions/targets.
- Hardware gate: spare FC, props removed, recovery backup, normal boot/configurator connection, intended DISARMED text, other OSD/config intact, arm/disarm behavior. Binary comparison is not runtime certification. No hardware result reported yet.
- Coordinate with SQ: read this file and latest source before changes, reconcile concurrent commits, update this file after implementation. Prefer grouping changes to reduce Pages deployments. This entry is a plan only; no app changes in this commit.

## v0.4.4 quick validation UI update
Commit 9a2a5bc12db7e02e868c9cf3506b5997466284dc adds slow red pulsing invalid input borders, explanatory red counts, aria-invalid and reduced-motion support. Invalid input is retained rather than silently stripped; export stays gated by existing eight-byte single DISARMED restriction plus explicit validation. Other edited candidates remain preview-only and marked red as export blockers; dynamic fields remain locked. Failed verification shows red status. Browser/deployment and hardware testing not confirmed. No relocation or new export eligibility added.

- v0.4.5: stronger red invalid-field glow and background pulse (0.8s cycle), bold error text; reduced-motion fallback retained. Validation/export logic unchanged. Browser testing pending.


## Actionable handoff for SQ — start here after hardware testing
FPSteVe explicitly wants SQ to be able to kick off the next development steps when SQ reports a successful test, without waiting for FPSteVe to repeat the plan. Read the latest main source and commits first; reconcile any concurrent work. Current baseline is v0.4.5 unless superseded. No hardware pass has been reported at the time of this entry.

### Gate 0 — record the result
If SQ or FPSteVe reports success, record FC target, Betaflight version/build, original and patched firmware identity if available, displayed replacement, normal boot/configurator connection, arm/disarm behavior (props removed), and any unexpected behavior. Distinguish observed results from untested checks. If the report only confirms the text appeared, that is proof of concept, not a blanket runtime safety pass. If the test fails, stop expansion and investigate/recover using the original firmware.

### Phase 1 — v0.5 TEST: start immediately after reported success
1. Create a test branch or isolated test page from latest main; preserve the working baseline. Do not overwrite collaborators' changes.
2. Implement a mandatory visible pre-download verification report with original/output data byte counts, intentional changed bytes, unexpected changes, missing/added addresses, record/checksum validation, and PASS/FAIL. Separate binary integrity from hardware validation. No download on failure; no bypass.
3. Keep the v0.4.5 conspicuous red pulsing invalid-field feedback, explanatory errors and reduced-motion fallback. Revalidate all fields on every edit; retain invalid input visibly instead of silently filtering it. Keep critical warnings nonblank and meaningful.
4. Separate stored byte budget, rendered character limit and export eligibility. 30 ASCII characters is an upper display target for ordinary verified paths, not universal patch capacity. Add regression tests for invalid input, duplicate/suffix matches, corrupted HEX, overlaps, unchanged records and unexpected binary differences.
5. Test shorter DISARMED replacements in place (new NUL, preserve remaining original bytes and verify no references into the affected suffix); verify output independently and bench-test before broadening eligibility.

### Phase 2 — enable other verified in-place messages
Investigate all known candidates against the exact 4.5.5 source and target binary. Identify actual OSD call sites with Thumb disassembly, not merely raw pointer matches or NUL boundaries. Check shared references, destination buffers, formatting, and warning semantics. Build a per-message eligibility table with evidence and byte/render limits. Unlock only individually verified candidates, initially same-length replacements, then verified shorter replacements and multiple simultaneous edits with non-overlapping patch ranges. Keep dynamic formats locked until their exact argument contracts and worst-case output lengths are established. Bench-test representative messages including warnings without flying; preserve original recovery files.

### Phase 3 — longer text / relocation
Investigate target-specific linker layout, flash bounds, reserved config regions, and safe storage allocation. Never assume zero bytes or gaps in HEX are free. Prove all affected references and instruction encoding/range constraints before redirecting any reference. Build relocation as an isolated experimental feature with an explicit allowlist of expected changed addresses and independent post-patch disassembly/byte verification. Test one longer DISARMED replacement first, then expand to other verified paths. Aim for up to 30 rendered ASCII characters where supported, including dynamic values; enforce lower limits where required. Preserve format directives and argument order/types, and protect warning meaning.

### Phase 4 — compatibility and release
Build version/target-specific rules, reject unsupported builds for export, test across additional FCs and Betaflight versions, and promote only tested changes to main. Update version, changelog and this shared MD after each milestone with commits, evidence, test results and outstanding blockers. Report failures honestly; do not claim hardware validation from checksum success. SQ can proceed with implementation and research after the success report, but each new export capability remains gated by its own verification and bench testing.

## Hardware milestone — 2026-11-28
FPSteVe reports that the initial test works. This is a user-reported proof-of-concept success; exact flashed file, displayed text, FC identity, boot/configurator and arm/disarm checks have not been separately confirmed in this report. The agreed Phase 1 v0.5 TEST development may now begin. Preserve current main baseline, coordinate with SQ, implement visible mandatory verification first, and retain existing export restrictions until each new capability is independently verified. No claim of general runtime safety or flight readiness.

## v0.5 TEST prototype
SQ reported initial test fine via FPSteVe. Isolated test/index.html added; main index unchanged. URL https://alfonsogordon.github.io/bf-osd-text-editor/test/ . Adds 1–8 ASCII DISARMED edits restricted by candidate address and original byte/record counts (layout heuristic, not exact build authentication), new NUL with suffix preserved, two-step verification/download, full byte/address comparison and checksum report. Changes invalidate prior verification. Suffix references, exact build identity, browser deployment and hardware remain unverified; do not flash shorter output until independent binary/reference review. Other messages and relocation remain locked.

## v0.5.1 TEST detection investigation
Independently parsed four uploaded HEX files: original and original (1) identical SHA256 585adf9e56948f210ecd31553bb84e9862b2f16d78b7c2e5477de64bcb2e3be0, standalone DISARMED at 0x08062C86 with NUL boundaries. Correct EXPERIMENTAL (1) SHA256 9545ddd07298cb79d03b8693325df8675661c3af09234284a522c63fec872783 contains FPSteve! instead; earlier EXPERIMENTAL contains erroneous NOT_FPSteVe! and must not be flashed. TEST now explains missing DISARMED and recognises the known modified file, and requires exact original SHA256 for export rather than layout heuristic. Browser deployment and shorter-string reference review pending. Main unchanged.

## v0.5.4 TEST — F405 candidate
Uploaded 2026.6.2 GEPRC_TAKER_F405AIO original parsed with valid record checksums, 394316 data bytes, SHA256 c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424. Standalone DISARMED at 0x08065B53; NOT_DISARMED suffix at 0x08061200 excluded. Exact hash/address pair added to TEST 1–8 character gate. Screenshot hash differs. Independent reference review and browser/hardware tests pending; do not flash until reviewed. Main editor unchanged.

## v0.5.5 TEST
FPSteVe reports SQ's uppercase shorter-text test works. Lowercase ASCII now converts to uppercase on input; edited strings restricted to A–Z, digits and spaces, with invalid characters identified and export blocked. This is a conservative provisional font allowlist, not universal font verification. Longer strings remain locked pending verified storage and reference relocation. Next: investigate exact F405 build linker layout and references, then test a nine-character alphanumeric replacement. Main unchanged; deployment/browser testing pending.

## v0.6 TEST — verification stage
FPSteVe confirms SQ's FPV shorter replacement displayed successfully; other runtime checks not separately confirmed. Commit d1234b512a798c0f859c2c2818e0ce1008de3cf3 adds a second HEX parser and independent allowlisted original/modified comparison, including record layout and non-data metadata, exact byte changes, preserved suffix, replacement validation and mandatory pre-download check. Separate two-file verifier available on TEST. Existing 1–8 character gate retained; 16-character target is provisional based on CamBuddy MSP TEXT_LIMIT, not proof of built-in warning capacity. Original F405 HEX not recovered in current file search; exact linker layout and Thumb references still need verification before relocation. No longer export enabled. Browser/deployment and regression testing pending. Main editor untouched. Binary PASS does not certify flight safety.

## F405 relocation investigation — 2026-11-29
Original HEX recovered from mounted conversation files and independently parsed: SHA256 c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424, 394316 bytes, occupied ranges 0x08000000–0x08000187 and 0x08008000–0x080682C3. TEST (4) differs at exactly 0x08065B53–0x08065B56 (DISA -> FPV NUL), no address changes, checksums pass. TEST (3) lowercase fpv plus space differs at five bytes. Original context DISARMED NUL followed immediately by #%d NUL, so no in-place extension. Raw little-endian address occurrences for 0x08065B53 at 0x0803F368 and 0x0805C3B6; raw occurrences of interior address 0x08065B56 at 0x0804438C and 0x0805B694. These are not proven references. Need actual Thumb disassembly and exact linker/config layout; absent HEX addresses are not approved storage. Longer export remains blocked; no editor changes in this investigation.

## Thumb disassembly milestone
Original mounted F405 HEX independently hashed again: c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424, 394316 mapped bytes. LLVM 17 ARM Thumb disassembly via a synthetic ELF wrapper confirms instruction 0x0803F358 LDR r1,[pc,#12] loads literal at 0x0803F368, followed by loading r0 from [r0,#8] and tail branch to 0x08010318. Another actual LDR at 0x080440FA loads r3 from literal 0x0804438C pointing to 0x08065B56 (ARMED suffix). Raw unaligned DISARMED pointer at 0x0805C3B6 appears in repeated 14-byte data structures with RAM and flash pointers; purpose not yet established. Original bytes DISARMED NUL #%d NUL confirm no in-place extension. Existing in-place patches may alter shared suffix; do not treat earlier successful display as full runtime validation. Preserve original string in future relocation and redirect only verified OSD reference; review existing export eligibility. Exact linker layout, table semantics and destination storage remain unresolved. No longer export enabled.


## v0.6.2 TEST relocation dry run
Published TEST-only commit af25a9afe06fa834341fae1725ea775adcdc5490. CI build 24 passed synthetic browser HEX round-trip and reference checks. Local original SHA and 394316 bytes verified; end 0x080682C3, pointers at 0x0803F368 and 0x0804438C match. Exact original browser execution and hardware validation remain outstanding. No relocated HEX download; stable unchanged.
