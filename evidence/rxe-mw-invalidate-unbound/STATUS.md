status: applied
title: rxe: invalidating an unbound (FREE) type 2 memory window dereferenced a NULL mw->qp and mw->mr
link: https://lore.kernel.org/linux-rdma/20261119151327.95446-1-astellman@stellman-greene.com/
updated: 2026-11-22
note: Applied by Leon Romanovsky to the rdma tree on 2026-11-22 as 4075ceed67949f (wip/leon-for-next, for rdma-next); not yet in mainline. Sent 2026-11-19 to Zhu Yanjun, Cc Jason Gunthorpe, Leon Romanovsky, linux-rdma, linux-kernel. Sashiko review found no issues.

## Files

- The patch as sent, without the Signed-off-by line Andrew added before sending.
- The reproducer and the QEMU logs are kept with the run records until the fix is in a released kernel.

## History

- 2026-11-23 (weekly tracker): still only on rdma wip/leon-for-next (head 4075ceed6794); not in rdma for-next 7404c82cbf12, for-rc e7732ec135b5, or mainline v7.4-rc4 b6a9fa34ce41. Status unchanged.
- 2026-11-30 (weekly tracker): now in rdma for-next a8671ee9bde1 (29 Nov). Not in rdma for-rc e7732ec135b5 or mainline (master 19cc08c1a6a6, after v7.4-rc5). No new list mail.
