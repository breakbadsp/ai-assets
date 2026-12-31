# Memory latency wallpaper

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
