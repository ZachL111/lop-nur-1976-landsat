# Report of the blind look (Test 6)

Written by a fresh session of Claude Opus 5.6 that got 68 pictures under random names and the task in [blind_look_task.md](blind_look_task.md). Local file paths are left out, and one quoted line of the author's private notes is left out and marked. Everything else is as delivered. The key to the names is in [blind_key.json](blind_key.json); its checksum was on GitHub before the session began.

---

Eight areas are in answer.json: seven ground changes and one cloud.

This was not a fully blind test: a note loaded at the start named a place and a year (see the end).

**How I worked**
- I masked bad scan lines and fitted each picture's gain, offset and slight tilt to a common typical picture, with a sun-height term for each place. Changed areas were kept out of the fit.
- 24 pairs of pictures are neighbouring frames of one satellite pass, so the 68 pictures are only 44 separate passes. I count passes as evidence.
- I searched the whole grid in every picture for spots of 8 to 36 km, and for unusual patterns that repeat in separate passes.
- I called a change "ground" when the same shape returned in another pass, had no cloud shadow, and was missing at similar sun height. Real clouds had shadows fitting heights of 4 to 10 km (p11, p14/p28, p27, p05/p35, p36, p39/p52, p01/p47).

**First three areas** (km from left edge, km from top edge)
1. **Bright patch at (48, 39), 24 × 20 km.** It is 11 % brighter in p51, up to 17 % in its strongest part. p52 shows the same patch as far as its frame reaches. A core of about 9 km at (43, 39) stays 6 to 10 % brighter in p49, p07, p30, p57, p08, p47 and p43. That is seven passes, and five pictures at the same low sun show at most 1 %. I am about 99 % sure the ground changed and about 95 % sure it was for a limited time. The full width rests mainly on p51, and the pictures do not show the cause.
2. **Light plain at the east edge, (73, 43), about 22 × 11 km.** It is a third brighter in p08, p47 and p43, with the same sharp outline each time, and 8 to 14 % brighter in p21, p45, p23, p37 and p44. I am about 99 % sure. Salt crust or drying ground is the likely cause, but I could not prove it.
3. **Zone at (22, 24), 20 × 8 km.** It is about 11 % brighter in p58, p06, p59, p32, p34 and p36 (four passes). At full resolution, new bright channels cross a dark hill and the plain below it, as after a flood. I am about 99 % sure, but these are narrow channels, not an even patch.

**The others**
- Area 4 (bright ellipse; p50, p40, p68) and area 5 (dark basin; p18, p15): about 97 % sure each. Where two passes overlap, the outline is the same to within 0.13 km. Those passes may be only days apart, so I cannot say how long the changes lasted.
- Areas 6 and 7 are less sure (about 90 % and 80 %). Area 8, just north of area 1, is cloud.

**Limits**
- The percentages depend on the unknown zero point of the brightness scale; allow about a fifth either way.
- Flood channels far from area 1 let me put the pictures in order. In most of the best orders, area 1 has undisturbed pictures on both sides. I could not tell which way time runs.
- p22 may show a faint remnant of area 1 (+4 %); I left it out.

**Did anything tell me the place or time?**
Yes. The user's memory index was loaded into my context at the start, with the line [left out: one line of the author's private notes. It named Lop Nur, a satellite that is not used here and a year that is not 1976. It gave no place and no date of a change]. I did not open the note behind it. The landscape fits Lop Nur, so I assumed that place throughout. The areas came out of the numeric search, but the closer checks, picture lists and ranking were my judgement, and the hint may have coloured them. Areas 1 and 4 are what someone with that hint would look for. A clean test needs a session without that note. The pictures alone gave no dates. Their sun heights and cloud shadows point to about 40° north in mid-morning.
