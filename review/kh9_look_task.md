# Task of the second blind look (KH-9 strips)

This is the whole text that the session gets, word for word. FOLDER stands for the folder with the pictures and OUTPUT for the folder for the answer.

---

In FOLDER are 13 strips cut out of old black and white satellite photographs of desert ground, `q01.png` to `q13.png`. Each has 4,000 to 8,000 columns and about 1,700 rows. A point is 12 to 18 m on the ground from left to right and 12 to 13 m from top to bottom. Each strip also exists at a fifth of the size (`q01_small.png` and so on), where large, faint things are easier to see. Some strips may show the same ground, others show different ground. Brightness was stretched for each strip on its own, so it cannot be compared between strips directly.

Question: in which strips is there a mark on the ground that has a centre, and where exactly is the centre?

A mark with a centre means something that points to one place: rays that run out from a point, rings or arcs around a point, or a distinct round spot of 0.3 to 5 km, alone or inside a larger round area of up to 30 km. A larger round area that is only brighter or darker than its surroundings, without anything that shows its middle, should also be listed, but as "round area only". A mark may be cut off by the edge of a strip. Then estimate where its centre is, even if that point lies outside the strip.

Not wanted: hills, valleys, fans, river beds, dunes, salt crusts, dry lakes, clouds and their shadows, roads and buildings as such, and faults of the film (scratches, dust, bright edges, steps in brightness at straight vertical lines).

Please look at every strip with the same care, first at the small version, then piece by piece at full size, also with the slow trend of brightness taken out. If there is nothing, an empty list is a good answer. Several strips may well have nothing. Give at most three marks for each strip. Compare strips that show the same ground, and say so.

Use only the files in FOLDER. Do not search the web, do not open other folders, and do not try to find out where or when the pictures were taken. Python with numpy, scipy, matplotlib and Pillow is at PYTHON. Write your programs and test pictures to OUTPUT/work.

Write OUTPUT/answer.json in this form:

```
{"marks": [{"picture": "q01", "column": 1234, "row": 567, "diameter_km": 2.5,
            "centre_shown_by": ["rays", "rings", "inner spot"],      any of these three, or ["round area only"]
            "certainty_percent": 80, "why": "one or two sentences"}],
 "same_ground": [["q01", "q05"]],
 "cloud_percent": {"q01": 0}}
```

Column and row count from the top left corner of the full-size strip. "certainty_percent" is how sure you are that the mark is real, is on the ground and is not one of the unwanted things.

At the end, tell me in plain words what you found, how sure you are, and whether anything in your starting text or in the files told you the place, the time or the purpose. Please be open about that.
