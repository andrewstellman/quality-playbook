status: applied
title: rxe: rxe_create_mmap_info() didn't zero struct mminfo, so do_mmap_info() copied 4 uninitialized pad bytes to user space
link: https://lore.kernel.org/linux-rdma/20261123140620.64393-1-astellman@stellman-greene.com/
updated: 2026-11-30
note: Applied by Leon Romanovsky to the rdma tree on 2026-11-26 (re-committed 2026-11-29 as 62d5301a7a92, in rdma for-next); not yet in mainline. Reviewed-by Zhu Yanjun. Sent 2026-11-23 to Zhu Yanjun, Cc Jason Gunthorpe, Leon Romanovsky, linux-rdma, linux-kernel.

## Files

- The patch as sent.
- The reproducer and logs are kept with the run records until the fix is in a released kernel.

## History

- 2026-11-30 (weekly tracker): Leon re-committed the patch on 2026-11-29; it is now 62d5301a7a9271d50259e907a307571849cef56f in rdma for-next a8671ee9bde1 (29 Nov) (5d298f34048ba4 is no longer in for-next). Not in rdma for-rc e7732ec135b5 or mainline (master 19cc08c1a6a6, after v7.4-rc5).
