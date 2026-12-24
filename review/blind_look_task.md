# The task given to the blind session, word for word

You get a folder with 68 pictures of one piece of desert, all taken by the same kind of satellite camera in red light, on different days that you are not told. Folder: FOLDER

- `list.csv`: name of each picture and the height of the sun above the horizon, in degrees.
- `p01.npy` to `p68.npy`: the pictures as 32-bit numbers. All lie on one grid of 625 rows and 666 columns, 120 m per point, first row at the top (north), first column at the left (west). nan means no picture there. Many pictures cover only a part of the grid. They are lined up with each other to about one point.
- The brightness scale differs from picture to picture by a straight line (gain and offset), because several cameras were used and because the sun height changes. The names are in random order and say nothing about time.
- Some pictures have bad scan lines, thin cloud, dust or snow in places.

Question: which areas of about 10 to 40 km across change in brightness against their surroundings, and in which pictures? Look at the whole grid and at all pictures. Bring the pictures to one scale first, find what is typical for each place, then look for pictures in which an area stands out against its surroundings as brighter or darker than typical. Judge for yourself what is a change of the ground and what is cloud, shadow, haze, a bad picture or an effect of low sun, and say why.

Please deliver a file `answer.json` in FOLDER_OUT:

{"areas": [{"rank": 1, "x_km": distance of the centre from the left edge, "y_km": distance of the centre from the top edge, "diameter_km": ..., "sign": "brighter" or "darker", "pictures": [names of all pictures in which this change is there], "strength_percent": change in the clearest picture, "kind": "ground" or "cloud or haze" or "sun height" or "other", "why": "one sentence"}, ...]}

Rank by how sure you are that something on the ground really changed for a limited time or for good. List between three and eight areas. List one area once, with all pictures in which it is seen, and give only pictures in which it is clearly there. A second area at the same place with the opposite sign is a separate entry.

Then answer in at most 40 lines: how you worked, the first three areas in plain words, and how sure you are of each. At the end say whether anything told you which place this is or when the pictures were taken, and what it was.

Rules: use only the files in the folder and your own calculations. Do not search the web, do not look at other folders on this computer, and do not start other AI sessions. Use the Python at PYTHON (numpy, scipy and matplotlib are there). Write scratch files only into FOLDER_OUT. Keep single runs to about a minute.
