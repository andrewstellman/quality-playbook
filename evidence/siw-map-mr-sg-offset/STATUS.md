status: applied
title: siw: siw_map_mr_sg() ignored *sg_off, so addresses in the MR resolved to a location sg_off bytes too early
link: https://lore.kernel.org/linux-rdma/20261122191128.65369-1-astellman@stellman-greene.com/
updated: 2026-11-30
note: Applied by Leon Romanovsky to the rdma tree on 2026-11-26 as 1b295d105a9bca (rdma for-next); not yet in mainline. Acked-by Bernard Metzler (after it was applied). Sent 2026-11-22 to Bernard Metzler, Cc Jason Gunthorpe, Leon Romanovsky, linux-rdma, linux-kernel.

## Files

- The patch as sent.
- The reproducer and QEMU logs are kept with the run records until the fix is in a released kernel.

## History

- 2026-11-30 (weekly tracker): Bernard Metzler Acked-by on 2026-11-26 17:31 UTC, after it was applied <7d940be4-913f-4324-b1a3-1f72ee90be45@linux.dev>. 1b295d105a9bca056dbb70c3835737a691e2bdf7 is in rdma for-next a8671ee9bde1 (29 Nov). Not in rdma for-rc e7732ec135b5 or mainline (master 19cc08c1a6a6, after v7.4-rc5).
