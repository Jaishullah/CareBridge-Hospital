# ED performance sample

The synthetic ED benchmark created 600 visit rows for a single unit. Each endpoint ran 21 times on a local x86-64 Linux PostgreSQL host with nine visible logical CPUs. The first read was excluded. Times are end-to-end Django test-client request durations, excluding a physical network. Page one of the board returned 30 rows with a median of 4.06 ms and 95th percentile of 4.72 ms. Page six filtered to priority 2 returned 30 rows with a median of 3.96 ms and 95th percentile of 4.62 ms. These serial readings do not establish multi-user throughput or hospital capacity.
