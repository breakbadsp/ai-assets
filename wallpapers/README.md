# Wallpapers

## CPU features

- [Nine wallpapers](danluu-cpu-features/) · 1344 × 756. Topics include caches, instruction execution, memory ordering, parallelism and virtualization.
- [Ten Gemini diagrams](danluu-cpu-features-gemini/) · 2720 × 1530. Topics include huge pages, x86 atomics, branch prediction, CPU and GPU design, and specialized accelerators.

## Virtual to physical

[Download the 1920 × 1080 PNG](tlb.png).

The route follows one x86-64 load with 4 KiB pages. The example maps virtual page `0x12345` to physical frame `0x07C21`. Both addresses keep the same 12-bit offset, `0xABC`.

The diagram shows logical dependencies. Translation and L1 lookup can overlap, and page table reads can hit in cache. The RAM stop assumes a local read with no other core supplying the line. [Address translation and cache lookup](https://csapp.cs.cmu.edu/3e/ics3/vm/corei7addrtrans.pdf) · [Page tables and faults](https://docs.kernel.org/mm/page_tables.html)

### Follow the same byte

- [Page table walk](page-table-walk.png) · 1920 × 1080. A TLB miss starts a four-level walk. The example uses invented table bases and decimal indices. At the page directory, index 145 puts the entry at `0x9000 + 145 × 8 = 0x9488`. That entry points to the page table at `0xD000`. [x86-64 paging](https://www.isec.tugraz.at/teaching/materials/os/tutorials/paging-on-intel-x86-64/)
- [Cache lines](cpu-cache.png) · 1920 × 1080. The byte at `0x07C21ABC` sits at offset 60 in the line starting at `0x07C21A80`. An 8-byte load takes four bytes from that line and four from the next. The bars illustrate the hierarchy. Their widths are schematic, and the latency estimates use the sources below. [AMD Zen 4 load alignment, p. 17](https://www.numberworld.org/blogs/2024_8_7_zen5_avx512_teardown/57647_zen4_sog.pdf#page=17)

The strips show the last 16 bytes of one line and the first 16 of the next. For a load of `N` bytes, a split occurs when `(address % boundary_size) + N > boundary_size`. Use 64 for a line and 4096 for a 4 KiB page. At `0x12345FFC`, the second half starts on virtual page `0x12346`, which can map to a different physical frame. Both translations can hit in the TLB. A missing translation can trigger a walk, and a missing or inaccessible page can fault.

## Page faults

[How a page fault works](page-fault.png) · 2720 × 1530. Follow a memory access from the page table walk through Linux fault handling to the instruction retry.

## Memory wall

[Memory wall, caches and prefetching](memory-wall.png) · 2688 × 1512. The diagram compares random access with a sequential scan.

## Memory latency

- [Logarithmic chart](memory-latency.png) · 1920 × 1080
- [Night Run](night-run/memory-latency.png) · 1920 × 1080

Night Run stretches each 4 GHz clock cycle to one second. Multiply the displayed nanoseconds by four to get seconds on the orange row. For example, 45 µs is 45,000 ns, which becomes 180,000 seconds or 50 hours.

Both designs use the same example times from several sources. Actual latency depends on the hardware and workload.

| Tier | Basis |
| --- | --- |
| Register | A dependent integer ADD takes 1 cycle on Zen 4, or 0.25 ns at 4 GHz. [uops.info](https://uops.info/html-instr/ADD_03_R64_R64.html) |
| L1, L2, L3 | Zen 4 example load-to-use times of 4, 14 and 50 cycles for an L1 data hit, L2 hit and local L3 hit, respectively. A 4 GHz clock converts these to 1, 3.5 and 12.5 ns. [AMD Zen 4 Software Optimization Guide, pp. 17, 19 and 48](https://www.numberworld.org/blogs/2024_8_7_zen5_avx512_teardown/57647_zen4_sog.pdf#page=48) |
| RAM | 82.8 ns baseline measured on a Ryzen 9 7950X3D with DDR5, rounded to 83 ns. [Chips and Cheese](https://old.chipsandcheese.com/2024/11/24/pushing-amds-infinity-fabric-to-its-limits/) |
| SSD | About 45 µs per 4 KiB random read at queue depth 1, estimated from Samsung’s rated 22,000 IOPS (one thread). This is a best-case estimate from the rating. The CPU consumes the data from memory after the storage I/O. [Samsung 990 PRO datasheet, p. 3](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_Datasheet_Rev.1.0_10129514049640.pdf#page=3) |
