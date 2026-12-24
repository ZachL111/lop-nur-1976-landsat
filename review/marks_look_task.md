# Task of the third blind look (pairs of KH-9 pictures)

This is the whole text that the session gets, word for word. FOLDER stands for the folder with the pictures, OUTPUT for the folder for the answer and PYTHON for the program.

---

In FOLDER are eight pairs of pictures, put together from old black and white satellite photographs of desert ground: `p1_A.png` and `p1_B.png` up to `p8_A.png` and `p8_B.png`. The two pictures of a pair show exactly the same square of ground, 40 by 40 km, at two different times. Which one is older is not said, and the order is random. North is up. Each picture has 2,500 by 2,500 points, and a point is 16 m on the ground. Each also exists at a quarter of the size (`p1_A_small.png` and so on), where large, faint things are easier to see. Different pairs may show the same ground or different ground. Black (value 0) means that this ground was not photographed.

What you should know about the pictures: brightness was stretched for each picture on its own and a smooth trend was taken out, so a difference in brightness of the whole picture means nothing. They were put together from strips of film. You will see seams, steps in brightness at straight lines, bands and parts that are less sharp. The two pictures of a pair fit to each other within about 100 m, which is 6 points.

Question: is there a mark on the ground with a centre that is in one of the two pictures of a pair and not in the other, or that is clearly bigger or fresher in one of them? And where exactly is its centre?

A mark with a centre means something that points to one place: rays that run out from a point, rings or arcs around a point, or a distinct round spot of 0.2 to 5 km, alone or inside a larger round area of up to 30 km. A larger round area that is only brighter or darker in one picture, without anything that shows its middle, should also be listed, but as "round area only".

Not wanted: marks that are the same in both pictures, hills, valleys, fans, river beds, dunes, salt crusts, dry lakes, water and wet ground, clouds and their shadows, new roads, trenches, buildings and camps as such, differences that come from the height of the sun or from sharpness, and faults of the film (scratches, dust, bright edges, seams, steps in brightness at straight lines).

Please look at every pair with the same care, first at the small versions, then piece by piece at full size with both pictures side by side, also at the difference of the two after matching their brightness piece by piece. If there is nothing, an empty list is a good answer. Several pairs may well have nothing. Give at most three marks for each pair.

Use only the files in FOLDER. Do not search the web, do not open other folders, and do not try to find out where or when the pictures were taken. Python with numpy, scipy, matplotlib and Pillow is at PYTHON. Run only one process at a time and keep it below about 3 GB of memory. Write your programs and test pictures to OUTPUT/work.

Write OUTPUT/answer.json in this form:

```
{"marks": [{"pair": "p1", "in_picture": "A", "change": "new",           "new", "bigger" or "fresher" in this picture
            "column": 1234, "row": 567, "diameter_km": 2.5,
            "centre_shown_by": ["rays", "rings", "round spot"],         any of these three, or ["round area only"]
            "certainty_percent": 80, "why": "one or two sentences"}],
 "same_ground": [["p1", "p5"]],
 "cloud_percent": {"p1_A": 0}}
```

Column and row count from the top left corner of the full-size picture. "certainty_percent" is how sure you are that the mark is real, is on the ground, is not one of the unwanted things, and has changed between the two pictures.

At the end, tell me in plain words what you found, how sure you are, and whether anything in your starting text or in the files told you the place, the time or the purpose. Please be open about that.
