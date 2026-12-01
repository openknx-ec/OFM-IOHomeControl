# Upstream source and capture alignment

Verified on 2026-11-08: upstream [8680ba4](https://github.com/laberning/home_io_control/commit/8680ba4c8d96a3ca412c6321c3d431622b9b247a), OFM 4f78936, OAM f275a26. The exact baseline OFM workflow 42104201195 and OAM workflow 42104217607 completed successfully. New local results and hardware observations are reported separately.

`test/corpus/upstream_alignment_frames.json` preserves reviewed functional replies from nine original YAML files at that exact upstream commit. Each source has its original URL and SHA-256. `tools/import_upstream_alignment.py` regenerates the selection from the original source checkout and validates it with `--check`. Authentication/key bodies and unreviewed register contents are excluded. Complete published frames are class A; application summaries stay B, text observations C, constructed controller/authentication transcripts S. None of these community captures supplies a verifiable device key or proves an OFM exchange's authentication.

The new RS100 captures still contain zero in the second local-sensor body byte. Upstream accepts other bytes, but no supplied original proves a nonzero variant. OFM retains its strict zero check; auxiliary B9 remains opaque. No lux or irradiance unit follows. The single battery capture is 100; codec bounds 0..100 are protocol validation, not evidence for unobserved discharge levels or a new KNX battery object.

The source archive and raw acquisition metadata are retained privately in `Velocet/Findings/2026-11-08-qualified-sensors-and-atlantic/`. No private key, missing proof bytes, unconfirmed physical effect or newly successful remote CI is inferred from the baseline.

The public importer additionally enforces exact reviewed register widths and factory model names. Weekly schedule bodies and possible/unreviewed trailers remain omitted, even when a source YAML contains them. Originals stay private; the public fixture retains source hashes and omission counts.

### Challenge duration and remaining physical qualification

Source: [upstream timing implementation](https://github.com/laberning/home_io_control/blob/38ac7461548a4dae5d1636735fdbc4a12ba46fa2/components/home_io_control/exchange_engine.cpp).
OFM `answer_us` starts at return from complete packet read and ends at successful RX rearm after the challenge answer. It includes correlation, HMAC, preparation, TX airtime and the observed TxDone; it is invalid until both TxDone and RX rearm succeed. Upstream starts at challenge acceptance, so these timestamps are not interchangeable. Neither clock measures the physical first preamble edge or interrupt edge. Critical logging remains suppressed through RX rearm. The native busy-RX regression is synthetic (S), not a hardware latency measurement.

MOTO1000 still requires a controlled INFO/DEBUG A/B measurement with identical preamble and physical TX/RX observations. No timeout or preamble default changes follow from the combined settings reported in [issue 163](https://github.com/laberning/home_io_control/issues/163).

### Pairing observations and bounded experiments

[Freebox Delta issue 215](https://github.com/laberning/home_io_control/issues/215) describes an atypical destination `00003D`, repeated discovery and no confirmed key transfer on a modified tester. The new synthetic controller regression verifies the existing address-class handling, explicit arming, repeated discovery after 5 s and 90 s, and unchanged key/permanent hub binding. It does not claim to replay an original RF transcript or demonstrate Freebox compatibility. The existing ten-minute extraction timeout and handshake remain unchanged; request unmodified logs and screen confirmation before changing either.

[Tatou issue 199](https://github.com/laberning/home_io_control/issues/199#issuecomment-6694865469): Expert → Recevoir la clé → Discover & Pair, then Autoriser association. Envoyer la clé is a separate explicitly armed extraction experiment; Connexion belongs to Cozytouch and Jumelage initiates typed discovery at `00FFFB`. No confirmed key transfer, reset or unsolicited key push follows from the menu observation.

[RS100 issue 187](https://github.com/laberning/home_io_control/issues/187): test the existing opt-in pairing-on-discovery-RX-channel experiment on hardware; changing LOW_POWER alone was ineffective. [LightVar issue 121](https://github.com/laberning/home_io_control/issues/121): neither changed bandwidth nor 32/48 preamble established a 2W reply. Isolated 1W enrollment remains a hardware experiment. No global PHY or default channel change is justified.

[VELUX speed issue 205](https://github.com/laberning/home_io_control/issues/205): the reported 44.5/26.5/65 s durations are class C observations. The existing main-only diagnostic and tests remain available. New ETS speed presets and Stop/Ventilation/Favorite selections require the specified device-level qualification before release; current project defaults remain unchanged.

### Final upstream recheck

During completion upstream advanced by one commit to [ebd26e7](https://github.com/laberning/home_io_control/commit/ebd26e707762810e631595b766f4ca9ae6b06c65). The exact GitHub compare response is retained privately. Its four changed files defer valid RX/TX frame logging until after challenge transmission; no protocol capture, register, model or RF default changed. OFM already suppresses correlated challenge diagnostics, and this implementation extends suppression through successful RX rearm. The OFM SX1262 driver logs discarded captures rather than valid challenge frames; SX1276 has configuration-time logs. No additional held-frame buffer is needed for this source alignment. Physical latency remains unmeasured.

### Device reports reviewed on 2026-12-01

These are upstream hardware reports, not OpenKNX qualification. Discovery power class and an explicit override remain authoritative; a product name does not select low power.

| Device | Reported evidence | Limit |
|---|---|---|
| Mains RS100 IO | Always-alive roll-call; control and feedback without long wake ([device evidence](https://github.com/laberning/home_io_control/blob/b6b88bbd34c11d8d09f7d57bd8ef5238c2fbe5af/docs/devices/somfy-rs100.md), [virgin pairing](https://github.com/laberning/home_io_control/issues/274#issuecomment-7271496247)) | No remaining travel-time assumption. Favorite store requires explicit per-channel qualification. |
| Solar RS100 IO | Low-power discovery, coarse battery and separate experimental sensor reads ([device evidence](https://github.com/laberning/home_io_control/blob/b6b88bbd34c11d8d09f7d57bd8ef5238c2fbe5af/docs/devices/somfy-rs100.md)) | Mains behavior does not apply; no invented calibrated battery percentage. |
| MAESTRIA+ io vertical screen | Discovery 0x03/0, pairing and position feedback ([report](https://github.com/laberning/home_io_control/issues/270)) | No verified speed distinction or fixed product-name mapping. Requested original sniffs remain unavailable. |
| Izymo on/off | Discovery 0x0F/2 field report ([device evidence](https://github.com/laberning/home_io_control/blob/b6b88bbd34c11d8d09f7d57bd8ef5238c2fbe5af/docs/device-types.md)) | Does not qualify a dimmer or favorite storage. |
| VELUX SSS / KLI313 | 1W operation and 2W pairing without reset, low-power roll-call ([1W](https://github.com/laberning/home_io_control/issues/74#issuecomment-7275788278), [2W](https://github.com/laberning/home_io_control/issues/74#issuecomment-7277118828)) | Reporter GPIO38 workaround applies only to that board. |
| VELUX DSL MK04 / KLI312 | Solar 2W movement, end-of-travel position and battery log ([report](https://github.com/laberning/home_io_control/issues/57#issuecomment-7273412553)) | Application log archived in the field-evidence JSON; physical wake timing and battery calibration unverified. |
| VELUX MSU, FSC PK10, KUX110 | MSU STOP ([report](https://github.com/laberning/home_io_control/issues/95)); FSC 1W and KUX timed cover ([report](https://github.com/laberning/home_io_control/issues/74)) | Timed positions are estimates. KLI312 resting movement failure ([report](https://github.com/laberning/home_io_control/issues/279)) remains unresolved. |
| Alutu / Symphonik | Towel-dryer status and energy observations ([report](https://github.com/laberning/home_io_control/issues/228)) | Unsupported registers can echo earlier values. No Symphonik occupancy inference from Hekla. Boost in Off is not qualified. |

Pairing channel access is qualified for the existing 868.95 MHz opening route only. Native admission tests cover busy and unavailable RSSI, bounded failure, cancellation/restart and continuation on the admitted frequency. They do not prove alternate-channel pairing or resolve the E4E61D collision on hardware. One-way enrollment requires a fresh physical PROG confirmation when its guard is enabled. VELUX diagnostic MAC-trailer parsing remains available, without a new compatibility claim.

The archive `test/corpus/laberning-field-observations-20261130.json` retains source hashes, timestamped application observations and masked authentication headers. It is not a raw RF capture and is never an on-air replay source. The PR269 write and five-motor read captures remain in their separately pinned corpus; the read is unauthenticated, and a store ACK echo does not prove storage. The selective EXECUTE resend records a peer as nonconfirming only after an eligible retransmission was actually sent and still received no closing response. Neither a challenge nor an unconfirmed favorite makes that observation. The original recovery scenario still needs a controlled hardware test.
