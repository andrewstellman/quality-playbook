status: merged
title: nvmet: ANA group ID 128 clamped to 0 by array_index_nospec()
link: https://lore.kernel.org/r/20261106134313.34829-1-astellman@stellman-greene.com
updated: 2026-11-23
note: In mainline as f3c20e42ff56 (first in v7.4-rc4, 2026-11-22), via Keith Busch's nvme-7.4 (applied 2026-11-06) and block-7.4. Not in a released kernel or the stable queue yet. v2 sent to linux-nvme 2026-11-06 (Message-ID <20261106134313.34829-1-astellman@stellman-greene.com>), answering Sagi's v1 question on testing; it credits Yuehong Wu, who posted the same fix that day.

## History

- 2026-11-23 (weekly tracker): in mainline as f3c20e42ff56, first in v7.4-rc4 (tagged 2026-11-22). It reached Linus through tag nvme-7.4-2026-11-17 (merged into block-7.4 as c4d97ab779) and block-7.4-20261119 (merged by Linus as a904dcf3fd on 2026-11-20). No Cc: stable tag; not in stable-queue on 2026-11-23. Status applied -> merged. Previous note: Applied to nvme-7.4 by Keith Busch on 2026-11-06 (commit f3c20e42ff5628b93ed0084154cf62082a2157b2); not yet in mainline. v2 sent to linux-nvme 2026-11-06 (Message-ID <20261106134313.34829-1-astellman@stellman-greene.com>), rebased on next-20261105, answering Sagi's v1 question on testing. Yuehong Wu had posted the same fix on 2026-11-06, credited v1 and said he had no objection to the original being taken; v2 credits him and invites his Tested-by; Andrew replied in his thread pointing to v2 the same day.

- Record as of 2026-10-27: Sent to linux-nvme 2026-09-10; awaiting review (see README). Not in mainline on 2026-10-27 (history of the touched files in torvalds/linux on GitHub). On v1, Sagi Grimberg asked whether it had been tested; that went unanswered until v2.

- Record as of 2026-10-01: Sent to linux-nvme 2026-09-10; awaiting review (see README).
- 2026-11-30 (weekly tracker): f3c20e42ff56 still only in mainline (v7.4-rc4 onward). Not in linux-7.3.y, 6.18.y or 6.12.y and not in stable-queue (queue-7.3 etc.). No CVE. No new list mail.
