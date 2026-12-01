status: merged
title: nvmet-rdma: a wrapping offset check lets nvmet_rdma_map_sgl_inline() write out of bounds
link: https://lore.kernel.org/r/20261021050748.32491-1-astellman@stellman-greene.com
updated: 2026-11-30
note: In mainline as d1512773a0d5 (v7.4-rc1), applied via nvme-7.4 by Keith Busch on 2026-10-21. Released in stable 7.3.4, 6.18.64, 6.12.118, 6.6.163, 6.1.193, 5.15.226 and 5.10.275. CVE-2026-99858 (published 2026-11-30). Bryam Vargas reported the same bug first (29 May 2026) and the patch credits him with Reported-by. Not reproduced at runtime: see README.md.

## History

- 2026-11-23 (weekly tracker): released in stable v7.3.4 (stable-queue releases/7.3.4, 2026-11-10), v6.18.64 and v6.12.118 (2026-11-17), v6.6.163, v6.1.193, v5.15.226 and v5.10.275 (2026-11-23); each carries "[ Upstream commit d1512773a0d539669440bd9f6d050b8e12923b5f ]" and all seven tags exist in linux-stable. No CVE yet: not in vulns.git cve/published or linux-cve-announce (mirror to 2026-11-20); it is listed in vulns.git cve/review/proposed/v7.3.4-sasha, -allen and -ruiqi (vulns.git at 52175a272, 2026-11-23). Previous note: In mainline as d1512773a0d5 (in v7.4-rc1; checked on GitHub 2026-11-06), applied via nvme-7.4 by Keith Busch on 2026-10-21. Queued for 7.3-stable by Sasha Levin on 2026-11-06. Bryam Vargas reported the same bug first (29 May 2026) and the patch credits him with Reported-by. Not reproduced at runtime: see README.md.
- 2026-11-30 (weekly tracker): CVE-2026-99858 published by the kernel CNA on 2026-11-30 (Greg Kroah-Hartman, <2026113040-CVE-2026-99858-e3c1@gregkh>, 14:18 +0100; vulns.git cve/published/2026/CVE-2026-99858.*, sha1 d1512773a0d539669440bd9f6d050b8e12923b5f). Affected from 4.19; fixed in 5.10.275, 5.15.226, 6.1.193, 6.6.163, 6.12.118, 6.18.64, 7.3.4 and 7.4-rc1. 7.3.y fix commit 6ce60c9226ca.
