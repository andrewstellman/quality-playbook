# Quality Playbook

**Version:** 1.6.1 | **Author:** [Andrew Stellman](https://github.com/andrewstellman) | **License:** Apache 2.0

**Find the bugs that code review misses**

Most code review looks at how the code is written. The Quality Playbook looks at what the code is supposed to do, and whether it does it.

The Quality Playbook explores your codebase and works out the behavioral requirements of your code from two sources: the code itself, and your documentation (specs, issues, chat history, post-mortems). Then it runs a three-pass code review and a multi-model spec audit (the Council of Three) against those requirements. The bugs it turns up are the ones that look correct to anyone who doesn't already know the spec:

- a function that silently returns null instead of throwing
- a duplicate-key check that passes when the first value is null
- sanitization that runs after the branch decision it was supposed to guard

It catches bugs that a thorough adversarial code-review prompt misses. The gson bug in the leaderboard below is one: the adversarial review of the same code, made without the playbook, is in that bug's evidence folder and doesn't report it. Along the way it also builds quality infrastructure that your project keeps, and every later review cycle runs against it:

- derived requirements
- functional and integration tests
- contracts and a coverage matrix
- the code-review, spec-audit, and TDD verification protocols themselves

*And this isn't theoretical! Maintainers have [merged or released fixes for 93 bugs](#merged-bugs-leaderboard) that the Quality Playbook found in the Linux kernel, Javalin, Google's gson, undici, aiohttp, calibre, OpenTelemetry, libarchive, libtiff and 13 other projects. Eight of them now have CVE IDs, and four of those are for Linux kernel fixes.*

## Quick start

**Install** into your project's root directory (pick one):

```bash
npx quality-playbook install --into . --ai-tool claude     # from npm, no global install
pip install quality-playbook && quality-playbook install --into . --ai-tool claude   # from pip
git clone https://github.com/andrewstellman/quality-playbook   # or clone and ask your AI to install it
```

Swap `claude` for `cursor`, `copilot`, `continue`, `codex`, `windsurf`, `cline`, or `aider`. You need Python 3.10 or later on your `PATH`.

**Run** by opening your project in your AI coding tool and telling the agent:

> *"Run the Quality Playbook on this project."*

The agent finds the installed skill on its own and runs the six phases (explore, generate, code review, spec audit, reconcile, verify), pausing after each one until you say "keep going". It writes the results into a `quality/` folder. Start with `quality/BUGS.md`, which lists the bugs it found.

## Merged bugs leaderboard

As of 27 December 2026, maintainers have merged or released fixes for these 93 bugs. Fixes and reports still waiting on maintainers are listed under [Submitted upstream](#submitted-upstream). Seven of the 93 were private security reports, published by the maintainer as advisories once the fix was released. GitHub issued CVEs for two of the addressable advisories: [CVE-2026-126349](https://www.cve.org/CVERecord?id=CVE-2026-126349) (GHSA-539f, credited only to my report) and [CVE-2026-126350](https://www.cve.org/CVERecord?id=CVE-2026-126350) (GHSA-j82w, credited to my report and two independent reporters). Both undici advisories have CVEs, [CVE-2026-138000](https://www.cve.org/CVERecord?id=CVE-2026-138000) and [CVE-2026-139823](https://www.cve.org/CVERecord?id=CVE-2026-139823), and credit me as the reporter. The Linux kernel's CVE team assigned [CVE-2026-99858](https://www.cve.org/CVERecord?id=CVE-2026-99858) to my `nvmet-rdma` fix, which Bryam Vargas had reported first, and [CVE-2026-146103](https://www.cve.org/CVERecord?id=CVE-2026-146103), [CVE-2026-146090](https://www.cve.org/CVERecord?id=CVE-2026-146090) and [CVE-2026-146105](https://www.cve.org/CVERecord?id=CVE-2026-146105) to my `nvme-fc`, `tipc` and `nvme-auth` fixes. Every Linux fix in the table is now in mainline (`torvalds/linux`), and its date is when the maintainer committed it. The full record, including the bugs that were held back, dropped or never filed, is in [`evidence/README.md`](evidence/README.md).

| Project | The bug | Fix | Merged | Evidence |
|---|---|---|---|---|
| Linux kernel, `virtio-pci` | `vp_interrupt()` returned `IRQ_NONE` for a config-change interrupt with no vring work, even though reading the ISR had already consumed it, so the kernel counted those interrupts as spurious | [`93fa0945`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=93fa09455fb1a9624b73d42ac1f83771f4818e80) | 2026-09-07 | [Evidence folder](evidence/virtio-pci-intx/), with the QEMU console logs |
| Linux kernel, `nvmet-rdma` | A wrapping offset check let `nvmet_rdma_map_sgl_inline()` write out of bounds ([CVE-2026-99858](https://www.cve.org/CVERecord?id=CVE-2026-99858); found independently; an earlier report by Bryam Vargas is credited) | [`d1512773`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=d1512773a0d539669440bd9f6d050b8e12923b5f); in v7.4 and stable 7.3.4, 6.18.64, 6.12.118, 6.6.163, 6.1.193, 5.15.226 and 5.10.275 | 2026-10-28 | [Evidence folder](evidence/nvmet-rdma-inline-sgl-oob/) |
| Linux kernel, `zram` | `recompress_store()` silently accepted an unrecognized `type=` value, leaving the pass with no slot filter so it recompressed every slot instead of the intended subset | [`2f529e73`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=2f529e73d72048743b6eaa241da6ac2bcb28099e) | 2026-04-18 | [Evidence folder](evidence/zram-recompress-unknown-type/) and the [patch thread](https://lore.kernel.org/20260407153027.42425-1-astellman@stellman-greene.com) |
| Linux kernel, `nvmet` | ANA group ID 128 was clamped to 0 by `array_index_nospec()` | [`f3c20e42`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=f3c20e42ff5628b93ed0084154cf62082a2157b2) | 2026-11-06 | [Evidence folder](evidence/nvmet-anagrpid/) |
| Linux kernel, `rxe` | Invalidating a type 2 memory window that wasn't bound dereferenced a NULL QP and MR pointer | [`4075ceed`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=4075ceed67949f1b31158b6477570a06da428a17) | 2026-11-22 | [Evidence folder](evidence/rxe-mw-invalidate-unbound/) |
| Linux kernel, `rxe` | `__rxe_odp_mr_copy()` copied each page of an ODP memory region from the start of the page instead of the right offset | [`53598d56`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=53598d569e5509ac2bea5326988a105f5eb7a491) | 2026-11-25 | [Evidence folder](evidence/rxe-odp-mr-copy-offsets/) |
| Linux kernel, `siw` | A user send queue could post kernel-only opcodes, and `SIW_OP_REG_MR` then used a value from user space as a kernel pointer | [`94e81a1f`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=94e81a1f3ffabb388f7d0a9674bb1d3acc067e00) | 2026-11-25 | [Evidence folder](evidence/siw-user-sq-kernel-opcodes/) |
| Linux kernel, `tipc` | `tipc_msg_bundle()` sent the pad bytes between bundled messages to the peer node without zeroing them | [`504e3068`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=504e306886ed0bd970724714640a3193c81c9e70) | 2026-11-25 | [Evidence folder](evidence/tipc-bundle-pad-bytes/) |
| Linux kernel, `rxe` | A FLUSH request on a QP with `max_dest_rd_atomic` 0 wrote through `ZERO_SIZE_PTR` | [`3a4881d7`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=3a4881d7bedff9f6c60d46deed83289443299afc) | 2026-11-26 | [Evidence folder](evidence/rxe-flush-responder-resource/) |
| Linux kernel, `siw` | A zero length tagged WRITE segment that announced more segments let a remote peer panic the host | [`dba1616e`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=dba1616eadfbcd510863e6526d3bfa5022b5c424) | 2026-11-26 | [Evidence folder](evidence/siw-zero-length-write-segment/) |
| Linux kernel, `siw` | `siw_map_mr_sg()` ignored the scatterlist offset, so addresses in the MR resolved to the wrong location | [`1b295d10`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=1b295d105a9bca056dbb70c3835737a691e2bdf7) | 2026-11-26 | [Evidence folder](evidence/siw-map-mr-sg-offset/) |
| Linux kernel, `siw` | A queued zero length RDMA Read Request was answered with the previous work request's data | [`da570e44`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=da570e4488d1973479c1283596c3e29125648630) | 2026-11-26 | [Evidence folder](evidence/siw-zero-length-read-stale-data/) |
| Linux kernel, `rxe` | `rxe_create_mmap_info()` didn't zero `struct mminfo`, so 4 uninitialized pad bytes were copied to user space | [`62d5301a`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=62d5301a7a9271d50259e907a307571849cef56f) | 2026-11-29 | [Evidence folder](evidence/rxe-mmap-info-pad/) |
| Linux kernel, `rxe` | The responder's MR wasn't released when the receive CQ overflowed | [`a8671ee9`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=a8671ee9bde18105775c2307bc71b0933bd24ed4) | 2026-11-29 | evidence to follow |
| Linux kernel, `nvme-auth` | A reused DH group skipped the DH value length checks ([CVE-2026-146105](https://www.cve.org/CVERecord?id=CVE-2026-146105)) | [`5cce1212`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=5cce12122887aec39b5b9d289cd058c8c5ca2d16); in v7.4 and stable 7.3.9, 6.18.68, 6.12.122, 6.6.165 and 6.1.195 | 2026-11-30 | evidence to follow |
| Linux kernel, `nvme-fc` | A host-aborted Identify ioctl returned an uninitialized result ([CVE-2026-146103](https://www.cve.org/CVERecord?id=CVE-2026-146103)) | [`d6beb007`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=d6beb0073327394bce5777bcb6c7583f9e91714c); in v7.4 and stable 7.3.9, 6.18.68, 6.12.122, 6.6.165 and 6.1.195 | 2026-11-30 | evidence to follow |
| Linux kernel, `tipc` | When failover tunnelling stopped early, the tunnel packets already built were leaked ([CVE-2026-146090](https://www.cve.org/CVERecord?id=CVE-2026-146090)) | [`1ad5ef48`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=1ad5ef488d42320cdec2cdaeef1ea4741c3207d6); in v7.4 and stable 7.3.9, 6.18.68, 6.12.122, 6.6.165 and 6.1.195 | 2026-12-01 | evidence to follow |
| Linux kernel, `siw` | An MPA reply too short for the IRD/ORD block wasn't rejected | [`d0249cf2`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=d0249cf2185a0cf8f1ef9378423599942f7b7a1f) | 2026-12-01 | evidence to follow |
| Linux kernel, `siw` | NULL dereference when a disconnect races the RTR callback | [`068e263f`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=068e263fb4aeaa12c02605af5446956d3d33e8b8) | 2026-12-01 | evidence to follow |
| Linux kernel, `siw` | An outstanding RDMA READ wasn't flushed on CLOSING or TERMINATE to ERROR | [`eac80b6c`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=eac80b6c55caf581ba8ac3206d3522e28eccc94a) | 2026-12-02 | evidence to follow |
| Linux kernel, `rxe` | MR copy and flush chunks crossed MR pages on 64 KiB-page kernels | [`6e7e8305`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=6e7e8305f4d2abbb7e6207d1590645c0b0d915f4) | 2026-12-03 | evidence to follow |
| Linux kernel, `nvme-hwmon` | Writing a temperature threshold converted it to kelvins before clamping it, so writing `LONG_MAX` to `temp1_max` programmed 0 K on an emulated NVMe controller | [`d647c980`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=d647c9807cc0b0d3ae6fc4258ee473bb326603a7) | 2026-12-03 | evidence to follow |
| Linux kernel, `nvme-fabrics` | `nr_write_queues` and `nr_poll_queues` weren't limited when the connect options were parsed, so large values wrapped the queue count and nvme-tcp created more I/O queues than it had allocated | [`fa33a797`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=fa33a7974837c0504dd3afd633f0c2bf1aa559e8) | 2026-12-08 | evidence to follow |
| Linux kernel, `sctp` | `sctp_cmd_process_operr()` read the chunk type from an Unrecognized Chunk error cause without checking that the cause was long enough to hold a chunk header | [`e3f6140f`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=e3f6140fe693da61091a2869f6fc4746370a2c64) | 2026-12-08 | evidence to follow |
| Linux kernel, `siw` | `siw_copy_inline_sgl()` added up inline SGE lengths in an `int` that could wrap, so the size check passed and `memcpy()` copied more than the send queue entry's inline area holds | [`3ac5d07d`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=3ac5d07d598bef75a159002960a734bfd77f17c8) | 2026-12-08 | evidence to follow |
| Linux kernel, `mctp` | `mctp_key_alloc()` called `sock_hold()` on a socket whose last reference a concurrent close had already dropped | [`46b964bc`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=46b964bceeb4b7e1544ebd0315145dcc780c7b6e), with a KUnit test in [`e03681c9`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=e03681c922dacf6b7fa0d0720158a13c3af9d9f0) | 2026-12-10 | evidence to follow |
| Linux kernel, `mctp` | An unconnected socket and a socket connected to `MCTP_ADDR_ANY` could both bind the same network, local EID and type | [`c10eb838`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=c10eb8383b6329faa947767c44a836471b77bf87) | 2026-12-11 | evidence to follow |
| Linux kernel, `nvmet` | On a write-through block device, a Flush with 4 KiB of data completed before its data length was checked, and NVMe/TCP returned the buffer to the host | [`1a8e04f7`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=1a8e04f78021234d75d85f6688f96a1f0e74cf6b) | 2026-12-14 | evidence to follow |
| Linux kernel, `nvmet-pci-epf` | The queue ID checks accepted IDs up to the original maximum after queue allocation was capped, so a Create I/O SQ or CQ command could index past the allocated arrays | [`3e77599a`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=3e77599ab27830de8254ae9cb5ef6baea7553e88) | 2026-12-14 | evidence to follow |
| Linux kernel, `nvmet-auth` | `nvmet_auth_reply()` accepted a host challenge (C2) equal to the controller's own challenge (C1) | [`fdf85c58`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=fdf85c584c0a67b670b81d7c1ee98bfa36309def) | 2026-12-14 | evidence to follow |
| Linux kernel, `nvmet` | `nvmet_execute_prop_get()` returned CAP before an admin queue that required authentication had authenticated | [`2164126f`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=2164126fc569a1e2439e136abd73d329fd35002b) | 2026-12-14 | evidence to follow |
| Linux kernel, `nvmet` | Changing a port's transport type after setting TLS cleared SECTYPE but left TREQ set, so discovery said TLS was required while the port accepted plaintext | [`8cc1b4cc`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=8cc1b4cc02c8aa0e4af9d1f87bd64a31bf13ae39) | 2026-12-14 | evidence to follow |
| Linux kernel, `nvmet-rdma` | `nvmet_rdma_map_sgl_inline()` accepted inline data on an admin queue, which has no inline pages, so an admin Connect faulted during the data copy | [`103bc807`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=103bc807651218dfc831b096c7fca3b34d358ace) | 2026-12-14 | evidence to follow |
| Linux kernel, `iwcm` | BUG at iwcm.c:966 on a CLOSE before passive establishment | [`5c29a162`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=5c29a162aa5feee481edc58a0405ebacd7d38a47) | 2026-12-15 | evidence to follow |
| Google `gson` | gson silently accepted duplicate keys when the first value was `null` | [#3006](https://github.com/google/gson/pull/3006) | 2026-04-05 | [Evidence folder](evidence/gson-map-duplicate-null-key/) |
| `libarchive` | The cpio `bin` and `pwb` writers stored the uid and gid in 16 bits without a range check, so a file owned by uid 65536 was archived as owned by uid 0, with no error or warning | [#3873](https://github.com/libarchive/libarchive/pull/3873) | 2026-11-21 | [Evidence folder](evidence/libarchive-cpio-bin-uid-range/) |
| aio-libs `aiohttp` | `StreamReader.readuntil()` missed a separator of two or more bytes when it was split across chunks, so it returned too much data or kept waiting | [#13870](https://github.com/aio-libs/aiohttp/pull/13870), backported to 3.15 and 3.14 | 2026-10-02 | [Evidence folder](evidence/aiohttp-readuntil-split-separator/) |
| `calibre` | The content server returned a 500 instead of a 404 for a malformed hex id in an OPDS feed URL | [#3310](https://github.com/kovidgoyal/calibre/pull/3310) | 2026-09-29 | [Evidence folder](evidence/calibre-opds-navcatalog/) |
| OpenTelemetry Java instrumentation | The `Forwarded` host extractor recorded "[2001" as the host for a bracketed IPv6 address | [#20393](https://github.com/open-telemetry/opentelemetry-java-instrumentation/pull/20393) | 2026-10-16 | [Evidence folder](evidence/otel-java-forwarded-host-ipv6/) |
| OpenTelemetry Java instrumentation | `UrlParser` recorded `server.address` as "[" for a bracketed IPv6 address | [#20320](https://github.com/open-telemetry/opentelemetry-java-instrumentation/pull/20320) | 2026-10-16 | [Evidence folder](evidence/otel-java-urlparser-ipv6/) |
| adonisjs `http-server` | The `uuid` route matcher accepted letters that are not hex digits | [#144](https://github.com/adonisjs/http-server/pull/144) | 2026-10-14 | [Evidence folder](evidence/adonis-uuid-matcher/) |
| python-poetry `tomlkit` | Arithmetic on a float written with an explicit sign wrote a negative-zero result as `+-0.0`, which tomlkit itself then rejected | [#629](https://github.com/python-poetry/tomlkit/pull/629) | 2026-10-12 | [Evidence folder](evidence/tomlkit-float-negative-zero-sign/) |
| python-poetry `tomlkit` | `parse()` raised `RecursionError` on a valid document whose dotted key was within the nesting limit (reported as an issue; another contributor wrote the fix) | [#716](https://github.com/python-poetry/tomlkit/pull/716), fixing [issue #714](https://github.com/python-poetry/tomlkit/issues/714) | 2026-11-22 | [Evidence folder](evidence/tomlkit-dotted-key-recursion/) |
| harrisiirak `cron-parser` | String dates in the RFC 850 and asctime HTTP formats threw "unhandled timestamp", although cron-parser's README lists HTTP dates as supported | [#455](https://github.com/harrisiirak/cron-parser/pull/455) | 2026-10-11 | [Evidence folder](evidence/cron-parser-http-date-formats/) |
| bradymholt `cRonstrue` | A list with a plain first value and a step printed "At 09:00 AMonly on Friday and , every 2 days of the week" | [#423](https://github.com/bradymholt/cRonstrue/pull/423) | 2026-10-20 | [Evidence folder](evidence/cronstrue-list-step-separator/) |
| sporkmonger `addressable` | `route_from` returned an empty string when only the base URI had a query | [#623](https://github.com/sporkmonger/addressable/pull/623) | 2026-10-31 | [Evidence folder](evidence/addressable-route-from-base-query/) |
| sporkmonger `addressable` | The pure-Ruby `to_ascii` skipped the characters nameprep removes, such as a zero width joiner | [#703](https://github.com/sporkmonger/addressable/pull/703) | 2026-11-21 | [Evidence folder](evidence/addressable-pure-idna-nameprep/) |
| sporkmonger `addressable` | `display_uri` showed hosts containing bidi and invisible characters decoded from Punycode, so a host could be made to look like a different one (security advisory, low) | [GHSA-539f](https://github.com/sporkmonger/addressable/security/advisories/GHSA-539f-xcgw-2gjg) ([CVE-2026-126349](https://www.cve.org/CVERecord?id=CVE-2026-126349)), fixed in 2.9.1 | 2026-10-30 | [Evidence folder](evidence/addressable-display-uri-bidi/) |
| sporkmonger `addressable` | `display_uri` decoded a host label containing U+3002 IDEOGRAPHIC FULL STOP, so the displayed host showed a label boundary that isn't in the real host (security advisory, low) | [GHSA-x378](https://github.com/sporkmonger/addressable/security/advisories/GHSA-x378-rg7m-2c49), fixed in 2.10.0 | 2026-11-23 | [Evidence folder](evidence/addressable-display-uri-bidi/) |
| sporkmonger `addressable` | `Template#match` still backtracked exponentially for `{/var*}`, `{.var*}` and `{;var*}` after the 2.9.0 ReDoS fix (security advisory, moderate; two other reporters found overlapping cases) | [GHSA-j82w](https://github.com/sporkmonger/addressable/security/advisories/GHSA-j82w-28jv-3pmj) ([CVE-2026-126350](https://www.cve.org/CVERecord?id=CVE-2026-126350)), fixed in 2.9.1 | 2026-10-30 | [Evidence folder](evidence/addressable-template-explode-redos/) |
| harrisiirak `cron-parser` | A crontab line or variable named `__proto__` replaced the prototype of `CronFileParser`'s `errors` and `variables` result objects instead of being stored as an entry (security advisory, low) | [GHSA-vh7f](https://github.com/harrisiirak/cron-parser/security/advisories/GHSA-vh7f-3c46-hfp3), fixed in 5.10.3 by [#461](https://github.com/harrisiirak/cron-parser/pull/461) | 2026-10-31 | [Evidence folder](evidence/cron-parser-proto-crontab-key/) |
| `javalin` | A percent-encoded or double-slash path served a static file without running the path-scoped before-handler that guards it | [#2665](https://github.com/javalin/javalin/pull/2665), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-static-encoded-path-before-handler/) |
| `javalin` | `BasicAuthPlugin` let every request through when no username and password were configured | [#2666](https://github.com/javalin/javalin/pull/2666), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-basicauth-unset-credentials/) |
| `javalin` | A HEAD request answered by a GET route was not checked against the GET route's roles | [#2668](https://github.com/javalin/javalin/pull/2668), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-head-bypasses-get-roles/) |
| `javalin` | `HttpResponseException` messages were returned unescaped as `text/html` | [#2669](https://github.com/javalin/javalin/pull/2669), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-exception-message-html-xss/) |
| `javalin` | A carriage return in a server-sent-events comment could start a new event field | [#2670](https://github.com/javalin/javalin/pull/2670), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-sse-comment-cr-injection/) |
| `javalin` | Basic auth credentials were ignored unless the scheme was spelled exactly `Basic` | [#2671](https://github.com/javalin/javalin/pull/2671), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-basicauth-scheme-case/) |
| `javalin` | The lowercase-path redirect dropped the context path | [#2660](https://github.com/javalin/javalin/pull/2660), released in 7.2.4 | 2026-10-22 | [Evidence folder](evidence/javalin-lowercase-redirect-contextpath/) |
| `javalin` | A static `hostedPath` was matched as a string prefix, so files were served at sibling URLs without their before-handler | [#2672](https://github.com/javalin/javalin/pull/2672), released in 7.2.4 | 2026-10-23 | [Evidence folder](evidence/javalin-static-hostedpath-prefix/) |
| `javalin` | The precompression cache was shared across static-file configs, so one config's file could be served for another's | [#2673](https://github.com/javalin/javalin/pull/2673), released in 7.2.4 | 2026-10-23 | [Evidence folder](evidence/javalin-precompress-cache-shared/) |
| `javalin` | Any request with a `Sec-WebSocket-Version` header created an HTTP session that never expired | [#2674](https://github.com/javalin/javalin/pull/2674), released in 7.2.4 | 2026-10-23 | [Evidence folder](evidence/javalin-ws-upgrade-creates-session/) |
| `javalin` | `UploadedFile.filename()` kept directory components such as `../` from the client | [#2675](https://github.com/javalin/javalin/pull/2675), released in 7.2.4 | 2026-10-23 | [Evidence folder](evidence/javalin-upload-filename-directory/) |
| `javalin` | A `ctx.redirect()` in `wsBeforeUpgrade` didn't stop the WebSocket upgrade | [#2703](https://github.com/javalin/javalin/pull/2703) | 2026-11-23 | evidence to follow |
| `javalin` | `SslRedirectPlugin` rewrote every "http" in the URL, and missed `X-Forwarded-Proto` values like `HTTP` or `http, https` | [#2705](https://github.com/javalin/javalin/pull/2705) | 2026-11-23 | evidence to follow |
| `javalin` | Reading or clearing session attributes created a session for every anonymous request | [#2706](https://github.com/javalin/javalin/pull/2706) | 2026-11-23 | evidence to follow |
| `javalin` | Request methods named after internal handler types (`BEFORE`, `AFTER`) were routed as endpoints | [#2708](https://github.com/javalin/javalin/pull/2708) | 2026-11-23 | evidence to follow |
| `javalin` | `removeCookie()` couldn't delete a `__Host-` or `__Secure-` cookie because the deletion lacked `Secure` | [#2709](https://github.com/javalin/javalin/pull/2709) | 2026-11-23 | evidence to follow |
| `javalin` | Binary WebSocket handlers got a buffer Jetty reuses, so kept data was lost | [#2710](https://github.com/javalin/javalin/pull/2710) | 2026-11-23 | evidence to follow |
| `javalin` | A shared `ValidationError` was mutated per failure, so concurrent requests could see each other's input | [#2712](https://github.com/javalin/javalin/pull/2712) | 2026-11-23 | evidence to follow |
| `javalin` | `spaRoot` paths were matched by string prefix, so `/administrator` was served past a `before("/admin/*")` guard | [#2713](https://github.com/javalin/javalin/pull/2713) | 2026-11-23 | evidence to follow |
| `javalin` | `GlobalHeadersPlugin` headers were missing when an earlier before handler threw or redirected | [#2714](https://github.com/javalin/javalin/pull/2714) | 2026-11-23 | evidence to follow |
| `javalin` | The Jetty-free static handler left file descriptors open for every classpath file request | [#2711](https://github.com/javalin/javalin/pull/2711) | 2026-11-24 | evidence to follow |
| `javalin` | For a HEAD request answered by a GET-only route, `beforeMatched` handlers got no matched endpoint and empty path params | [#2726](https://github.com/javalin/javalin/pull/2726) | 2026-11-29 | evidence to follow |
| `javalin` | `RateLimitPlugin` let the first request through when the limit was zero | [#2727](https://github.com/javalin/javalin/pull/2727) | 2026-11-29 | evidence to follow |
| `javalin` | `xFrameOptions(domain)` wrote `allow-from:` with a colon instead of `ALLOW-FROM` with a space | [#2728](https://github.com/javalin/javalin/pull/2728) | 2026-11-29 | evidence to follow |
| `libtiff` | The WebP encoder didn't refuse `PlanarConfig=Separate` | [!1035](https://gitlab.com/libtiff/libtiff/-/merge_requests/1035), merged via [!1052](https://gitlab.com/libtiff/libtiff/-/merge_requests/1052) | 2026-11-29 | evidence to follow |
| WebReflection `flatted` | The Go `Parse` panicked on an out-of-range reference index (security advisory, moderate) | [GHSA-437v](https://github.com/WebReflection/flatted/security/advisories/GHSA-437v-hc68-7fcr), fixed by [#111](https://github.com/WebReflection/flatted/pull/111) | 2026-11-30 | evidence to follow |
| nodejs `undici` | Resuming a retried request whose headers were an array of tuples threw an unhandled exception (security advisory, high; the maintainer wrote the fix) | [GHSA-4232](https://github.com/nodejs/undici/security/advisories/GHSA-4232-7jh5-4qqf) ([CVE-2026-138000](https://www.cve.org/CVERecord?id=CVE-2026-138000)), fixed in 8.14.1 | 2026-12-04 | evidence to follow |
| nodejs `undici` | The cache interceptor's cache key ignored an explicit `Host` header, so a response could be cached and served for a different host (security advisory, moderate; the maintainer wrote the fix) | [GHSA-g489](https://github.com/nodejs/undici/security/advisories/GHSA-g489-q6j6-rh55) ([CVE-2026-139823](https://www.cve.org/CVERecord?id=CVE-2026-139823)), fixed in 7.30.4 and 8.14.1 | 2026-12-04 | evidence to follow |
| adonisjs `http-server` | `download()` sent `Content-Type: false` for a file with no extension (reported privately; the maintainer wrote the fix) | [v9.4.1](https://github.com/adonisjs/http-server/releases/tag/v9.4.1) | 2026-12-04 | evidence to follow |
| `libtiff` | For custom fields registered without a set/get type, such as a three-value SHORT field with `TIFF_SPP`, `TIFFSetField()` stored one byte per value, so reading or writing the values overread the allocation | [!1076](https://gitlab.com/libtiff/libtiff/-/merge_requests/1076), fixing [#1041](https://gitlab.com/libtiff/libtiff/-/work_items/1041) | 2026-12-06 | evidence to follow |
| pypa `packaging` | `platform_tags()` didn't recognize `iPadOS`, so it fell back to the generic platform tag | [#1610](https://github.com/pypa/packaging/pull/1610) | 2026-12-07 | evidence to follow |
| RubyMoney `money` | Dividing a subclass of `Money` by a plain `Money` returned a `Money` instead of a `Float` | [#1237](https://github.com/RubyMoney/money/pull/1237) | 2026-12-11 | [Evidence folder](evidence/money-subclass-money-ratio/) |
| markedjs `marked` | A backslash before non-ASCII punctuation was removed in link destinations, link titles and fenced code info strings, though CommonMark treats a backslash as an escape only before ASCII punctuation | [#4327](https://github.com/markedjs/marked/pull/4327) | 2026-12-15 | evidence to follow |
| markedjs `marked` | With `pedantic: true` and `gfm: true`, task list items still rendered checkboxes, though the docs said `pedantic` overrides `gfm` (fixed in the docs, which now say to set `gfm: false`) | [#4328](https://github.com/markedjs/marked/pull/4328) | 2026-12-15 | evidence to follow |
| goshs-labs `goshs` | A failed login to a directory protected by an ACL wrote the 401 response twice and logged two errors | [#397](https://github.com/goshs-labs/goshs/pull/397) | 2026-12-18 | evidence to follow |
| `libarchive` | The shar writer skipped `mkdir -p` for a directory whose name was a string prefix of the last directory it created, so `src/lib` after `src/libfoo` was never created | [#4012](https://github.com/libarchive/libarchive/pull/4012) | 2026-12-19 | evidence to follow |
| harrisiirak `cron-parser` | With `hashSeed: ''`, each parse of an `H` expression gave a different schedule, though the README says the same seed gives the same jitter | [#500](https://github.com/harrisiirak/cron-parser/pull/500) | 2026-12-20 | evidence to follow |
| nicolargo `glances` | The Docker container CPU stats raised `ZeroDivisionError` when two snapshots had the same `system_cpu_usage` | [#3942](https://github.com/nicolargo/glances/pull/3942) | 2026-12-20 | evidence to follow |
| goshs-labs `goshs` | `ShareHandler` never closed the shared file, so each download left a file descriptor open | [#398](https://github.com/goshs-labs/goshs/pull/398) | 2026-12-21 | evidence to follow |
| adonisjs `http-server` | `ExceptionHandler.report()` didn't await an error's own async `report()` method, so its rejection went unhandled | [#166](https://github.com/adonisjs/http-server/pull/166), merged via the maintainer's [#167](https://github.com/adonisjs/http-server/pull/167) | 2026-12-22 | evidence to follow |
| MervinPraison `PraisonAI` | `OIDCDiscovery.discover()` only logged a warning when the metadata's `issuer` didn't match the requested issuer, then cached and returned the metadata | [#7845](https://github.com/MervinPraison/PraisonAI/pull/7845), merged via the maintainer's [#8040](https://github.com/MervinPraison/PraisonAI/pull/8040) | 2026-12-24 | evidence to follow |
| wanasit `chrono` | With a reference timezone that differs from the system's, "this month", "last night" and dates without a year used the system timezone's calendar | [#670](https://github.com/wanasit/chrono/pull/670) | 2026-12-27 | [Evidence folder](evidence/chrono-ref-timezone-calendar/) |

*Open-source maintainers are drowning in AI-generated pull requests right now, and I have no intention of adding to that pile. The playbook's agents reproduced each of these bugs and drafted the patches, but before anything went upstream I read the code, checked that each regression test failed without the fix and passed with it, and checked the output against the finding. For the virtio bug that meant booting a patched kernel under QEMU. Every patch and pull request I sent says that AI was involved, except the zram patch, which went in before I started requiring that. Some maintainers dropped that line from the commit message when they applied the patch, and a few of these fixes were written by the maintainers themselves.*

*Every bug in this table and the next has a record in this repository, which the evidence column links to: the reproduction logs, the patch as sent, and (for all but virtio, zram and gson, which came before I added that step) the review that preceded submission. The gson and zram records are the raw run output, recovered from a backup after the fact; each folder's `NOTE.md` says what is and is not there.*

## Contents

- [Quick start](#quick-start)
- [Merged bugs leaderboard](#merged-bugs-leaderboard)
- [How to install the Quality Playbook](#how-to-install-the-quality-playbook)
- [How to run the Quality Playbook](#how-to-run-the-quality-playbook)
- [Need help? Just ask your AI](#need-help-just-ask-your-ai)
- [Running the playbook](#running-the-playbook)
- [What the playbook produces](#what-the-playbook-produces)
- [How it works](#how-it-works)
- [Want to learn more?](#want-to-learn-more)
- [Submitted upstream](#submitted-upstream)
- [Recent releases](#recent-releases)
- [Running across many repos with arunner](#running-across-many-repos-with-arunner)
- [Repository structure](#repository-structure)
- [How I improve the playbook](#how-i-improve-the-playbook)
- [Context](#context)
- [License](#license)
- [Patent notice](#patent-notice)

## How to install the Quality Playbook

**The fastest way to install is from npm or pip.** From your project's root directory, run one of these:

```bash
# From npm, no global install:
npx quality-playbook install --into . --ai-tool <tool>

# From pip / uvx / pipx (Python 3.10+):
uvx quality-playbook install --into . --ai-tool <tool>           # one-shot, no global install
pipx run quality-playbook install --into . --ai-tool <tool>
pip install quality-playbook && quality-playbook install --into . --ai-tool <tool>
```

`<tool>` is one of `claude`, `cursor`, `copilot`, `continue`, `codex`, `windsurf`, `cline`, or `aider`. The skill installs into `.<tool>/skills/quality-playbook/` (or `.github/skills/quality-playbook/` for `copilot`). These commands install it for Claude Code, Cursor and GitHub Copilot:

```bash
npx quality-playbook install --into . --ai-tool claude       # Claude Code
npx quality-playbook install --into . --ai-tool cursor       # Cursor
npx quality-playbook install --into . --ai-tool copilot      # GitHub Copilot
```

**You can also install the Quality Playbook (QPB) from the Claude Code plugin marketplace.** If you use Claude Code, the first command below adds the marketplace and the second installs QPB from it:

```
/plugin marketplace add https://github.com/andrewstellman/quality-playbook
/plugin install quality-playbook
```

Use the full `https://` URL, because the shorthand `github.com/...` form makes Claude Code attempt an SSH clone, which fails on machines without a GitHub SSH key configured.

After you install it this way, the agent finds the QPB skill in any project you open with Claude Code, so you don't need to run `quality-playbook install --into ...`. When a new QPB version ships, run `/plugin marketplace update` and then install it again.

To work from a local checkout of QPB (for example, to test a fork), use `--plugin-dir` instead of the marketplace:

```
claude --plugin-dir /path/to/quality-playbook/plugins/quality-playbook
```

The `--plugin-dir` argument takes an absolute path to the plugin directory inside the QPB clone, and it loads the plugin for that Claude Code session only.

**You can also ask your AI coding tool to install it from a clone of this repo.**

1. **Clone this repo** somewhere on your machine (for example, `git clone https://github.com/andrewstellman/quality-playbook ~/quality-playbook`). You can install into any number of projects from one clone.

2. **Open your target project** in Claude Code, Cursor, GitHub Copilot, Windsurf, Continue, or another AI coding tool.

3. **Ask the AI to install it.** You can say something like this:

   > *"Install the Quality Playbook into this project from `~/quality-playbook`."*

   The agent reads [`AGENTS.md`](AGENTS.md), figures out which install location your tool uses, and runs the installer.

If you'd rather install by hand or run the script yourself, load [`ai_context/TOOLKIT.md`](ai_context/TOOLKIT.md) into your AI tool (there's more about that file under [Need help?](#need-help-just-ask-your-ai) below) and ask it: *"Read TOOLKIT.md. How do I install the skill manually or via the `bin/install_skill.py` script directly?"*

**Prerequisite:** You need Python 3.10 or later on your `PATH`. The npm package is a thin shim over the same Python installer, so `npx` needs Python 3.10 too.

**The playbook finds more bugs when you give it documentation.** It reads written specs, design docs, GitHub or Jira issues from real users, chat history, and post-mortems, and from those it works out what your code is *supposed* to do. Without documentation it still runs from the source tree alone, but it finds fewer bugs. Put everything you have into a `reference_docs/` directory at the project root.

**One prompt gathers the documentation for you.** Copy [`references/DOC_GATHERING_PROMPT.md`](references/DOC_GATHERING_PROMPT.md) into your AI coding tool with your project open, and run it. The agent confirms which project you mean, then collects the project's docs, issues, and advisories into `reference_docs/`.

## How to run the Quality Playbook

Open your project in your AI coding tool (Claude Code, Cursor, GitHub Copilot, Windsurf, Continue, etc.) and tell the agent:

> *"Run the Quality Playbook on this project."*

That one line is enough, because once the skill is installed the agent finds it on its own; you don't have to open or point at `SKILL.md` or any other file. The agent runs the six phases, pausing after each one until you say *"keep going"*, and writes the results into a `quality/` folder in your project.

A full six-phase run takes a while and uses a lot of tokens. To spread it across sessions, for example to stay inside a daily token budget, tell the agent to run only some of the phases:

> *"Run phases 1 to 3 of the Quality Playbook on this project."*

Then, in a later session:

> *"Continue the Quality Playbook from phase 4."*

When the run finishes, the `quality/` folder contains:

```
quality/
├── BUGS.md                  ← consolidated bug report with spec basis (start here)
├── REQUIREMENTS.md          ← behavioral requirements derived from your code + docs
├── EXPLORATION.md           ← Phase 1 findings: patterns explored, files tagged
├── QUALITY.md               ← quality constitution for your codebase
├── CONTRACTS.md             ← extracted behavioral contracts
├── COVERAGE_MATRIX.md       ← contract-to-requirement traceability
├── COMPLETENESS_REPORT.md   ← final gate report with post-reconciliation verdict
├── PROGRESS.md              ← phase checkpoint log + cumulative bug tracker
├── test_functional.py       ← functional tests traced to requirements
├── test_regression.py       ← regression tests for confirmed bugs
├── writeups/                ← per-bug detailed writeups with patches (BUG-NNN.md)
├── patches/                 ← fix and regression-test patches
├── code_reviews/            ← three-pass code review output
├── spec_audits/             ← Council of Three auditor reports + triage
└── results/                 ← TDD red/green logs, integration results, gate log
```

Start with `BUGS.md` for the headline findings. Then read `REQUIREMENTS.md`, the playbook's account of what your code is supposed to do, which includes requirements it derived from issues and docs you may not have known about. The bugs it reports come from the gap between what `REQUIREMENTS.md` says and what your code does.

## Need help? Just ask your AI

The rest of this README covers the playbook's phases and output files, but the easiest way to get answers is to **download one file, attach it to your favorite AI chatbot, and ask it whatever you want to know.**

The file is [`ai_context/TOOLKIT.md`](https://github.com/andrewstellman/quality-playbook/blob/main/ai_context/TOOLKIT.md). It's a single Markdown document that explains the Quality Playbook, written so that an AI assistant can read it and answer your questions about the playbook.

Open a chat in whatever AI tool you use, attach `TOOLKIT.md`, and tell it:

> "Read TOOLKIT.md. Now you're an expert in the Quality Playbook."

<a href="https://chatgpt.com/share/69f78fc3-186c-83ea-9be6-70866b88db82"><img src="images/chatgpt-toolkit.png" alt="ChatGPT with TOOLKIT.md attached" width="1000"></a>

Then ask it anything, from how to set the playbook up to why your run found only one bug. The [Want to learn more?](#want-to-learn-more) section below has example prompts.

[This ChatGPT conversation](https://chatgpt.com/share/69f78fc3-186c-83ea-9be6-70866b88db82) shows what that looks like, and it works the same way in other AI tools.

## Running the playbook

The playbook runs in **six phases**, each in its own context window. After each phase, say *"keep going"* to continue.

| Phase | Purpose |
|-------|---------|
| 1. Explore | The agent reads the code, tests, config, specs, commit history, and `reference_docs/` if it's there, to work out both what the code does and what it's supposed to do. |
| 2. Generate | A five-stage pipeline derives the behavioral requirements, then generates the functional and integration tests, the code-review, spec-audit and TDD protocols, and the quality constitution. |
| 3. Code review | Three-pass review: structural, requirement verification, cross-requirement consistency. Each confirmed bug gets a regression test. |
| 4. Spec audit | Three independent AI models audit the code against the requirements (the Council of Three). Triage uses verification probes ("is this actually true?"), and the models don't vote. |
| 5. Reconciliation | Every bug from the code review and the spec audit is tracked, and either gets a regression test or is explicitly exempted. |
| 6. Verify | 45 self-check benchmarks validate generated artifacts. Final gate: GATE PASSED / GATE PASSED WITH CLEANUP NEEDED / GATE PASSED WITH DECISIONS NEEDED / GATE FAILED. |

After Phase 6 the agent presents a summary of the results and a menu of next steps (`SKILL.md` calls this Phase 7). Since v1.6.1 it can also prepare an upstream submission for one confirmed bug at a time: a policy check, confirmation, a fix, a blind review panel and a draft PR. It never submits anything itself.

After the first six-phase run (the baseline), you can run four **iteration** strategies in order: gap, unfiltered, parity, and adversarial. Each strategy looks for different classes of bug, and running all four typically adds 40 to 60 percent more confirmed bugs on top of the baseline. Say *"Run the next iteration using the gap strategy"* to begin.

After you fix bugs, say *"recheck"*. Recheck mode checks your fixes against the existing bug report without re-running the full pipeline, and takes 2 to 10 minutes.

To run the playbook autonomously or in CI, use the prompt under *Running autonomously or in CI* in [Want to learn more?](#want-to-learn-more) below, or the orchestrator agent in `plugins/quality-playbook/skills/quality-playbook/agents/quality-playbook.agent.md`.

### Run time and token use

A full baseline run takes hours and uses a large share of a daily or weekly quota on most providers. One measured example: the run on Javalin (about 13,000 lines of non-test Kotlin and Java) on 29 and 30 September 2026, with QPB 1.6.0 on Claude Opus 5.5, took about 24 hours from start to finish and used the equivalent of about $94 at API prices. That run found the Javalin bugs in the leaderboard above.

For multi-repo benchmark work, see [`harness_plans/`](harness_plans/) for parallel-pool plan formats and `docs/design/QPB_Test_Harness_*.md` for the harness internals.

### Known limitations

**The phase checks rely on the agent following written instructions; the code doesn't enforce them.** Phases 1, 2, and 5 tell the agent to run `validate_phase_artifacts` and quote its verdict line, and Phase 6 tells it to use a fresh-context auditor sub-agent. In one Phase 1 run, Codex desktop reported PASS without running the validator. When you review a phase verdict, check for the verbatim `RESULT: VALIDATION PASSED (phase N)` line, or for fresh-context framing in the Phase 6 auditor verdict.

The proposal for enforcing these checks in code is in [`docs/design/QPB_v1.6.x_Phase6_Structural_Enforcement_Proposal.md`](docs/design/QPB_v1.6.x_Phase6_Structural_Enforcement_Proposal.md).

## What the playbook produces

The playbook generates these files:

| Artifact | Location | What it does |
|----------|----------|-------------|
| `REQUIREMENTS.md` | `quality/` | Behavioral requirements derived from code, docs, and community sources via a five-stage pipeline. Without requirements, review can find only structural bugs. |
| `QUALITY.md` | `quality/` | Quality constitution defining what "correct" means for this specific project, with fitness-to-purpose scenarios and rules against coverage theater (tests that look thorough but aren't). |
| `test_functional.*` | `quality/` | Functional tests in the project's native language, traced to requirements rather than generated from source code. |
| `RUN_CODE_REVIEW.md` | `quality/` | Three-pass protocol: structural review, requirement verification, cross-requirement consistency. Each pass is designed to find bugs the other two miss. |
| `RUN_SPEC_AUDIT.md` | `quality/` | Council of Three: three independent AI models audit the code against requirements. Different models have different blind spots, and the triage uses verification probes (targeted checks that ask "is this actually true?"), and the models don't vote. |
| `RUN_INTEGRATION_TESTS.md` | `quality/` | End-to-end test protocol grounded in use cases, with a traceability column mapping each test to the user outcome it validates. |
| `RUN_TDD_TESTS.md` | `quality/` | Red-green TDD verification protocol that, for each confirmed bug, shows the regression test failing on unpatched code and passing with the fix. |
| `BUGS.md` | `quality/` | Consolidated bug report with spec basis, severity, reproduction steps, and patch references for every confirmed finding. |
| `AGENTS.md` | project root | Bootstrap file so every future AI session inherits the full quality infrastructure. |

## How it works

The playbook's value comes from **requirement derivation**. AI code reviewers have the same limit human reviewers do. If you don't know what the code is *supposed* to do, you can only find structural issues. The playbook's main job is working out that intent from your code and your documentation, and then building every later artifact from it.

For more detail on any of the phases in the [Running the playbook](#running-the-playbook) table above, ask your AI tool:

> *"Read TOOLKIT.md. Walk me through Phase N in detail. What's the input, what's the output, what can go wrong?"*

The final gate produces one of **four verdicts**:

- `GATE PASSED`: the review is complete and there is nothing to do.
- `GATE PASSED WITH CLEANUP NEEDED`: the bug findings are real and stand on their own, and only the audit trail is incomplete.
- `GATE PASSED WITH DECISIONS NEEDED`: there is no substantive problem, but some requirements claim more than the passage they cite. No confirmed bug rests on those requirements, and `quality/OPERATOR_DECISIONS.md` lists your options for each one.
- `GATE FAILED`: a substantive problem, such as an incomplete review, missing specs, or a fabricated verdict.

The four verdicts separate *"your code is broken in N ways"* from *"your audit trail is incomplete in N ways"*. Every verdict starts with a `── Bug evidence ──` block that says how many bugs have red and green test logs; that count is reported on its own, apart from the pass or fail.

### Why documentation matters

In a controlled experiment across multiple repositories, runs with documentation found more bugs than the code-only runs, and different ones, and reported them with higher confidence. The documentation gives the auditors spec language to check against, so *"this code looks odd"* becomes *"this code contradicts the documented behavior"*.

## Want to learn more?

You can answer most questions by loading `TOOLKIT.md` into your AI tool and asking. These example prompts cover common situations:

**Setting up documentation:**

> *"Read TOOLKIT.md. What documentation should I provide and how do I gather it? What's the difference between top-level `reference_docs/` and `reference_docs/cite/`? What about projects with no documentation?"*

**Understanding what each phase does:**

> *"Read TOOLKIT.md. What does Phase 3 actually do? How does it find bugs that structural code review misses? How is it different from Phase 4?"*

**Choosing iteration strategies:**

> *"Read TOOLKIT.md. What are the four iteration strategies (gap, unfiltered, parity, adversarial)? When should I use each? What's the right order?"*

**Running autonomously or in CI:**

> *"Read TOOLKIT.md. How do I run the playbook autonomously across multiple iterations without babysitting it? What about CI?"*

**Interpreting low bug counts:**

> *"Read TOOLKIT.md. My run only found one bug. Is my code that clean, or did the playbook miss something? How do I tell?"*

**The Council of Three:**

> *"Read TOOLKIT.md. What is the Council of Three? Why three models? How does the triage handle disagreements?"*

**Manual install fallback:**

> *"Read TOOLKIT.md. The automatic install didn't work. How do I copy the skill files manually for Claude Code, Cursor, GitHub Copilot, Continue, Windsurf, Codex, Cline, or Aider?"*

**Tuning recall:**

> *"Read TOOLKIT.md. My playbook missed a bug I know is in the code. What can I tune on the next run?"*

**Understanding the gate verdicts:**

> *"Read TOOLKIT.md. What's the difference between GATE PASSED, GATE PASSED WITH CLEANUP NEEDED, GATE PASSED WITH DECISIONS NEEDED, and GATE FAILED?"*

If `TOOLKIT.md` doesn't answer your question, file an issue at https://github.com/andrewstellman/quality-playbook/issues.

## Submitted upstream

These fixes and reports are still waiting on the maintainers. All of them except those opened in November (setuptools #5374 and #5375, zod #6767, #6769 and #6770, addressable #702, cobra #2581, chi #1275, http-server #163) were checked on GitHub on 27 October 2026, and none had been merged or closed. The Linux patches were checked against the history of mainline (`torvalds/linux`), not their mailing-list threads. The five marshmallow pull requests from #3086 to #3090 share one evidence folder: three of them were first reported privately to marshmallow's security contact, who ruled them not security issues and asked for public pull requests. Reports that may be security issues and are still private are not listed until the maintainers publish them.

| Project | The bug | Submitted | Evidence |
|---|---|---|---|
| `javalin` | `enableBasicAuth` did not protect WebSocket upgrades | [#2667](https://github.com/javalin/javalin/pull/2667) (held by the maintainer for Javalin 8, where it changes documented behaviour) | [Evidence folder](evidence/javalin-basicauth-websocket-upgrade/) |
| `marshmallow` | `URL(relative=True)` rejected a relative URL with "://" in its path, query or fragment | [#3067](https://github.com/marshmallow-code/marshmallow/pull/3067) | [Evidence folder](evidence/marshmallow-url-relative-scheme/) |
| `marshmallow` | A `pre_load(pass_collection=True)` hook that changes the data's length made a per-item `@validates_schema` raise `ValueError` under `many=True` | [#3086](https://github.com/marshmallow-code/marshmallow/pull/3086) | [Evidence folder](evidence/marshmallow-tidelift-validation-bypasses/) |
| `marshmallow` | A `@validates` method never ran for a field with a dotted `attribute` | [#3087](https://github.com/marshmallow-code/marshmallow/pull/3087) | [Evidence folder](evidence/marshmallow-tidelift-validation-bypasses/) |
| `marshmallow` | A value rejected by `@validates` on a field with `attribute` set stayed in `ValidationError.valid_data` | [#3088](https://github.com/marshmallow-code/marshmallow/pull/3088) | [Evidence folder](evidence/marshmallow-tidelift-validation-bypasses/) |
| `marshmallow` | `Nested` dropped dotted `load_only` and `dump_only` for a nested schema instance | [#3089](https://github.com/marshmallow-code/marshmallow/pull/3089) | [Evidence folder](evidence/marshmallow-tidelift-validation-bypasses/) |
| `marshmallow` | Under `unknown=INCLUDE`, an unknown key that matched a loaded field's key overwrote the loaded value | [#3090](https://github.com/marshmallow-code/marshmallow/pull/3090) | [Evidence folder](evidence/marshmallow-tidelift-validation-bypasses/) |
| pypa `setuptools` | `readme` or `requires-python` set outside `dynamic` crashed instead of being warned about and ignored | [#5343](https://github.com/pypa/setuptools/pull/5343) (the maintainer has pushed review changes to it) | [Evidence folder](evidence/setuptools-missing-dynamic-crash/) |
| pypa `setuptools` | `MANIFEST.in` exclude patterns ignored character ranges such as `[a-c]` | [#5374](https://github.com/pypa/setuptools/pull/5374) (an outside reviewer caught a reversed-range edge case, fixed in a follow-up commit) | [Evidence folder](evidence/setuptools-manifest-char-ranges/) |
| pypa `setuptools` | `exclude_package_data` didn't exclude a file whose name is stored in NFD, as macOS does, when the pattern is NFC (first reported privately to setuptools' Tidelift contact, who said to make it public) | [#5375](https://github.com/pypa/setuptools/pull/5375) | [Evidence folder](evidence/setuptools-exclude-package-data-nfd/) |
| spf13 `cobra` | Command suggestions measured edit distance in bytes, not characters | [#2514](https://github.com/spf13/cobra/pull/2514) | [Evidence folder](evidence/cobra-suggest-runes/) |
| spf13 `cobra` | PowerShell completion offered nothing for a shorthand flag written with an equal sign (`-o=`) | [#2581](https://github.com/spf13/cobra/pull/2581) | [Evidence folder](evidence/cobra-pwsh-shorthand-equal/) |
| `javalin` | `isLocalhost()` trusted the Host header, so a remote client sending `Host: localhost` skipped the SSL redirect | [#2704](https://github.com/javalin/javalin/pull/2704) | evidence to follow |
| `javalin` | `X-HTTP-Method-Override` was honored on GET, so a GET could run a DELETE handler | [#2707](https://github.com/javalin/javalin/pull/2707) (moved to Javalin 8 by the maintainer) | evidence to follow |
| colinhacks `zod` | `registry.remove()` deleted an id that now belonged to another schema | [issue #6640](https://github.com/colinhacks/zod/issues/6640) (zod accepts pull requests only from collaborators) | [Evidence folder](evidence/zod-registry-remove-owner/) |
| colinhacks `zod` | An intersection threw when both sides produced `NaN` | [issue #6639](https://github.com/colinhacks/zod/issues/6639) | [Evidence folder](evidence/zod-intersection-nan/) |
| colinhacks `zod` | Compiled parsing accepted a missing key whose optional was inside `z.intersection()` or `z.success()` | [issue #6767](https://github.com/colinhacks/zod/issues/6767) (fix on a branch of my fork) | [Evidence folder](evidence/zod-compile-optional-absent-key/) |
| colinhacks `zod` | An exhaustive `z.record()` accepted a missing key when the value schema accepted `undefined` | [issue #6769](https://github.com/colinhacks/zod/issues/6769) (fix on a branch of my fork) | [Evidence folder](evidence/zod-record-absent-key/) |
| colinhacks `zod` | A constant `.catch()` value and a `Date` default were shared across parses | [issue #6770](https://github.com/colinhacks/zod/issues/6770) (fix on a branch of my fork) | [Evidence folder](evidence/zod-clone-static-fallbacks/) |
| NVIDIA `bionemo-recipes` | The THD context-parallel split dropped the remainder tokens | [#1765](https://github.com/NVIDIA-BioNeMo/bionemo-recipes/pull/1765) | [Evidence folder](evidence/bionemo-thd-cp-divisibility/) |
| NVIDIA `bionemo-recipes` | AMPLIFY `_pad_weights` returned fp32 for bf16 input | [#1764](https://github.com/NVIDIA-BioNeMo/bionemo-recipes/pull/1764) | [Evidence folder](evidence/bionemo-amplify-pad-weights-dtype/) |
| go-chi `chi` | `DefaultLogFormatter` didn't escape the request ID and URI | [#1275](https://github.com/go-chi/chi/pull/1275) | evidence to follow |
| adonisjs `http-server` | Empty required route parameters weren't rejected | [#163](https://github.com/adonisjs/http-server/pull/163) | evidence to follow |
| Linux kernel `nvmet` | The CRTO property was computed from CSTS instead of CAP | patch sent to linux-nvme, 10 September 2026 | [Evidence folder](evidence/nvmet-crto/) |
| Linux kernel `exfat` | A ClusterCount above the exFAT maximum wrapped instead of being rejected | [Patch](https://lore.kernel.org/r/20261129135309.80871-1-bugs@stellman-greene.com) applied to the exfat dev branch by Namjae Jeon, 30 November 2026, not yet in mainline | evidence to follow |
| Linux kernel `iscsi target` | The Discovery session opcode check let other opcodes through | [Patch](https://lore.kernel.org/r/20261129001752.78860-1-bugs@stellman-greene.com) sent 28 November 2026 (v2) | evidence to follow |
| Linux kernel `iscsi target` | Use-after-free on an immediate data digest error | [Patch](https://lore.kernel.org/r/20261129155252.2217-1-bugs@stellman-greene.com) sent 29 November 2026 (v3, 2 patches) | evidence to follow |
| Linux kernel `iscsi target` | A Text Request dropped on a DataDigest error leaked its command and tag | [Patch](https://lore.kernel.org/r/20261129135303.80812-1-bugs@stellman-greene.com) sent 29 November 2026 | evidence to follow |
| Linux kernel `iscsi target` | SendTargets=All was answered on Normal sessions | [Patch](https://lore.kernel.org/r/20261130063456.58615-1-bugs@stellman-greene.com) sent 30 November 2026 | evidence to follow |
| Linux kernel `iscsi target` | SNACK handling: live command references dropped on Reject, Data and R2T ranges not checked for wrap, Status SNACKs beyond the sent StatSN not rejected | [Patch](https://lore.kernel.org/r/20261130062812.56660-1-bugs@stellman-greene.com) sent 30 November 2026 (3 patches) | evidence to follow |
| Linux kernel `smc` | A peer reusing an RMB element didn't abort the old connection | [Patch](https://lore.kernel.org/r/20261129001734.78551-1-bugs@stellman-greene.com) sent 28 November 2026 | evidence to follow |
| Linux kernel `smc` | The ADD LINK v2 rkey count wasn't capped to the receive limit | [Patch](https://lore.kernel.org/r/20261128191730.30196-1-bugs@stellman-greene.com) sent 28 November 2026 | evidence to follow |
| Linux kernel `tipc` | A duplicate discovery request updated the node's capabilities | [Patch](https://lore.kernel.org/r/20261129001748.78733-1-bugs@stellman-greene.com) sent 28 November 2026 | evidence to follow |
| Linux kernel `tipc` | Multicast from a connection-oriented socket was sent with SYN set | [Patch](https://lore.kernel.org/r/20261129144901.90934-1-bugs@stellman-greene.com) sent 29 November 2026 | evidence to follow |
| Linux kernel `rxrpc` | RxGK rekeyed on a DATA packet that failed verification | [Patch](https://lore.kernel.org/r/20261128191728.30154-1-bugs@stellman-greene.com) sent 28 November 2026 | evidence to follow |
| Linux kernel `rxrpc` | Unsecured calls to userspace services were accepted despite a minimum security level | [Patch](https://lore.kernel.org/r/20261126224137.55862-1-bugs@stellman-greene.com) sent 26 November 2026 | evidence to follow |

## Recent releases

These are the highlights; [`CHANGELOG.md`](CHANGELOG.md) has the detail for every release.

- **v1.6.1**: the release built from the open-source bug campaign. **Sub-agents under the parent-witness rule:** phases may run in per-phase sub-agents, as long as the parent session that spawned them re-runs the gate itself after Phase 6 (`scripts/qpb_gate_witness.py` in the plugin's skill folder). **Preparing upstream submissions:** a new path after the six phases takes one confirmed bug at a time through a policy check, confirmation, a fix, a blind review panel and a prepared draft PR. The skill never submits anything upstream itself; five of its guardrails are written into `SKILL.md` and the rest are in `references/upstream_submission.md`. The release also adds rules for the claims QPB makes in its own output, a gate verdict that reports decisions and bug evidence plainly, and fixes to the persona validation that v1.6.0 introduced.
- **v1.6.0**: the requirements review and grounding release. **Dump-and-go documentation classification:** drop any docs in `reference_docs/` and the model reads and classifies each one. The model cites authoritative references (marked `unconfirmed` until you confirm them), leaves CVEs, advisories and source code for you to decide on, and doesn't demote a real reference just because the project's maintainers didn't write it. **Agent-persona requirements validation:** fresh-context domain-expert and security personas independently check the derived requirements and correct them, with every change grounded in a document and revertable. The release also adds a mechanically checked structure for the requirements document, an opt-in interview in which you validate the requirements, and durable evidence of what you confirmed.
- **v1.5.10**: repo hygiene. The canonical `SKILL.md` and `references/` moved back to the repo root as the single source of truth (the in-tree skill locations are symlinks), `SKILL.md` was trimmed, with per-phase detail loaded from `references/*.md` as needed, and run output and orphaned partial copies that had been committed were removed from tracking.
- **v1.5.8**: distribution channels. QPB was published to pip (PyPI), npm, and the Claude Code plugin marketplace, with publish scripts that require an explicit `--publish` after a `--dry-run` (and `--otp` for 2FA), and the repository was restructured to Claude Code's standard self-hosted plugin marketplace layout (`plugins/quality-playbook/`).
- **v1.5.7**: channel scaffolding for pip, uvx, pipx and npx, phase-aware bundling, the Council of Three review protocol was formalized, and the worker self-Council pattern (parallel sub-agent reviewers through the `Task` tool) was added.
- **v1.5.6**: the improvement loop formalized. The v1.5.x releases build the quality-control infrastructure (finding bugs, validating the skill's prose), and v1.6 onward builds quality improvement on top of it (statistical control, multi-operator workflows).


## Running across many repos with arunner

For multi-repo runs, benchmark suites, or unattended batch work, drive the playbook with [**arunner**](https://github.com/andrewstellman/arunner), a batch orchestrator for agentic coding systems, written with only the Python standard library. You point it at a list of jobs (run the playbook across these ten repos, audit these branches), and it runs them in a pool, watches each job's heartbeat, and leaves a complete record on disk. It needs no server, no daemon, and no API key beyond your existing agent session, and to recover from a crash you run one tick (one pass of its scheduler, which is idempotent): if you close the window or the machine goes to sleep, arunner picks up where it left off.

arunner is vendor-neutral because its orchestration engine is plain Python and a job is *anything that appends JSON lines to a file*, so a QPB run, a shell script, or a CI job all qualify. I recommend it for running QPB across a set of repos without babysitting each one.

See the [arunner repository](https://github.com/andrewstellman/arunner) for the worker contract, plan formats, and host support table. Native support for running QPB's phases through arunner is still in development. Until it ships, run QPB through arunner as a shell or agent job, or run it phase by phase as described in [How to run the Quality Playbook](#how-to-run-the-quality-playbook) above.

## Repository structure

The canonical `SKILL.md` and its `references/` directory are at the **repo root**, and the skill folders inside the plugin tree are symlinks back to them. QPB uses Claude Code's standard self-hosted marketplace layout: `.claude-plugin/marketplace.json` points at the plugin under `plugins/quality-playbook/`. The pip and npm packages copy the real files from the root, with the symlinks resolved.

```
quality-playbook/
├── SKILL.md                 # The skill: canonical source of truth (full operational instructions)
├── references/              # Protocol + per-phase pipeline reference docs (lazy-loaded per phase)
│   ├── DOC_GATHERING_PROMPT.md
│   ├── exploration_patterns.md
│   ├── requirements_pipeline.md
│   ├── review_protocols.md
│   ├── spec_audit.md
│   ├── verification.md
│   ├── phase1_exploration_guide.md
│   ├── phase2_generation_guide.md
│   ├── phase5_reconciliation_guide.md
│   ├── phase6_verify_guide.md
│   ├── phase7_guide.md
│   ├── recheck_mode.md
│   ├── run_state_schema.md
│   └── ... (other reference docs)
├── schemas.md               # Artifact schema definitions
├── AGENTS.md                # AI bootstrap file (repo root)
├── .claude-plugin/          # ROOT-only: marketplace catalog
│   └── marketplace.json     # Self-hosted marketplace entry (source: ./plugins/quality-playbook)
├── plugins/                 # Plugin tree (standard self-hosted marketplace layout)
│   └── quality-playbook/    # The plugin itself
│       ├── .claude-plugin/
│       │   └── plugin.json  # Plugin metadata (name, description, version, author)
│       └── skills/
│           └── quality-playbook/
│               ├── SKILL.md      # Symlink → repo-root SKILL.md
│               ├── references/   # Symlink → repo-root references/
│               ├── phase_prompts/   # Per-phase agent prompts (Mode A + Mode B)
│               ├── agents/          # Orchestrator agent files for autonomous runs
│               ├── ai_context/      # Adopter-facing AI context (TOOLKIT.md symlink)
│               └── scripts/         # Bundled scripts (quality_gate.py, install_skill.py, ...)
├── bin/                     # Repo-level runner + build scripts (Python 3.10+)
│   ├── run_playbook.py      # Mode B runner (positional args are target directories)
│   ├── build_channel_package.py  # Stages the pip/npm bundle (dereferences symlinks)
│   ├── publish_pip.py       # Pip publish path
│   ├── publish_npm.py       # Npm publish path
│   ├── install_skill.py     # Thin shim that delegates to the plugin's scripts/install_skill.py
│   └── tests/               # stdlib-only unit tests (python3 -m pytest bin/tests/)
├── pytest/                  # Local stdlib-only shim (python3 -m pytest works without installs)
├── ai_context/              # Maintainer orientation docs + adopter-facing TOOLKIT.md
│   ├── DEVELOPMENT_CONTEXT.md
│   ├── DEVELOPMENT_PROCESS.md
│   ├── IMPROVEMENT_LOOP.md
│   ├── TOOLKIT_TEST_PROTOCOL.md
│   ├── BENCHMARK_PROTOCOL.md
│   └── TOOLKIT.md           # Adopter-facing AI context; symlinked into the skill bundle
├── harness_plans/           # Parallel-pool benchmark plan formats
├── runner/                  # arunner run directories (per-version harness state)
├── docs/                    # Design docs, implementation plans, proposals
├── reviews/                 # Council-of-Three review artifacts
├── metrics/                 # Cross-version benchmark metrics
├── images/                  # README images
├── reference_docs/          # Documentation QPB reads to derive requirements
├── scripts/                 # Repo-level helper scripts
├── quality_playbook_cli/    # CLI package
├── quality/                 # quality/audits/ only; the self-run output was removed from tracking in v1.5.10
├── pyproject.toml           # Pip packaging + bundle globs
├── package.json             # npm shim packaging
├── CHANGELOG.md             # Per-release detail
└── LICENSE.txt              # Apache 2.0
```

## How I improve the playbook

Each release goes through a Plan-Do-Check-Act loop, and the Check step is **benchmark recovery against pinned ground truth**. I make a change and run the playbook against three pinned benchmark repositories (`chi-1.5.1`, `virtio-1.5.1`, `express-1.5.1`) whose bug counts are already known from earlier releases. The release ships only if both verification dimensions, process compliance and outcome recall, hold or improve.

**Verification dimensions** are what I *measure* on every release: process compliance (does the run produce the right artifacts?) and outcome recall (does the run find the bugs I know are there?). The most dangerous failure is a run that passes on process but fails on recall, which means every gate is green while the run found no real bugs.

**Improvement levers** are what I *change* to make the playbook better. Each lever lives in a known place in the codebase and can be tuned without affecting the others. The current levers are:

- exploration breadth and depth (`references/exploration_patterns.md`, `references/iteration.md`)
- code-derived versus domain-derived requirements (`references/requirements_*.md` plus the skill's `scripts/citation_verifier.py`)
- gate strictness (the skill's `scripts/quality_gate.py`)
- finalization robustness (`bin/run_playbook.py::_finalize_iteration`)
- the mechanical citation extractor (`bin/skill_derivation/citation_search.py`, with its token-overlap pre-filter)
- the four-pass skill-derivation pipeline (`bin/skill_derivation/pass_{a,b,c,d}.py` plus the divergence-detection modules under `bin/skill_derivation/divergence_*.py`)

I connect the levers to outcome recall with **regression replay**. I take a pinned benchmark, roll it back to a commit just before a known bug was fixed, and run the playbook against that pre-fix commit. If the playbook finds the bug, the levers are good enough for that class of bug. If it misses the bug, I work out which lever to change, change it, and re-run the playbook to check both that it now finds the bug and that recall on the rest of the benchmark holds.

[`ai_context/IMPROVEMENT_LOOP.md`](ai_context/IMPROVEMENT_LOOP.md) has the full detail, including the lever inventory with file mappings and the plan for moving to formal statistical process control. The review that checks the `ai_context/` orientation docs before each release (the documentation version of the Council of Three) is described in [`ai_context/TOOLKIT_TEST_PROTOCOL.md`](ai_context/TOOLKIT_TEST_PROTOCOL.md).

## Context

This project accompanies the O'Reilly Radar article [AI Is Writing Our Code Faster Than We Can Verify It](https://www.oreilly.com/radar/ai-is-writing-our-code-faster-than-we-can-verify-it/), part of my [series on AI-driven development](https://oreillyradar.substack.com/p/the-accidental-orchestrator) for O'Reilly Radar. I built the playbook using AI-driven development, with [Octobatch](https://github.com/andrewstellman/octobatch), an open-source Python batch LLM orchestrator. This README was coauthored with Claude.

## License

Apache 2.0.

## Patent notice

Aspects of the methodology described in this repository are the subject of **US Provisional Patent Application No. 64/044,178**, filed April 20, 2026 by Andrew Stellman.

Users of this project are covered by the **Apache License 2.0**, which includes an **express patent grant** in Section 3. That grant is perpetual, worldwide, royalty-free, and irrevocable (except as described in the license), and extends to anyone using, reproducing, modifying, or distributing the Quality Playbook under the terms of the Apache 2.0 license. Nothing in this notice diminishes that grant.

The patent application exists to preserve a defensive priority date; it is not asserted against users, contributors, forks, or derivative works of this project practiced under Apache 2.0.
