# A bright patch near Lop Nur after the nuclear test of 17 November 1976

**Zachary J. Lewis** | Independent researcher

[zachthinksmedia@gmail.com](mailto:zachthinksmedia@gmail.com) | December 2026

[Read the paper](lop-nur-1976-landsat.pdf) | [LaTeX source](lop-nur-1976-landsat.tex) | [Verifier](verify.py) | [Data](data/README.md)

## Result

On 17 November 1976 China exploded a nuclear weapon of about 4 megatons in the air over its test
range near Lop Nur. In a Landsat image taken 15 days later, a round patch of gravel plain on the
range, 22 to 25 km across, is brighter in red light by a factor of 1.09 than 21 days before the
explosion. The explosion probably made the patch. This is not confirmed.

![The patch before the test, after it, and the change in red light](figures/patch.png)

The patch 21 days before the test (a) and 15 days after it (b), in false colour, and the change (c). C is
its centre, at 40.81 N, 89.76 E. The full circle has a radius of 10 km. The white dot is the target for
air drops.

Eight tests ask whether the explosion made it. Their rules were fixed before the original files for each
test were opened, but after the patch had been measured in 24 images. Three tests were passed, five gave
no clear answer, and none was failed. By the rules the claim is supported, but not confirmed, and this
verdict is easily lost.

- The change is in the original files. On 27 other dates that show enough of the place it was never
  nearly as bright. Among the dates that show less of it only one comes near, 22 November 1978, and thin
  cloud spoils that image.
- Its colours are those of bright silt or of drying ground, not of snow.
- Film from a spy satellite probably shows the patch three days after the explosion. By the end of
  April 1977 it had faded.

What speaks against it:

- The conclusion rests on one line of a recent book that we could read only in search extracts. It
  gives the target for air drops, which lies inside the patch, as the place of this explosion.
  Without it the question would be open.
- Natural changes of this size occur in the deserts around, at 304 of 10,460 places between two
  images, though by eye most of these are thin cloud, haze or shadow, and also on the same plain.
- The positions from earthquake stations disagree, and the one that is listed as a reference lies
  16 km away.
- A large air test of June 1973 left no such patch. An earlier AI session had predicted a mark of it,
  and nothing was there. Nobody had predicted this patch.
- A weather model has a thin layer of snow at the patch from 8 November to 16 February, but it has some
  on 27 October too, when there was no patch.
- In late 1978 the northern edge of the patch was a little brighter than in any image from before the
  test.

What made the ground brighter is not known. We found no earlier report of the patch, but one source
that we could read only in part may hold one.

## Files

| File | Contents |
|---|---|
| [lop-nur-1976-landsat.pdf](lop-nur-1976-landsat.pdf), [lop-nur-1976-landsat.tex](lop-nur-1976-landsat.tex) | The paper and its source |
| [verify.py](verify.py), [verification.txt](verification.txt) | Program that recomputes the numbers in the paper, and its recorded output |
| [requirements.txt](requirements.txt) | The one package that the program needs, NumPy |
| [data/](data/README.md) | Landsat images of the place from 1972 to 1978, change maps of the film and of the deserts around, weather, positions and the order of events, with sources, terms and small points that the paper leaves out |
| [figures/](figures) | The images in the figures of the paper, and the figure above |
| [SHA256SUMS](SHA256SUMS) | File hashes for this copy |

The rules of the eight tests and the whole working record are in earlier commits of this repository.
The rules are the file `PREDICTIONS.md` in commit
[14bbd72](https://github.com/ZachL111/lop-nur-1976-landsat/tree/14bbd723cbafd0ff1e08dc5400dbd32170745a56). Four
additions are in `e39ed13`, `1248f64`, `25ef280` and `c8bfdb0`. Commit
[1660b2e](https://github.com/ZachL111/lop-nur-1976-landsat/tree/1660b2ef67f6e899468ea0358fecd753a93b7415) holds the programs, the lists
of the original files with their checksums, the weights and the verdict in numbers, and the answers
to two reviews.

## Reproduction

### Rebuild the PDF

Use Tectonic or a standard pdfLaTeX installation. The curves, circles and labels of the figures are
drawn during the run, some of them from tables in `data/`.

```sh
tectonic lop-nur-1976-landsat.tex
```

or

```sh
pdflatex -halt-on-error lop-nur-1976-landsat.tex
pdflatex -halt-on-error lop-nur-1976-landsat.tex
```

### Reproduce the numbers

Run the following with Python 3.9 or later:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -I -B verify.py
```

The program reads the files in `data/`, computes the numbers again and compares them with those
printed in the paper, on this page and in [data/README.md](data/README.md). It takes about half a
minute. It cannot check the steps before, such as the choice of the images and the lining up of the
film. They are listed in [data/README.md](data/README.md) too. Expected output is recorded in
[verification.txt](verification.txt).

## Status and disclosure

This is a research preprint. It has not been reviewed by a human expert, and nobody has been
contacted about it. Section 8 of the paper lists the limitations.

Zachary J. Lewis is the sole author. The author credits **Claude Opus 5.6** (Anthropic) as AI
research assistant. AI tools found the patch, searched the archives and the literature, wrote the
programs, ran the tests and prepared the manuscript under the author's direction. Separate AI
sessions looked at the images without dates and tried to refute the result.

The code and the text are under the [MIT License](LICENSE). The data keep the terms of their
sources, see [data/README.md](data/README.md).
