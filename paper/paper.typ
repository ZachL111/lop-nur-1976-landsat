#import "refs.typ": REFS
#let meta = json("meta.json")
// a number computed by the programs, and the result it must agree with; a number taken from a source or a rule
#let v(text, path, digits: auto, scale: 1) = text
#let f(text, key) = text
#let c(..keys) = [\[#keys.pos().map(k => {
  let n = REFS.position(r => r.key == k)
  assert(n != none, message: "unknown reference " + k)
  link(label("ref" + str(n + 1)), str(n + 1))
}).join(", ")\]]

#set document(title: meta.title, author: meta.author, date: datetime(year: 2026, month: 12, day: 24))   // a fixed date, so that the same text gives the same file
#set page(paper: "a4", margin: (x: 1.8cm, top: 1.5cm, bottom: 1.5cm), numbering: "1", footer: context [
  #set text(8pt, fill: rgb("#666666"))
  Preprint, not peer reviewed #h(1fr) #counter(page).display()
])
#set text(font: "Libertinus Serif", size: 9.7pt, lang: "en")
#set par(justify: true, leading: 0.565em, spacing: 0.82em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.2em, below: 0.6em, text(13pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1em, below: 0.5em, text(10.8pt, weight: "bold", it.body))
#show figure.caption: it => block(width: 100%, align(left, text(9pt)[*#it.supplement #context it.counter.display(it.numbering).* #it.body]))
#show link: it => text(fill: rgb("#1b64be"), it)
// a number stays on one line with its unit, a name with its number
#show regex("\d (%|(km|m|cm|mm|µm|m/s|h|UTC|N|E|kilotons|megatons?|degrees|days|dollars)\b)"): it => it.text.replace(" ", sym.space.nobreak)
#show regex("(Landsat|Opus|Tests?|bands?|Collection) \d"): it => it.text.replace(" ", sym.space.nobreak)
#show regex("[\d.]+ ± [\d.]+"): it => it.text.replace(" ", sym.space.nobreak)
#set table(stroke: none, inset: (x: 5pt, y: 4pt), align: left)
#show table: set par(justify: false)
#set figure(gap: 0.7em, placement: auto)

#align(center)[
  #set par(justify: false)
  #text(8.5pt, fill: rgb("#666666"))[Preprint, not peer reviewed #sym.dot.c #meta.date]
  #std.v(0.4em)
  #text(16pt, weight: "bold")[#meta.title.replace("'", "’").replace("17 November 1976", "17\u{a0}November\u{a0}1976")]
  #std.v(0.2em)
  #text(11pt)[#meta.author]
  #linebreak()
  #text(9pt)[The AI system Claude did the analysis and wrote the text. “We” means the author and Claude (see “How AI was used”).]
  #linebreak()
  #text(9pt)[Code, data and history: #link(meta.repo)]
]
// BODY

#block(width: 100%, inset: (x: 1.2em, y: 0.6em))[
  #set text(9.5pt)
  *Abstract.* On #f("17", "rules") November 1976 China made its largest nuclear test, about #f("4", "telegadas") megatons, in the air above its range near Lop Nur. In a Landsat 2 picture taken #v("15", "summary/days/december_picture_after") days later, a round patch of gravel plain on the range, #v("22", "summary/blind_look/diameter_km") to #v("25", "summary/size/diameter_km") km across, is #v("9", "summary/dates/1976-12-02/contrast_pct") % brighter in red light than #v("36", "summary/days/between") days before. Did the test make it? An earlier session of the AI system that wrote this paper had said yes. We checked that claim with eight tests. The rules of each were on GitHub, in a private repository, before its data were opened. Three tests passed, none failed, and five gave no clear answer.

  The change is real, and its colours are those of bright silt, not of snow. A book of 2025 names the range's target for air drops as the place of this test, and that target lies inside the patch, about #v("3", "summary/km_from_centre/G0") km from its centre. A photograph from an American spy satellite probably shows the patch #v("3", "summary/days/film_after") days after the test. But places on the same plain and in the deserts around it brighten by nearly as much, or more, without any test.

  In the stricter of our two counts the probability that the test made the patch is #v("95", "verdict/central_strict", scale: 100) %. The verdict is “supported”, not confirmed. It is not firm: a factor of two against the claim in any one of our numbers is enough to lose it. A count of natural patches near a given point, made after the verdict, gives #v("83", "summary/other_choices/measured_lowest", scale: 100) to #v("97", "summary/other_choices/measured_highest", scale: 100) %, and the least favourable numbers give #v("18", "verdict/least_favourable", scale: 100) %. The verdict hangs on the book. We opened it after a first verdict of “undetermined” (#v("64", "summary/without_the_book/strict", scale: 100) %), and we could read only search extracts of it. We found no earlier report of the patch. But a thesis of 1995 lists the Landsat pictures from shortly before and after this test, and we could not read that part of it.
]

= The test and the patch

At #f("06:00", "telegadas") UTC on #f("17", "telegadas") November 1976 a nuclear weapon of about #f("4", "telegadas") megatons exploded over China's test range near Lop Nur #c("telegadas"). In a list of the United Nations it is the only Chinese test of #f("4", "unscear") megatons or more #c("unscear"), and a US report of 1977 calls it the largest so far #c("epa"). A memorandum for the national security adviser of the US president, written on the same day, says that the test had been expected and that the explosion was so high that little of it touched the ground #c("memo"). China announced a new hydrogen bomb test and gave no place, no strength and no height #c("peking"). Hui Zhang's technical history of the Chinese programme, published in 2025, says that an aircraft dropped the bomb, that it burst at #f("3,500", "zhang") m, and that it had about #f("4.5", "zhang") megatons #c("zhang").

Air explosions can leave marks that a satellite sees. In Nevada there are round scars of burnt desert plants around the places of air tests of 1958 and before, each below #f("50", "zimmerman") kilotons. After more than #f("30", "zimmerman") years they had not healed #c("zimmerman"). Vipin Gupta found the place of the Chinese test of #f("27", "gupta") June 1973 by comparing Landsat pictures from before and after it #c("gupta"). He and Rich found the place of China's first test, of 1964, in a picture of a spy satellite #c("guptarich"). A Chinese study of 2008 describes traces of tests in satellite pictures around a point about #f("130", "review") km north-west of our patch #c("hu2008"). For the test of November 1976 we found no such report, in #f("132", "log") web searches with #f("88", "log") different phrases, #f("27", "log") of them in Chinese, and in declassified papers of the CIA. But we were not the first to think of it. The list of tables in Gupta's thesis of 1995 names one with the Landsat pictures taken shortly before and after this test #c("thesis"). It belongs to the conclusions of a chapter that worked with three pictures of 1972 and 1973, so it was probably a plan for later work. We could read only the beginning of the thesis, because the rest needs a login. So we cannot rule out that Gupta saw the patch before us.

In December 2026 an earlier session of Claude, the AI system that also wrote this paper, looked through Landsat pictures of the range for marks of tests. From a weather satellite picture it had first predicted where the test of 1973 should have left a mark, and nothing was there. Then it found a bright patch in a picture from after the test of November 1976 (@fig-patch), centred at #f("40.8070", "rules") N, #f("89.7551", "rules") E. We call this point C. So nobody had predicted this place. The session gave #f("95", "review") % for the change being real and #f("70", "review") % for the test being its cause. This paper is the check of that claim. New sessions of the same system did it, with new programs and with the original files. The notes of the first session are not public. REVIEW.md in the repository lists what was wrong in them and in our own work.

#figure(image("../figures/fig1_patch.png", width: 100%), caption: [The patch in red light (Landsat 2, band 5). a: #v("21", "summary/days/october_picture_before") days before the test. b: #v("15", "summary/days/december_picture_after") days after it, matched to a. The dotted white lines are faults in the data. The white ground in the south is bright silt. c: change from a to b. The solid circle has a radius of #f("10", "rules") km around C, the broken circles #f("14", "rules") and #f("22", "rules") km.]) <fig-patch>

= Data

@tab-data lists what we used. The film pictures of the spy satellite KH-9 were released in 2011. We had only their small public versions, in which one point is about #v("12", "summary/film/metres_per_point/0") by #v("13", "summary/film/metres_per_point/1") m on the ground near C. The film itself shows details of #f("2", "kh9") to #f("4", "kh9") feet #c("kh9"). All data are free, and none needed an account. We fetched #v("8.5", "summary/downloaded_gb") GB.

#figure(
  table(columns: (1.35fr, 1.25fr, auto),
    table.hline(stroke: 0.8pt),
    [*Data*], [*What we took*], [*Used for*],
    table.hline(stroke: 0.4pt),
    [Landsat 1 to 3, scanner MSS, Collection 2 #c("landsat", "planetary")], [all #v("106", "summary/pictures/all") pictures that touch the patch, October 1972 to December 1978], [Tests 1 to 4, 6],
    [the same in the older processing, Collection 1 #c("google")], [the pictures of #f("27", "rules") October and #f("2", "rules") December 1976], [Test 1],
    [Landsat pictures of the deserts around #c("landsat", "planetary")], [#v("705", "summary/pictures/deserts") pictures, #f("85.5", "rules") to #f("99.5", "rules") E and #f("38.5", "rules") to #f("44", "rules") N], [Test 5],
    [KH-9 film, public versions #c("kh9")], [frames of July 1976 to June 1979], [Tests 7 and 8],
    [Weather: model ERA5 #c("era5", "openmeteo", "arco"), station reports #c("gsod", "ghcn"), weekly snow charts #c("robinson", "estilow")], [October 1972 to July 1973 (only the model) and October 1976 to May 1977], [beside Tests 4 and 5],
    [Height model Copernicus DEM #c("cdem")], [the mountains north of the patch], [sun height in the film],
    [Books, reports, seismic bulletins], [see “Where the test was”], [Test 7],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Data. Addresses, times, sizes and checksums of all files are in the repository.],
) <tab-data>

= Method

== Measuring the patch

Our main band is red light (band 5). Each picture is moved by whole points onto that of #f("27", "rules") October 1976. Bad scan lines are taken out. A straight line then matches its brightness to that picture on the ground more than #f("22", "rules") km from C. This takes out most of what the height of the sun and the sensor do. The contrast is the mean change within #f("10", "rules") km of C minus the mean change between #f("14", "rules") and #f("22", "rules") km, in percent of the brightness on #f("27", "rules") October. Many pictures show only a part of the patch. For them we use the strength, which says how much of the pattern of #f("2", "rules") December is in the change map of a picture, in blocks of about a kilometre: #f("1", "rules") on that day, #f("0", "rules") if there is nothing of it. Its error is the scatter of the same number on the control dates. These are all dates before the test and all more than six months after it.

== Rules first, data second

Each test had its question, its data and its limits for PASS, FAIL and UNCLEAR written down in PREDICTIONS.md and sent to GitHub before we opened the data (@tab-order). The repository was private at the time. Four addenda followed, each before the data that it deals with. No line of the rules was ever changed or taken out. Two rules turned out to be bad, one for Test 6 and one that turns Test 5 into odds. Both are named below. PREDICTIONS.md also says what we knew at the start: the measurements of the first session, the list of pictures and the seismic positions. The point C and the three circles came from the first session, which chose them after it had seen the change.

#figure(
  table(columns: (1fr, auto, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Rules on GitHub*], [*Data opened*], [*Result committed*],
    table.hline(stroke: 0.4pt),
    ..json("../results/timeline.json").rows.map(r => (r.name, r.on_github, r.opened, r.result)).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Order of events, in UTC on #f("24", "rules") December 2026. Only the times of the rules come from outside, from GitHub's record of when it got them. Those of the data are our own record, and those of the results are from the Git history. Test 7 had three parts. The time of its written records is that of the book; the search for others had begun earlier. The second measure of Test 8 uses the film that had been fetched for the first, and the time is that of its first use at the patch.],
) <tab-order>

== From tests to a probability

We work out the odds that this test made the patch, against everything else: m times P, divided by w, times one number for each test (@tab-odds). m is the chance that such a test leaves a mark that Landsat sees two weeks later. P is a weight and not a chance. It says how much the place spoke for the test when we began, and #f("3", "rules") means three to one in favour. C lies #f("3", "rules") and #f("5", "rules") km from the places of the tests of 1964 and 1973, but #f("8", "rules"), #f("16", "rules") and #f("27", "rules") km from the three seismic positions that we knew. m, P and the numbers for the tests are judgements. We fixed them before the tests, but after the patch had been seen, each with a central and a least favourable value. w is the chance that nature puts such a patch anywhere into a window of #f("80", "rules") by #f("75", "rules") km, the size that the first session had searched, between two pictures. It is measured in Test 5. That the first session had also looked at other tests does not change these odds, because they are about this one patch. The large test of 1973, which left no such patch, is part of m.

Before Test 5 ran, we saw that its rule for w helps the claim. It counts only changes that are still there in the next clear picture from the same orbit. Our own patch would not count by it, because the next such picture is from March. The rule stays, but we always give a second, stricter probability in which every change counts, and the verdict needs both.

The scale was fixed too. CONFIRMED needs at least #f("99", "rules") % by both counts, at least #f("90", "rules") % with the least favourable numbers and a pass in Tests 1 to 5. SUPPORTED needs at least #f("90", "rules") % by both counts and no failed test. REFUTED means at most #f("10", "rules") %. Everything else is UNDETERMINED.

= Results

#figure(
  table(columns: (auto, auto, 1fr),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Result*], [*Key number*],
    table.hline(stroke: 0.4pt),
    ..csv("../results/scorecard.csv").slice(1).map(r => ([#r.at(0). #r.at(1)], [*#r.at(2)*], r.at(3).replace(regex("(^|[ (])-(\d)"), m => m.captures.at(0) + "−" + m.captures.at(1)))).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Scorecard, filled in from the results files. s is the strength of the pattern, C the centre of the patch.],
) <tab-score>

== The change is real, and it has the colours of silt

Test 1 passed. The contrast on #f("2", "rules") December is #v("+9.27", "test1_files/collection2/as_they_are/B5/contrast_pct") % in the present files of the US Geological Survey and #v("+9.26", "test1_files/collection1/as_they_are/B5/contrast_pct") % in the older ones, which we took from another host. With bad scan lines taken out it is #v("+9.1", "summary/dates/1976-12-02/contrast_pct") %, and this is the value that we use from here on. One number of the first session did not fit. In band 6, in the near infrared, the rise was only #v("2", "test1_files/collection2/as_they_are/B6/contrast_pct") %. Bad scan lines had caused that. Without them the bands 4 to 7 rise by #v("5.9", "test1_files/collection2/bad_points_out/B4/contrast_pct"), #v("9.1", "test1_files/collection2/bad_points_out/B5/contrast_pct"), #v("10.0", "test1_files/collection2/bad_points_out/B6/contrast_pct") and #v("10.5", "test1_files/collection2/bad_points_out/B7/contrast_pct") %.

Test 4 passed. We fitted the change in four bands with the difference between snow and this ground, and with the difference between the bright silt beside the plain and this ground (@fig-colour). On both December dates snow fits much worse (by #v("14.0", "test4_snow/dates/1976-12-02/as_it_is/snow_minus_silt") and #v("14.2", "test4_snow/dates/1976-12-21/as_it_is/snow_minus_silt") in chi-square, a measure of the misfit, where the rule asked for #f("6", "rules")). The colours do not tell what happened to the ground, though. A rise by the same share in all bands, as from ground that dries, fits nearly as well as silt (#v("3.9", "after/colours/1976-12-02/the same share in all bands/chi2") and #v("5.3", "after/colours/1976-12-21/the same share in all bands/chi2") against #v("1.4", "after/colours/1976-12-02/silt/chi2") and #v("2.8", "after/colours/1976-12-21/silt/chi2")).

A small doubt about snow remains. The weather model ERA5 has snow on the ground at the patch on each of the #v("101", "weather/model_snow_on_the_ground/days_of_the_longest") days from #f("8", "review") November to #f("16", "review") February, and so on every winter day on which we see the patch. It is thin, #v("0.3", "weather/model_snow_on_the_ground/water_mm/1976-12-21") to #v("0.9", "weather/model_snow_on_the_ground/water_mm/1976-11-20") mm of water on those days, and on #f("27", "rules") October, the day of the picture before, the model has #v("0.5", "weather/model_snow_on_the_ground/water_mm/1976-10-27") mm too. Its mean temperature from then to #f("21", "rules") December is #v("−4", "weather/model_snow_on_the_ground/temperature_28_october_to_21_december_c/1") °C. Against snow speak the two nearest rain gauges, #v("175", "weather/rain_gauges_27_october_to_21_december_1976/Tikanlik/km") and #v("239", "weather/rain_gauges_27_october_to_21_december_1976/Ruoqiang/km") km away, which had neither rain nor snow in this time #c("ghcn"). (Another file has rain at the nearest one on #f("30", "log") November, but its raw reports show a clear sky, so we take that for a coding error #c("gsod").) Weekly charts show no snow around the patch in November and December #c("robinson", "estilow"), but their squares are #f("190", "review") km wide. And a weak rest of the pattern was still there in March and April, when the model has no snow.

A thin cloud is not the answer either. On #f("2", "rules") December a white veil fits the patch worse than silt (by #v("9", "veil/areas/inner circle/dates/1976-12-02/veil_minus_silt") in chi-square), and no shadow belongs to it. On #f("21", "rules") December there is thin cloud just north of the patch (@fig-dates), and it may reach into its northern half. In the southern half the ground was #v("4.2", "veil/areas/southern half/dates/1976-12-21/red_pct") % brighter on that day and #v("7.5", "veil/areas/southern half/dates/1976-12-02/red_pct") % on #f("2", "rules") December. So the patch may have faded faster than the numbers for the whole circle say.

#figure(image("../figures/fig2_colour.png", width: 66%), caption: [Change of the patch in four bands, as reflectance, with the best fits of silt and of snow. The bars are the scatter of the control dates.]) <fig-colour>

== When it came and when it went

Test 2 is UNCLEAR. On #v("27", "summary/pictures/control_dates") control dates that show at least a fifth of the inner circle, the contrast lies between #v("−4.6", "place/test2/lowest") and #v("+3.3", "place/test2/highest") %, far from the limit of #f("+6.2", "rules") %, two thirds of the value of #f("2", "rules") December (@fig-dates). Pictures that show less are judged by the strength, and there one date reaches the limit: #v("22", "summary/late_1978/1978-11-22/day") November 1978, with #v("0.77", "summary/late_1978/1978-11-22/strength") ± #v("0.21", "summary/late_1978/1978-11-22/error").

That picture holds only the northern edge of the patch. The rules had asked for four such pictures of late 1978, to see whether the patch was still there (Test 3c). They do not agree: #v("0.35", "after/late_1978/dates/1978-11-04/strength") ± #v("0.32", "after/late_1978/dates/1978-11-04/error"), #v("0.14", "after/late_1978/dates/1978-11-13/strength") ± #v("0.15", "after/late_1978/dates/1978-11-13/error"), #v("0.77", "after/late_1978/dates/1978-11-22/strength") ± #v("0.21", "after/late_1978/dates/1978-11-22/error") and #v("0.48", "after/late_1978/dates/1978-12-01/strength") ± #v("0.25", "after/late_1978/dates/1978-12-01/error") on #f("4", "code"), #f("13", "code") and #f("22", "code") November and #f("1", "code") December. By the clear ground that the rule asks for, only the picture of #f("13", "code") November counts, and it says that the patch was temporary. But on the same strip of ground all four show more of the pattern (#v("0.39", "summary/on_the_ground_of_22_november_1978/late_1978/0") to #v("0.79", "summary/on_the_ground_of_22_november_1978/late_1978/1")) than any picture from before the test (at most #v("0.33", "summary/on_the_ground_of_22_november_1978/january_1973/1"), in January 1973, with the sun as low). We do not know why.

After the test the patch faded (@fig-time). Its strength was #v("0.87", "summary/dates/1976-12-21/strength") ± #v("0.13", "summary/dates/1976-12-21/error") on #f("21", "rules") December, #v("0.48", "summary/dates/1977-02-13/strength") ± #v("0.12", "summary/dates/1977-02-13/error") on #f("13", "rules") February and #v("0.34", "summary/dates/1977-04-07/strength") ± #v("0.14", "summary/dates/1977-04-07/error") on #f("7", "rules") April. At the end of April it was gone. The values of #f("2", "rules") and #f("3", "rules") March, #v("0.17", "summary/dates/1977-03-02/strength") and #v("0.55", "summary/dates/1977-03-03/strength"), come from pictures of two neighbouring orbits and show how far single values can be off. A small part of the winter values may come from the low sun alone. The #v("5", "summary/control_strength/low/dates") control dates with the sun below #f("30", "rules") degrees have a mean strength of #v("0.23", "summary/control_strength/low/mean"), the #v("22", "summary/control_strength/high/dates") others one of #v("0.03", "summary/control_strength/high/mean"). The contrast does not show this (#v("−0.6", "summary/control_strength/low/contrast_pct/mean") % on the low-sun dates).

#figure(image("../figures/fig3_dates.png", width: 100%), caption: [The same ground on twelve dates, against the middle value of all control pictures. The number in each title is the height of the sun. The circle has a radius of #f("10", "rules") km around C. Grey is outside the picture. The bright band north of the circle on #f("21", "rules") December is thin cloud. In 1977 other parts of the plain changed as well: the bright silt in the south and east from February on, an area in the east in May and a dark one in the west in September.]) <fig-dates>

#figure(image("../figures/fig4_time.png", width: 94%), caption: [Strength of the pattern of #f("2", "rules") December 1976 in all usable pictures, one for each date. The bars are one standard error. Open symbols: less than a tenth of the ground within #f("12", "rules") km of C is clear.]) <fig-time>

Test 3 is UNCLEAR. It asked first whether the patch was missing three days before the test, but the pictures of #f("14", "rules") and #f("15", "rules") November are clouded there. It asked second whether the ground had changed at all, whatever the sun does. The strong signals of December come from pictures with a sun of #f("22", "rules") degrees or less, and an older mark that shows only in slanting light would look the same. March 1977 against October 1976, both with the sun #f("30", "rules") to #f("32", "rules") degrees high, gives a strength of #v("0.23", "place/test3b/strength") ± #v("0.20", "place/test3b/error"). That is too weak for a pass.

Test 8 used a film picture of the spy satellite KH-9 from #f("20", "rules") November 1976, #v("3", "summary/days/film_after") days after the test. The frame ends #v("0.2", "summary/film/km_from_centre_to_the_frame") km north of C and holds #v("49", "summary/film/inner_circle_seen", scale: 100) % of the inner circle (@fig-film). The rules asked for a comparison with older frames of the same satellite. Those turned out to be poor, with clouds over C or bright bands, so the result, a strength of #v("1.14", "test8_kh9/strength") ± #v("1.14", "test8_kh9/error"), is UNCLEAR. Before we measured the frame at C we had added a second measure, which could count only against the claim. It compares the film directly with Landsat of #f("27", "rules") October and leaves a smooth trend free. We had chosen that trend on #v("28", "summary/film/places") other places of the frame, where the right answer is zero. The result is #v("0.53", "summary/film/strength") ± #v("0.15", "summary/film/error"), and the highest value at the other places is #v("0.33", "summary/film/highest_elsewhere"). A reviewing session showed that this number is too low, because the trend swallows a part of the patch and because it was not measured in blocks of a kilometre like all other strengths. In such blocks the same measure gives #v("0.85", "summary/film/on_blocks/strength") ± #v("0.29", "summary/film/on_blocks/error"), and between #v("0.55", "summary/film/on_blocks_range/0") and #v("1.14", "summary/film/on_blocks_range/1") with other trends. So the patch was probably there #v("3", "summary/days/film_after") days after the test, at about the strength of #f("2", "rules") December, with an error of about a third. The #v("28", "summary/film/places") places overlap, so the true error is rather larger.

#figure(image("../figures/fig5_kh9.png", width: 96%), caption: [The film of #f("20", "rules") November 1976 and Landsat of #f("2", "rules") December, both against Landsat of #f("27", "rules") October. The cross is C, the circle has a radius of #f("10", "rules") km. a: the film, matched to Landsat. The dark red strip along its southern edge is a fault of the film. b: Landsat on the same ground, up to #f("22", "rules") km from C. c: mean change by distance from C on this ground; the grey line marks #f("10", "rules") km. The high values of the film near C come from the strip.]) <fig-film>

We made two more checks after this result, and they do not count in the verdict. The light on the mountain slopes in the film shows that the sun stood #v("29", "summary/sun/film") degrees high, nearly as high as on #f("27", "rules") October (#v("31", "summary/sun/october")) and much higher than on #f("2", "rules") December (#v("22", "summary/sun/december")). (A first try gave #f("16", "review") degrees. It was wrong, because the mountains lay up to #f("1.2", "review") km off in our map of the film.) So the patch is not an old mark that shows only at low sun, and the ground probably changed between #f("27", "rules") October and #f("20", "rules") November. The film is also too bright in a strip about #f("3", "review") km wide along its southern edge, which runs through the patch. With up to #f("4", "review") km of this edge left out, the patch is still there, with #v("9.5", "kh9_edge/contrast_range_pct/0") to #v("14.4", "kh9_edge/contrast_range_pct/1") % against #v("9.1", "kh9_edge/landsat_range_pct/0") to #v("10.2", "kh9_edge/landsat_range_pct/1") % on the same ground on #f("2", "rules") December. Film of #f("6", "rules") November, before the test, could have refuted the claim, but its frames end #f("18", "log") to #f("30", "log") km west of C.

== Where the test was

Test 7 passed, and it decides the verdict. When all other tests were done, we had no record of the burst point that did not come from earthquake stations, and the verdict was UNDETERMINED. Then we opened Hui Zhang's book, in a public book search that shows extracts of it. Its table of all tests gives the place “G0” for this test. A note says that most air bursts had their ground zero in the target circle, with a radius of #f("160", "zhang") m around G0 at #f("40°47′12.03″", "zhang") N, #f("89°43′34.43″", "zhang") E. Another passage says that all air drops were aimed there, and that only a missile test of 1966 was not #c("zhang"). This point lies inside the patch (@fig-places), #v("3.3", "summary/km_from_centre/G0") km from C. It is #v("2.6", "summary/centre/km_from_the_target/0") to #v("2.8", "summary/centre/km_from_the_target/1") km from the centre of the flat disc that fits the change best, and that centre is known to about a kilometre. Our rule asked for #f("8", "rules") km.

#figure(image("../figures/fig6_places.png", width: 63%), caption: [Known places on the change map of #f("2", "rules") December 1976. Circles: targets and places of tests from the book, from US papers and from satellite pictures. “GZ” is the American name for a ground zero. Crosses: seismic positions of this test. NEIS is a US earthquake service, whose solution the bulletin calls less reliable. The British position is read from a drawing. Broken line: the #f("95", "rules") % error area that Gupta gives for his position. Dotted line: the #f("90", "isc") % error area of the bulletin as computed today. The solid circle has a radius of #f("10", "rules") km around C.]) <fig-places>

The book was hardly a risk for the claim. We already knew that the range's target for air drops lies inside the patch. An American cable of 1970 had told us #c("cableaug"), and so had Wikipedia, which cites this same book for a bomb drop of 1968 #c("wiki"). We knew #f("5", "review") places of tests and targets on the range, and all of them lie #f("3", "review") to #f("6", "review") km from C. What was open was only whether the bomb of 1976 was aimed there. A brief for the US president from May 1973 speaks of preparations at a new ground zero, “GZ-5”, whose place we do not know #c("pdb"). The rule was one-sided as well. A record far from C needed a stated accuracy to count as a fail, a near one needed none. So this is no independent test. It only says how much the place is worth, and we measure that in another way below.

More things weaken it. G0 is where the bomb was aimed, not where it burst. The hydrogen bomb of June 1967 missed the target by #f("65", "zhang2024") m by one source #c("zhang2024") and by #f("315", "china1967") m by another #c("china1967"). The book tells of a bomb that burst away from it in 1972 and of one that failed and fell #f("6", "zhang") km away in 1979 #c("zhang"). We read the book only in extracts, and we went on looking after a verdict that did not allow us to publish. The rule was older than the search, but after a better verdict we might have stopped. The book also gives this target for the test of #f("27", "gupta") June 1973, while Gupta found that test in Landsat pictures #v("7", "summary/km_from_G0/test_1973") km further east #c("gupta"). We think that the book is wrong there, because the brief about “GZ-5” was written a month before that test. Then it may be wrong about 1976 as well. If the bomb of 1976 was meant for Gupta's place, that place is #v("4.7", "summary/km_from_centre/test_1973") km from C and also inside the patch. If the book is right about 1973, Gupta's seismic position of 1976 moves with it, because he measured it from that of 1973. It then lies #v("22", "seismic/km_from_patch_if_the_1973_test_was_at_G0") km from C.

The target itself is well supported, and it was in use that autumn. American analysts saw a marker for air drops being repaired in August 1970, #v("1.1", "summary/km_from_G0/GZ2") km from the point in the book #c("cableaug", "cablesep"). Two of our sessions were given KH-9 pictures without dates and without a word about tests. Both marked the same spot in the picture of #f("11", "rules") September 1976, #v("83", "summary/target_in_the_film/metres_from_G0/0") and #v("71", "summary/target_in_the_film/metres_from_G0/1") m from that point, and were about half sure of it. The first saw a tight group of bright dots, perhaps a camp. The second saw a ring with a cross (@fig-target). They were not fully blind. A note had told the first one the name of the range, and the second one guessed it. The marking was probably made for the air test of #f("26", "rules") September 1976, #f("15", "review") days after that picture, and the one of 1977 for the test of the day after. Neither session found a burst mark that counts, so the film says nothing about the burst point.

#figure(image("../figures/fig7_target.png", width: 80%), caption: [The target G0 in three film pictures, #f("4", "code") by #f("4", "code") km, north up. It is freshly marked in September 1976 and in September 1977 and faint in July 1977. The blocks come from the strong compression of the public versions.]) <fig-target>

Landsat shows the use of the target too. On #f("10", "rules") October 1976, #v("14", "after/small_disc/days_after_that_test") days after that test, a small bright disc lies around G0, with a radius of #v("2.2", "after/small_disc/disc_of_10_october/radius_km") km and #v("6.9", "after/small_disc/disc_of_10_october/height_pct") % brighter than usual. None of more than #v("500", "summary/small_disc/other_places/0", digits: -2) other places has such a step in the two pictures of that day. At the end of October most of it was gone. The test may have made it, or people who worked at the target. The film of #f("11", "rules") September cannot tell whether it was there before. It changes our contrast by only #v("0.3", "after/small_disc/disc_of_10_october/effect_on_the_main_contrast_pct") % and does not explain a patch #v("25", "summary/size/diameter_km") km wide. But it suggests that the use of the range can brighten this ground, and that such a mark fades within weeks.

Earthquake stations do not settle the place, because their positions do not agree with each other. Gupta puts the test #v("16", "summary/km_from_centre/gupta") km south-west of C, with a small #f("95", "rules") % error area that holds neither C nor G0 #c("gupta"). The bulletin of the International Seismological Centre lists the same position as a reference event that is known to #f("5", "gt") km #c("isc", "gt"). If that is right, the bomb did not burst at G0, which is #v("13", "summary/km_from_G0/gupta") km away. But it is Gupta's own position and no second measurement. The bulletin as it stood in 1995 has the test #v("8", "seismic/rows/1/km_from_patch") km west of C, and a British solution drawn in Gupta's study about #v("28", "seismic/rows/10/km_from_patch") km south-west. The bulletin has since been computed anew. It now puts the test #v("16", "seismic/rows/3/km_from_patch") km north-east of C, and its #f("90", "isc") % error area, about #f("126", "isc") by #f("40", "isc") km, holds both C and G0 #c("isc"). In Gupta's study the #v("5", "seismic/other_air_bursts/count") other air bursts lie #v("6", "seismic/other_air_bursts/nearest_to_G0_km") to #v("31", "seismic/other_air_bursts/farthest_from_G0_km") km from G0, each further than its error area allows. Either those bombs had other targets, or the error areas are too small. We made this comparison after the verdict, and P was not changed.

== How often nature does it

Test 5 is UNCLEAR, and it shows the weakest point of the claim. We laid the same circles on #v("10,460", "summary/lookalikes/trials") places in the deserts around, in #v("120", "summary/lookalikes/pairs") pairs of successive pictures whose later one has the sun below #f("30", "rules") degrees. In #v("304", "summary/lookalikes/hits") cases, or #v("2.9", "summary/lookalikes/rate", scale: 100) %, the contrast rose by #f("6.2", "rules") % or more, two thirds of the rise at the patch. The upper limit is #v("3.6", "summary/lookalikes/rate_upper95", scale: 100) %, and the rule allowed #f("2.5", "rules") % for a pass. In #v("376", "summary/lookalikes/darker_hits") cases it fell as much. Of #v("368", "summary/lookalikes/windows") windows of the size that the first session had searched, #v("92", "summary/lookalikes/windows_with_hit") hold at least one such rise. That is #v("25", "summary/lookalikes/window_rate", scale: 100) %. In #v("13", "summary/lookalikes/window_rate_as_strong", scale: 100) % of the windows a place rises as much as our patch.

Two details of this count helped the claim. In #v("30", "summary/lookalikes/windows_with_lasting_hit") windows the rise is still there in the next clear picture, and the rule counts only these. But #v("131", "summary/other_choices/hits_not_judged") of the #v("304", "summary/lookalikes/hits") rises have no later picture, and they were counted as if they had gone. Of the other #v("173", "summary/other_choices/hits_judged"), #v("70", "summary/other_choices/hits_lasting") lasted. And nature had to hit a fixed net of places #f("10", "code") km apart, while the centre of our patch was chosen freely. With free centres #v("36", "targets/windows/net_of_2_km/rate", scale: 100) % of the windows hold such a rise.

This plain changes without a test too. Between #f("7", "code") April and #f("31", "code") May 1977 a circle of the same size, #v("17", "after/plain/highest/km_from_C") km from C, rose by #v("8.1", "after/plain/highest/pct") %, and between #f("14", "code") March and #f("12", "code") June 1973 one #v("20", "after/plain/lowest/km_from_C") km away fell by #v("11.1", "after/plain/lowest/pct", scale: -1) %. Our blind session (Test 6, below) found such changes as well, among them a bright area #v("26", "summary/blind_look/other_areas/4/diameter_km") km wide at the end of May 1977 and a dark one of #v("22", "summary/blind_look/other_areas/5/diameter_km") km in September 1977. It thought of drying ground, salt and moisture. We cannot rule these out for our patch. Against them speaks that the contrast of December 1976 is higher than on all #v("27", "summary/pictures/control_dates") control dates, which include dry summers.

Wind is the other natural cause to think of. Gupta writes of winds of #f("65", "gupta") to #f("77", "gupta") km/h (#f("18", "gupta") to #f("21", "gupta") m/s) on about #f("80", "gupta") days a year on the range #c("gupta"). In the weather model ERA5 one windy day falls between the last picture without the patch and the film that shows it. It is #f("12", "review") November, #v("5", "summary/windy_days/days_before_the_test/0") days before the test, with #v("7", "summary/windy_days/hours/0") hours above #f("10", "code") m/s and gusts of #v("18", "summary/windy_days/gust_ms/0") m/s. The weather stations around, #v("239", "weather/stations_above_10_ms_27_october_to_20_november_1976/km/0") to #v("425", "weather/stations_above_10_ms_27_october_to_20_november_1976/km/1") km away, had more. On #v("15", "weather/stations_above_10_ms_27_october_to_20_november_1976/days_at_one_or_more") days of this time at least one of them reports more than #f("10", "code") m/s. But stronger wind left no such patch at other times. Between #v("15", "weather/wind_between_other_pictures/others") other pairs of clear pictures the contrast at C never rose by more than #v("3.8", "weather/wind_between_other_pictures/highest_rise_pct") %, although #v("10", "weather/wind_between_other_pictures/others_with_more_wind") of them had more windy hours in the model, up to #v("75", "weather/wind_between_other_pictures/most_hours").

== A look by someone who did not know

Test 6 is UNCLEAR. A new session of the AI got the #v("68", "summary/blind_look/pictures") usable pictures from #v("44", "summary/pictures/usable_dates") days under random names, with the height of the sun, but without dates, place or a word about tests. It was asked which areas change in brightness. It put this patch first of #v("8", "summary/blind_look/areas"), #v("1.1", "summary/blind_look/km_from_centre") km from C, called it a change of the ground, and named #v("7", "summary/blind_look/dates") dates for it, all after the test. Our rule allowed only two dates besides those of December. So it punished a patch that fades slowly, and that was a bad rule. If it had asked for dates after the test only, the result would have been PASS. It counts as UNCLEAR. The session was not fully blind either. A line of the author's notes, loaded at its start, named Lop Nur, and it took that for the place. It is also the same AI model as ours and not an independent person.

== The verdict

#figure(
  table(columns: (1fr, auto, auto, auto), align: (left, right, right, right),
    table.hline(stroke: 0.8pt),
    [*Number*], [*By the rule*], [*Stricter*], [*Least favourable*],
    table.hline(stroke: 0.4pt),
    ..json("../results/verdict.json").factors.flatten(),
    table.hline(stroke: 0.4pt),
    [Odds: m times P, divided by w, times the numbers of the tests], [#v("53", "summary/odds/central")], [#v("18", "summary/odds/strict")], [#v("0.22", "verdict/odds/1")],
    [*Probability that the test made the patch*], [*#v("98.2", "verdict/central", scale: 100) %*], [*#v("94.6", "verdict/central_strict", scale: 100) %*], [*#v("17.7", "verdict/least_favourable", scale: 100) %*],
    table.hline(stroke: 0.8pt),
  ),
  caption: [How the probability comes about. Test 1 had to pass. w comes from Test 5: the number of windows with a rise plus #f("0.5", "rules"), divided by the number of windows plus #f("1", "rules"). The first column counts only rises that last, the second all, and the third takes the upper limit. In the last column each number of a passed test is replaced by its square root, so that a pass counts for less.],
) <tab-odds>

The verdict is SUPPORTED (@tab-odds). Both counts are above #f("90", "rules") %, and no test failed. We take the stricter value of #v("95", "verdict/central_strict", scale: 100) % as our answer, because the rule behind the #v("98", "verdict/central", scale: 100) % is too kind to the claim. The verdict is not firm. The odds of the stricter count are #v("18", "summary/odds/strict") to #f("1", "code"), and #v("9", "summary/other_choices/limit_of_the_odds") to #f("1", "code") is the least that the verdict needs. So one factor of two is enough to lose it. @tab-choices shows this. Someone who thinks that the place spoke against the test before the book, or that such a test leaves a mark in only one case of ten, will not call the claim supported.

#figure(
  table(columns: (1fr, auto), align: (left, right),
    table.hline(stroke: 0.8pt),
    [*What is changed*], [*Stricter probability*],
    table.hline(stroke: 0.4pt),
    [nothing, as the rules say], [#v("94.6", "verdict/central_strict", scale: 100) %],
    [the centre of a natural patch is as free as that of ours], [#v("92.4", "summary/other_choices/free_centre", scale: 100) %],
    [the same, and only ground nearly as even as here can carry such a patch], [#v("88.8", "summary/other_choices/free_centre_and_smaller_factor", scale: 100) %],
    [m, or the number of Test 4 or of Test 7, is half as large], [#v("89.8", "summary/other_choices/m_half", scale: 100) %],
    [m at its less favourable end (#f("0.1", "rules"))], [#v("87.6", "summary/strict_one_number_changed/m", scale: 100) %],
    [each pass counts only with its square root], [#v("79.7", "summary/strict_one_number_changed/tests", scale: 100) %],
    [P at its less favourable end (#f("0.5", "rules"))], [#v("74.6", "summary/strict_one_number_changed/P", scale: 100) %],
    [without the book], [#v("63.8", "summary/without_the_book/strict", scale: 100) %],
    [one measured number instead of w, P and Test 7 (see the text)], [#v("82.7", "summary/other_choices/measured_lowest", scale: 100) to #v("97.3", "summary/other_choices/measured_highest", scale: 100) %],
    [the same with m at its less favourable end], [#v("65.7", "summary/other_choices/measured_low_m_lowest", scale: 100) to #v("93.5", "summary/other_choices/measured_low_m_highest", scale: 100) %],
    table.hline(stroke: 0.8pt),
  ),
  caption: [What becomes of the stricter probability if one thing is changed. The verdict needs #f("90", "rules") %. All lines but the first were worked out after the verdict.],
) <tab-choices>

By the kinder count the probability without the book is #v("84", "summary/without_the_book/central", scale: 100) %, and with the least favourable numbers it is #v("6", "summary/without_the_book/least", scale: 100) %. P moves the kinder count most. At its less favourable end alone it gives #v("89.9", "verdict/one_number_changed/P", scale: 100) %.

P and the pass of Test 7 together give a factor of #v("30", "summary/factor_in_the_rules") for the place. We checked it in two ways, both after the verdict. If a natural patch could lie anywhere in the window with the same chance, its centre would be within #f("8", "rules") km of G0 in #v("3.4", "summary/share_of_window_within_8_km_of_G0", scale: 100) % of all cases, and that is the same factor. The other way needs neither w nor P. We put pretended targets on the pictures of Test 5 and counted how often nature alone makes a rise of #f("6.2", "rules") % or more within #f("8", "rules") km of such a point, while the ground further out stays as quiet as here. The numbers of our rules come to #v("0.84", "targets/replaces", scale: 100) %. The count gives #v("3.1", "targets/targets/0/rate", scale: 100) % in all windows, and #v("0.4", "targets/targets/60/rate", scale: 100) to #v("0.8", "targets/targets/45/rate", scale: 100) % in those that are at least #f("45", "code") % ground that can carry a patch. In our window that share is #v("75", "targets/our_window/share_of_the_window_that_can", scale: 100) %. The low values rest on few cases, #v("12", "targets/targets/60/cases") for the lowest. With this number in place of w, P and Test 7 the stricter probability is #v("83", "summary/other_choices/measured_lowest", scale: 100) to #v("97", "summary/other_choices/measured_highest", scale: 100) %.

Three more things speak for the test. They are in no rule and in no number, because a reviewing session pointed them out after the verdict. We measured them again. The film shows the patch at about full strength three days after the test. Stronger wind left nothing like it. And the patch is rounder than nearly all natural ones. A flat disc explains #v("55", "targets/round/patch/share", scale: 100) % of its change map. For #v("290", "targets/round/natural") natural cases the middle value is #v("24", "targets/round/median", scale: 100) %, and only #v("5", "targets/round/as_round") of them are as round. One more idea did not help. Dark ground gained more than bright ground, as under a thin layer of dust, but it did so on the control dates too. We also looked for a tail of the patch in the direction of the wind after the test and found nothing that stands out.

= What speaks against it

- Nature makes such patches, also on this plain, and it had a chance to make this one. There is no clear picture from the #v("21", "summary/days/october_picture_before") days before the test, and a windy day falls into that time.
- The other large air test with Landsat pictures left no such patch. The test of #f("27", "inr") June 1973 had about #f("2.4", "inr") megatons and burst about #f("7,000", "inr") feet above the ground #c("inr"). The picture of #f("30", "rules") June has a contrast of #v("+1.3", "summary/dates/1973-06-30/contrast_pct") % and a strength of #v("0.31", "summary/dates/1973-06-30/strength") ± #v("0.15", "summary/dates/1973-06-30/error"). Gupta found the place of the test in that same picture, so there was some trace, but no wide bright patch. The sun was #v("61", "summary/dates/1973-06-30/sun") degrees high, and this may hide such a change. We cannot check that.
- The first session had predicted a mark at another place, and that prediction failed. Nobody had predicted this one.
- The seismic position that the bulletin calls a reference lies #v("16", "summary/km_from_centre/gupta") km from C.
- The weather model has thin snow on the ground on every winter day on which the patch is seen.
- In late 1978 the northern edge of the patch looks a little as it did in December 1976, and we do not know why.
- The place in the book is a target. No measured burst point is known to us.
- We do not know what made the ground brighter, and we have not modelled it. Dust that the blast raised and that settled again would be our guess. Silt brought by the wind would have the same colour.
- C and the circles were chosen after the change had been seen. Tests 5 and 6 were made for this reason, and neither of them is a clear pass.
- m, P and the numbers for the tests are judgements, and the verdict changes with them.
- The programs, the tests, the blind looks, the reviews and this text come from the same AI model.

= What could settle it

The film of #f("20", "rules") November 1976 can be ordered as a full scan from the US Geological Survey for #f("30", "kh9") dollars #c("kh9") (frame D3C1212-400951F009). It shows things of about a metre. Streaks, burnt ground or things blown over that point to one centre would speak for the test, and dunes or ripples of fresh dust for the wind. The next frames of the same pass, which would show the centre of the patch, are missing from the catalogue. Zhang's book, read in full, could change the most important line of this paper, and the sixth chapter of Gupta's thesis the claim that nobody has reported the patch. The records of this test from #f("10", "afrl2015") earthquake stations in Kazakhstan and Kyrgyzstan have been digitised #c("afrl2015"). Together with records of the test of 1973, whose place is known from Landsat, they could give a better position. A sharper measure of natural patches, fixed in advance and tried on new pictures, would replace the weakest test. The best evidence would be a Chinese record of the burst point.

= How AI was used

This work was done almost entirely by an AI system. Claude, a model made by Anthropic, found the patch in an earlier session. New sessions wrote the rules and the programs, fetched the data, searched the literature, ran the tests and wrote this text. Separate sessions made the three blind looks and the search of the literature. Two more were given the finished repository and told to find what is wrong with it. They found no fatal error, but #f("22", "review") serious and #f("27", "review") smaller points, among them the story of the book, the first number in the abstract, the strength in the film and the size of the seismic error area. This text is the corrected one, and REVIEW.md answers each point. All sessions ran the same model, Claude Opus 5.6, so they may share the same blind spots. The Git history covers two days. Its entries carry only the author's name, but Claude made them. The author set the question and the conditions and decides what is published. No outside expert has reviewed this work.

= Data and code

Everything is at #link(meta.repo). One command, rebuild.sh, works out the results again, compares them with those in the repository, draws the figures and builds this paper. For Tests 1 and 4 it starts from small exact cut-outs of the original pictures. For Tests 2, 3, 5 and 8 it starts from prepared maps and lists, for Test 5 from the list of all #v("10,460", "summary/lookalikes/trials") cases. So it cannot find an error in the steps before that. To check those one has to fetch the originals, about #f("6", "review") GB for Test 5 alone. The programs for this are in the repository. The build also compares every computed number in this text with the results, and all other numbers with tables that say where they come from. It cannot read the outside sources, and it cannot judge whether a sentence is true.

The code is under the MIT licence and the text under CC BY 4.0. The data belong to their archives, and data/README.md lists the terms and the credits of each. The Landsat and KH-9 pictures come from the US Geological Survey. This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.

// REFERENCES
#pagebreak(weak: true)
#heading(numbering: none)[References]
#set text(8.2pt)
#set par(justify: false, leading: 0.44em, spacing: 0.48em)
#let half = calc.ceil(REFS.len() / 2)
#let list(from, to) = for (i, r) in REFS.enumerate().slice(from, to) [
  #block(above: 0.62em, breakable: false)[#grid(columns: (1.8em, 1fr), [#(i + 1).], [#r.text #link(r.url)])#label("ref" + str(i + 1))]
]
#grid(columns: (1fr, 1fr), gutter: 1.6em, list(0, half), list(half, REFS.len()))
