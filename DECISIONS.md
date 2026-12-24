# Decisions made without asking, with the reason

All times are UTC on 24 December 2026.

1. **Own repository.** The 1976 work is a different subject from the 1980 one, so it has its own private repository, `lop-nur-1976-landsat`, named like the first.
2. **The audit package is not published whole.** It holds working notes, run logs and reports of other sessions. This repository takes over only what the paper needs, and says where it comes from.
3. **Everything is measured again from the original files.** The package had cut pictures and one program. We wrote new programs and read the files of the US Geological Survey from two hosts: the copy of Collection 2 on Microsoft Planetary Computer and Collection 1 on Google's public Landsat bucket. Neither needs an account.
4. **All 106 pictures that touch the patch are used,** not a choice of 24. A picture is left out only by the fixed rule for usable pictures, and the reason is listed in `results/place.json`.
5. **Three technical changes to the program of Tests 2 and 3 before any result was seen:** blocks without any detail are skipped, a picture for which no brightness line can be found counts as not usable, and the pattern strength is measured on blocks of 0.96 km instead of smoothed full maps, which gives the smoothing over 1 km that the rules ask for in a fraction of the time. Each is its own commit.
6. **Bands 4, 6 and 7 only for pictures that show at least 45 % of the inner circle.** Test 4 needs nothing else, and it saves about 1 GB.
7. **Snow spectrum of Test 4.** The rules ask for unsaturated snow in the same pictures. The picture of 2 December 1976 has only 65 such points in its whole 185 km, too few, so the fixed numbers of the rules are used.
8. **Two sources for ERA5.** The hourly weather comes from the Open-Meteo archive. It has no snow on the ground for ERA5, so that comes from the public ARCO copy on Google Cloud. The small results are kept in the repository.
9. **Rain and snow entries in the station reports that make no sense.** On 24, 25 and 30 November 1976 four stations have 8 to 10 mm in the daily files, more than a fifth of a normal year, while their raw three-hourly reports show clear sky, 15 to 40 km visibility and no rain or snow. We take them for coding errors and say so.
10. **Details of Test 5 that the rules left open** are written at the head of `code/lookalikes.py` and were committed before the first of its pictures was opened.
11. **The blind session** got the whole window of 80 by 75 km without any mark on it, 68 pictures under random names, and the sun heights. The key was kept out of its reach. Its checksum was on GitHub before the session started. It is the same AI model as the author of the programs, in a fresh session, so it is blind to the finding but not an independent person.
12. **Dates** are UTC. The pictures were taken shortly before 04:00 UTC, the test took place at 06:00 UTC.
