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

#block(inset: (x: 1.2em, y: 0.6em))[
  #set text(9.5pt)
  *Abstract.* On #f("17", "rules") November 1976 China made its largest nuclear test, about #f("4", "telegadas") megatons, in the air above its range near Lop Nur. In a Landsat 2 picture taken #v("15", "summary/days/december_picture_after") days later, a round patch of gravel plain on the range, #v("22", "summary/blind_look/diameter_km") to #v("25", "summary/size/diameter_km") km across, is #v("9", "summary/dates/1976-12-02/contrast_pct") % brighter in red light than #v("36", "summary/days/between") days before. Did the test make it? An earlier session of the AI system that wrote this paper had found the patch and read it as the mark of the test. We checked that claim with eight tests. The rules of each were on GitHub, in a private repository, before its data were opened. Three tests passed, none failed, and five gave no clear answer. The change is in the original files, and its colours are those of bright silt, not of snow. A book of 2025 gives the range's target for air drops as the place of the test, #v("3.3", "summary/km_from_centre/G0") km from the centre of the patch. A photograph from an American spy satellite probably shows the patch #v("3", "summary/days/film_after") days after the test. But nature makes such patches too. Of all windows as large as the one that was searched, #v("25", "summary/lookalikes/window_rate", scale: 100) % hold a place that brightened by at least two thirds as much between two pictures at low sun, and a windy day came #v("5", "summary/windy_days/days_before_the_test/0") days before the test. By our rules the probability that the test made the patch is #v("98", "verdict/central", scale: 100) %. Counted more strictly it is #v("95", "verdict/central_strict", scale: 100) %, and with the least favourable numbers #v("18", "verdict/least_favourable", scale: 100) %. The verdict is “supported”, not confirmed. It hangs on the book, which we opened after a first verdict of “undetermined” (#v("84", "summary/without_the_book/central", scale: 100) and #v("64", "summary/without_the_book/strict", scale: 100) %) and read only in search extracts. It also hangs on two numbers that are our judgement. With either of them at its less favourable end, the stricter value falls below the #f("90", "rules") % that the verdict needs. We found no earlier report of the patch. But a thesis of 1995 lists the Landsat pictures from shortly before and after this test, and we could not read that part of it.
]

= The test and the patch

At #f("06:00", "telegadas") UTC on #f("17", "telegadas") November 1976 a nuclear weapon of about #f("4", "telegadas") megatons exploded over China's test range near Lop Nur #c("telegadas"). In a list of the United Nations it is the only Chinese test of #f("4", "unscear") megatons or more #c("unscear"), and a US report of 1977 calls it the largest so far #c("epa"). A memorandum for the national security adviser of the US president, written on the same day, says that the test had been expected and that the explosion was so high that little of it touched the ground #c("memo"). China announced a new hydrogen bomb test and gave no place, no strength and no height #c("peking"). Hui Zhang's technical history of the Chinese programme, published in 2025, says that an aircraft dropped the bomb, that it burst at #f("3,500", "zhang") m, and that it had about #f("4.5", "zhang") megatons #c("zhang").

Air explosions can leave marks that a satellite sees. In Nevada there are round scars of burnt desert plants around the places of air tests of 1958 and before, each below #f("50", "zimmerman") kilotons. After more than #f("30", "zimmerman") years they had not healed #c("zimmerman"). Vipin Gupta found the place of the Chinese test of #f("27", "gupta") June 1973 by comparing Landsat pictures from before and after it #c("gupta"). He and Rich found the place of China's first test, of 1964, in a picture of a spy satellite #c("guptarich"). For the test of November 1976 we found no such report, in #f("88", "log") web searches, #f("27", "log") of them in Chinese, and in declassified papers of the CIA. But we were not the first to think of it. The list of tables in Gupta's thesis of 1995 names one with the Landsat pictures taken shortly before and after this test #c("thesis"). None of them is among the pictures that the thesis says it used. We could read only the beginning of the thesis, because the rest needs a login. So we cannot rule out that Gupta saw the patch before us.

In December 2026 an earlier session of Claude, the AI system that also wrote this paper, looked through Landsat pictures of the range for marks of tests. It found a bright patch in a picture from after the test of November 1976 (@fig-patch), centred at #f("40.8070", "rules") N, #f("89.7551", "rules") E. We call this point C. It gave #f("95", "review") % for the change being real and #f("70", "review") % for the test being its cause. This paper is the check of that claim. New sessions of the same system did it, with new programs and with the original files. REVIEW.md in the repository lists what they found wrong in the first work and in their own.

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
    [Weather: model ERA5 #c("era5", "openmeteo", "arco"), station reports #c("gsod", "ghcn"), weekly snow charts #c("robinson", "estilow")], [October 1976 to May 1977], [beside Tests 4 and 5],
    [Height model Copernicus DEM #c("cdem")], [the mountains north of the patch], [sun height in the film],
    [Books, reports, seismic bulletins], [see “Where the test was”], [Test 7],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Data. Addresses, times, sizes and checksums of all files are in the repository.],
) <tab-data>

= Method

== Measuring the patch

Our main band is red light (band 5). Each picture is moved by whole points onto that of #f("27", "rules") October 1976. Bad scan lines are taken out. A straight line then matches its brightness to that picture on the ground more than #f("22", "rules") km from C. This takes out most of what the height of the sun and the sensor do. The contrast is the mean change within #f("10", "rules") km of C minus the mean change between #f("14", "rules") and #f("22", "rules") km, in percent of the brightness on #f("27", "rules") October. Many pictures show only a part of the patch. For them we use the strength, which says how much of the pattern of #f("2", "rules") December is in the change map of a picture: #f("1", "rules") on that day, #f("0", "rules") if there is nothing of it. Its error is the scatter of the same number on the control dates. These are all dates before the test and all more than six months after it.

== Rules first, data second

Each test had its question, its data and its limits for PASS, FAIL and UNCLEAR written down in PREDICTIONS.md and sent to GitHub before we opened the data (@tab-order). The repository was private at the time. Four addenda followed, each before the data that it deals with. Once a result was in, its rule was not changed. Two rules turned out to be bad, one for Test 6 and one that turns Test 5 into odds. Both are named below. PREDICTIONS.md also says what we knew at the start: the measurements of the first session, the list of pictures and the seismic positions. The point C and the three circles came from the first session, which chose them after it had seen the change.

#figure(
  table(columns: (1fr, auto, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Rules on GitHub*], [*Data opened*], [*Result committed*],
    table.hline(stroke: 0.4pt),
    ..json("../results/timeline.json").rows.map(r => (r.name, r.on_github, r.opened, r.result)).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Order of events, in UTC on #f("24", "rules") December 2026. Only the times of the rules come from outside, from GitHub's record of when it got them. Those of the data are our own record, and those of the results are from the Git history.],
) <tab-order>

== From tests to a probability

We work out the odds that this test made the patch, against everything else: m times P, divided by w, times one number for each test (@tab-odds). m is the chance that such a test leaves a mark that Landsat sees two weeks later. P says how much the place spoke for the test when we began. C lies #f("3", "rules") and #f("5", "rules") km from the places of the tests of 1964 and 1973, but #f("8", "rules"), #f("16", "rules") and #f("27", "rules") km from the three seismic positions that we knew. m and P are judgements. We fixed them before the tests, each with a central and a least favourable value. w is the chance that nature puts such a patch anywhere into a window of #f("80", "rules") by #f("75", "rules") km, the size that the first session had searched, between two pictures. It is measured in Test 5. That the first session had also looked at other tests does not change these odds, because they are about this one patch. The large test of 1973, which left no such patch, is part of m.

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

== The change is real, and it is not snow

Test 1 passed. The contrast on #f("2", "rules") December is #v("+9.27", "test1_files/collection2/as_they_are/B5/contrast_pct") % in the present files of the US Geological Survey and #v("+9.26", "test1_files/collection1/as_they_are/B5/contrast_pct") % in the older ones, which we took from another host. With bad scan lines taken out it is #v("+9.1", "summary/dates/1976-12-02/contrast_pct") %. One number of the first session did not fit. In band 6, in the near infrared, the rise was only #v("2", "test1_files/collection2/as_they_are/B6/contrast_pct") %. Bad scan lines had caused that. Without them the bands 4 to 7 rise by #v("5.9", "test1_files/collection2/bad_points_out/B4/contrast_pct"), #v("9.1", "test1_files/collection2/bad_points_out/B5/contrast_pct"), #v("10.0", "test1_files/collection2/bad_points_out/B6/contrast_pct") and #v("10.5", "test1_files/collection2/bad_points_out/B7/contrast_pct") %.

Test 4 passed. We fitted the change in four bands with the difference between snow and this ground, and with the difference between the bright silt beside the plain and this ground (@fig-colour). On #f("2", "rules") and #f("21", "rules") December snow fits worse, by #v("14.0", "test4_snow/dates/1976-12-02/as_it_is/snow_minus_silt") and #v("14.2", "test4_snow/dates/1976-12-21/as_it_is/snow_minus_silt") in chi-square, where the rule asked for #f("6", "rules"). The two nearest rain gauges, #v("175", "weather/rain_gauges_27_october_to_21_december_1976/Tikanlik/km") and #v("239", "weather/rain_gauges_27_october_to_21_december_1976/Ruoqiang/km") km away, had neither rain nor snow on any day from #f("27", "rules") October to #f("21", "rules") December #c("ghcn"). Weekly snow charts show no snow around the patch in November and December #c("robinson", "estilow"), but their squares are #f("190", "review") km wide. The weather model ERA5 has #v("0.9", "weather/era5/27 Oct to 2 Dec 1976/snowfall_cm") cm of new snow on #f("8", "review") November and a thin rest of it on #f("2", "rules") December. So a small doubt remains.

A thin cloud is not the answer either. On #f("2", "rules") December a white veil fits the patch worse than silt by #v("9", "veil/areas/inner circle/dates/1976-12-02/veil_minus_silt") in chi-square, and no shadow belongs to it. On #f("21", "rules") December there is thin cloud just north of the patch (@fig-dates). It may reach into its northern half, so the values of that day are less sure.

#figure(image("../figures/fig2_colour.png", width: 66%), caption: [Change of the patch in four bands, as reflectance, with the best fits of silt and of snow. The bars are the scatter of the control dates.]) <fig-colour>

== When it came and when it went

Test 2 is UNCLEAR. On #v("27", "summary/pictures/control_dates") control dates that show at least a fifth of the inner circle, the contrast lies between #v("−4.6", "place/test2/lowest") and #v("+3.3", "place/test2/highest") %, far from the limit of #f("+6.2", "rules") %, two thirds of the value of #f("2", "rules") December (@fig-dates). Pictures that show less are judged by the strength, and there one date reaches the limit. It is #v("22", "summary/late_1978/1978-11-22/day") November 1978, with #v("0.77", "summary/late_1978/1978-11-22/strength") ± #v("0.21", "summary/late_1978/1978-11-22/error"). The picture is cloudy, and only #v("10", "summary/late_1978/1978-11-22/clear_share", scale: 100) % of the ground within #f("12", "rules") km of C is clear in it. A clearer picture from #v("13", "summary/late_1978/1978-11-13/day") November gives #v("0.14", "summary/late_1978/1978-11-13/strength") ± #v("0.15", "summary/late_1978/1978-11-13/error"). We think that clouds are to blame, but the rule says UNCLEAR.

After the test the patch faded (@fig-time). Its strength was #v("0.87", "summary/dates/1976-12-21/strength") ± #v("0.13", "summary/dates/1976-12-21/error") on #f("21", "rules") December, #v("0.48", "summary/dates/1977-02-13/strength") ± #v("0.12", "summary/dates/1977-02-13/error") on #f("13", "rules") February and #v("0.34", "summary/dates/1977-04-07/strength") ± #v("0.14", "summary/dates/1977-04-07/error") on #f("7", "rules") April. At the end of April it was gone. The values of #f("2", "rules") and #f("3", "rules") March, #v("0.17", "summary/dates/1977-03-02/strength") and #v("0.55", "summary/dates/1977-03-03/strength"), come from pictures of two neighbouring orbits and show how far single values can be off. The strongest wind of that winter in ERA5 up to February came on #v("23", "summary/strongest_later_wind/days_of_december/0") and #v("24", "summary/strongest_later_wind/days_of_december/1") December, with up to #v("13", "summary/strongest_later_wind/ms") m/s, just after the last picture of the bright patch.

#figure(image("../figures/fig3_dates.png", width: 100%), caption: [The same ground on ten dates, against the middle value of all control pictures. The circle has a radius of #f("10", "rules") km around C. Grey is outside the picture. The bright band north of the circle on #f("21", "rules") December is thin cloud. In February to April 1977 the bright silt in the south and east had changed too.]) <fig-dates>

#figure(image("../figures/fig4_time.png", width: 94%), caption: [Strength of the pattern of #f("2", "rules") December 1976 in all usable pictures that show at least a fifth of the inner circle, one for each date. The bars are one standard error.]) <fig-time>

Test 3 is UNCLEAR. It asked first whether the patch was missing three days before the test, but the pictures of #f("14", "rules") and #f("15", "rules") November are clouded there. It asked second whether the ground had changed at all, whatever the sun does. All strong signals come from pictures with a sun of #f("22", "rules") degrees or less, and an older mark that shows only in slanting light would look the same. March 1977 against October 1976, both with the sun #f("30", "rules") to #f("32", "rules") degrees high, gives a strength of #v("0.23", "place/test3b/strength") ± #v("0.20", "place/test3b/error"). That is too weak for a pass.

Test 8 used a film picture of the spy satellite KH-9 from #f("20", "rules") November 1976, #v("3", "summary/days/film_after") days after the test. The frame ends #v("0.2", "summary/film/km_from_centre_to_the_frame") km north of C and holds #v("49", "summary/film/inner_circle_seen", scale: 100) % of the inner circle (@fig-film). The rules asked for a comparison with older frames of the same satellite. Those turned out to be poor, with clouds over C or bright bands, so the result, #v("1.14", "test8_kh9/strength") ± #v("1.14", "test8_kh9/error"), is UNCLEAR. Before we measured the frame at C we had added a second measure, a direct comparison with Landsat of #f("27", "rules") October. We had tried it on #v("28", "summary/film/places") other places of the frame, where the right answer is zero, and had decided that it could count only against the claim. It gives #v("0.53", "summary/film/strength") ± #v("0.15", "summary/film/error"), and the highest value at the other places is #v("0.33", "summary/film/highest_elsewhere"). So the patch was probably there #v("3", "summary/days/film_after") days after the test.

We made two more checks after this result, and they do not count in the verdict. The light on the mountain slopes in the film shows that the sun stood #v("29", "summary/sun/film") degrees high. That is nearly as high as on #f("27", "rules") October (#v("31", "summary/sun/october")) and much higher than on #f("2", "rules") December (#v("22", "summary/sun/december")). So the patch is not an old mark that shows only at low sun. The ground changed between #f("27", "rules") October and #f("20", "rules") November. The film is also too bright in a strip about #f("3", "review") km wide along its southern edge, which runs through the patch. With up to #f("4", "review") km of this edge left out, the patch is still there, with #v("9.5", "kh9_edge/contrast_range_pct/0") to #v("14.4", "kh9_edge/contrast_range_pct/1") % against #v("9.1", "kh9_edge/landsat_range_pct/0") to #v("10.2", "kh9_edge/landsat_range_pct/1") % on the same ground on #f("2", "rules") December. Whether it grew or faded between these two days we cannot say.

#figure(image("../figures/fig5_kh9.png", width: 96%), caption: [The film of #f("20", "rules") November 1976 and Landsat of #f("2", "rules") December, both against Landsat of #f("27", "rules") October. a: the film, matched to Landsat. The dark red strip along its southern edge is a fault of the film. b: Landsat on the same ground. c: mean change by distance from C on this ground. The high values of the film near C come from the strip.]) <fig-film>

== Where the test was

Test 7 passed, and it decides the verdict. When all other tests were done, we had no record of the burst point that did not come from earthquake stations, and the verdict was UNDETERMINED. We had named Hui Zhang's book as the next thing to look at, and we then found that a public book search shows extracts of it. Its table of all tests gives the place “G0” for this test. A note says that most air bursts had their ground zero in the target circle, with a radius of #f("160", "zhang") m around G0 at #f("40°47′12.03″", "zhang") N, #f("89°43′34.43″", "zhang") E. Another passage says that all air drops were aimed there, and that only a missile test of 1966 was not #c("zhang"). This point lies #v("3.3", "summary/km_from_centre/G0") km from C, inside the patch (@fig-places). Our rule asked for #f("8", "rules") km.

#figure(image("../figures/fig6_places.png", width: 63%), caption: [Known places on the change map of #f("2", "rules") December 1976. Circles: targets and places of tests from the book, from US papers and from satellite pictures. Crosses: seismic positions of this test. Broken line: the #f("95", "rules") % error area that Gupta gives for his position. Dotted line: that of the bulletin as computed today. The solid circle has a radius of #f("10", "rules") km around C.]) <fig-places>

Four things weaken this pass. First, G0 is where the bomb was aimed, not where it burst. The hydrogen bomb of June 1967 burst #f("65", "zhang2024") m from the target #c("zhang2024"), but the book also tells of a bomb that burst away from it in 1972 and of one that failed and fell #f("6", "zhang") km away in 1979 #c("zhang"). Second, we read the book only in extracts. Third, we went on looking after a verdict that did not allow us to publish, and might have stopped after a better one. The rule was older than the search, though, and the book could as well have named a place #f("15", "log") km away. Fourth, the book gives the same target for the test of #f("27", "gupta") June 1973, but Gupta found that test in Landsat pictures #v("7", "summary/km_from_G0/test_1973") km further east #c("gupta"). One of them is wrong, or that bomb missed. A brief for the US president from May 1973 speaks of preparations at a new ground zero, “GZ-5” #c("pdb"), so there may have been a second target. If the bomb of 1976 was meant for that one, Gupta's place is #v("4.7", "summary/km_from_centre/test_1973") km from C and also inside the patch.

The target itself is well supported. American analysts saw a marker for air drops being repaired in August 1970, #v("1.1", "summary/km_from_G0/GZ2") km from the point in the book #c("cableaug", "cablesep"). Two of our blind sessions looked at KH-9 pictures without knowing dates or places. Each found a ring of bright dots with a cross inside, #v("83", "summary/target_in_the_film/metres_from_G0/0") and #v("71", "summary/target_in_the_film/metres_from_G0/1") m from that point, in the picture of #f("11", "rules") September 1976 (@fig-target). So the target had been freshly marked two months before the test. Neither session found a burst mark that counts, so the film says nothing about the burst point.

#figure(image("../figures/fig7_target.png", width: 80%), caption: [The target G0 in three film pictures, #f("4", "code") by #f("4", "code") km, north up. It is freshly marked in September 1976 and in September 1977 and faint in July 1977. The blocks come from the strong compression of the public versions.]) <fig-target>

Earthquake stations do not settle the place, because their positions do not agree with each other. Gupta puts the test #v("16", "summary/km_from_centre/gupta") km south-west of C, with a small #f("95", "rules") % error area that holds neither C nor G0 #c("gupta"). The bulletin as it stood in 1995 has it #v("8", "seismic/rows/1/km_from_patch") km west of C, and a British solution drawn in Gupta's study about #f("27", "rules") km south-west. The bulletin has since been computed anew. It now puts the test #v("16", "seismic/rows/3/km_from_patch") km north-east of C, and its error area, #f("63", "isc") by #f("20", "isc") km, holds both C and G0 #c("isc"). In Gupta's study the #v("5", "seismic/other_air_bursts/count") other air bursts lie #v("6", "seismic/other_air_bursts/nearest_to_G0_km") to #v("31", "seismic/other_air_bursts/farthest_from_G0_km") km from G0, each further than its error area allows. Either those bombs had other targets, or the error areas are too small. We made this comparison after the verdict, and P was not changed.

== How often nature does it

Test 5 is UNCLEAR, and it shows the weakest point of the claim. We laid the same circles on #v("10,460", "summary/lookalikes/trials") places in the deserts around, in #v("120", "summary/lookalikes/pairs") pairs of successive pictures whose later one has the sun below #f("30", "rules") degrees. In #v("304", "summary/lookalikes/hits") cases, or #v("2.9", "summary/lookalikes/rate", scale: 100) %, the contrast rose by #f("6.2", "rules") % or more, two thirds of the rise at the patch. The upper limit is #v("3.6", "summary/lookalikes/rate_upper95", scale: 100) %, and the rule allowed #f("2.5", "rules") % for a pass. In #v("376", "summary/lookalikes/darker_hits") cases it fell as much. Of #v("368", "summary/lookalikes/windows") windows of the size that the first session had searched, #v("92", "summary/lookalikes/windows_with_hit") hold at least one such rise. That is #v("25", "summary/lookalikes/window_rate", scale: 100) %. In #v("30", "summary/lookalikes/windows_with_lasting_hit") of them the rise is still there in the next clear picture. The rule did not ask how often nature reaches the full strength of our patch. It does so in #v("13", "summary/lookalikes/window_rate_as_strong", scale: 100) % of the windows.

Wind is the natural cause to think of. Gupta writes of winds of #f("65", "gupta") to #f("77", "gupta") km/h on about #f("80", "gupta") days a year on the range #c("gupta"). In ERA5 one windy day falls between the last picture without the patch and the film that shows it. It is #f("12", "review") November, #v("5", "summary/windy_days/days_before_the_test/0") days before the test, with #v("7", "summary/windy_days/hours/0") hours above #f("10", "code") m/s and gusts of #v("18", "summary/windy_days/gust_ms/0") m/s.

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
  caption: [How the probability comes about. Test 1 had to pass. w comes from Test 5: the number of windows with a rise plus #f("0.5", "rules"), divided by the number of windows plus #f("1", "rules"). The first column counts only rises that last, the second all, and the third takes the upper limit. In the last column the numbers of passed tests are replaced by their square roots.],
) <tab-odds>

The verdict is SUPPORTED (@tab-odds). Both counts are above #f("90", "rules") %, and no test failed. It is not firm. Without the book the values are #v("84", "summary/without_the_book/central", scale: 100), #v("64", "summary/without_the_book/strict", scale: 100) and #v("6", "summary/without_the_book/least", scale: 100) %, and the verdict was UNDETERMINED. P moves the result most. At its less favourable end alone it brings the first count to #v("89.9", "verdict/one_number_changed/P", scale: 100) %, m to #v("95.5", "verdict/one_number_changed/m", scale: 100) %, w to #v("93.5", "verdict/one_number_changed/w", scale: 100) %, and less weight for the passed tests to #v("92.3", "verdict/one_number_changed/tests", scale: 100) %. The stricter count falls to #v("74.6", "summary/strict_one_number_changed/P", scale: 100) % with P, to #v("87.6", "summary/strict_one_number_changed/m", scale: 100) % with m and to #v("79.7", "summary/strict_one_number_changed/tests", scale: 100) % with less weight for the tests. So somebody who thinks that the place spoke against the test before the book, or that such a test leaves a mark in only one case of ten, will not call the claim supported.

P and the pass of Test 7 together give a factor of #v("30", "summary/factor_in_the_rules"). We checked it afterwards in another way. If a natural patch could lie anywhere in the window with the same chance, its centre would be within #f("8", "rules") km of G0 in #v("3.4", "summary/share_of_window_within_8_km_of_G0", scale: 100) % of all cases, and that is the same factor. If only ground as even as in Test 5 can carry a patch, the factor is #v("29", "summary/even_ground/factor/16"). If the ground must be nearly as even as here, it is #v("20", "summary/even_ground/factor/12"), and the stricter value is #v("92", "summary/even_ground/probability_with_the_smaller_factor/strict", scale: 100) %. If nature prefers this plain for other reasons, the factor is smaller still.

= What speaks against it

- Nature makes such patches, and it had a chance to make this one. There is no clear picture from the #v("21", "summary/days/october_picture_before") days before the test, and a windy day falls into that time.
- The other large air test with Landsat pictures left no such patch. The test of #f("27", "inr") June 1973 had about #f("2.4", "inr") megatons and burst about #f("7,000", "inr") feet above the ground #c("inr"). The picture of #f("30", "rules") June has a contrast of #v("+1.3", "summary/dates/1973-06-30/contrast_pct") % and a strength of #v("0.31", "summary/dates/1973-06-30/strength") ± #v("0.15", "summary/dates/1973-06-30/error"). Gupta found the place of the test in that same picture, so there was some trace, but no wide bright patch. The sun was #v("61", "summary/dates/1973-06-30/sun") degrees high, and this may hide such a change. We cannot check that.
- The place in the book is a target. No measured burst point is known to us.
- We do not know what made the ground brighter, and we have not modelled it. Dust that the blast raised and that settled again would be our guess. Silt brought by the wind would have the same colour.
- C and the circles were chosen after the change had been seen. Tests 5 and 6 were made for this reason, and neither of them is a clear pass.
- m and P are judgements, and the verdict changes with them.
- The programs, the tests, the blind looks and this text come from the same AI model.

= What could settle it

The film of #f("20", "rules") November 1976 can be ordered as a full scan from the US Geological Survey for #f("30", "kh9") dollars #c("kh9") (frame D3C1212-400951F009). It shows things of about a metre. Streaks, burnt ground or things blown over that point to one centre would speak for the test, and dunes or ripples of fresh dust for the wind. The full text of Zhang's book and the sixth chapter of Gupta's thesis could change two of our numbers and the claim that nobody has reported the patch. A sharper measure of natural patches, fixed in advance and tried on new pictures, would replace the weakest test. The best evidence would be a Chinese record of the burst point.

= How AI was used

This work was done almost entirely by an AI system. Claude, a model made by Anthropic, found the patch in an earlier session. New sessions wrote the rules and the programs, fetched the data, searched the literature, ran the tests and wrote this text. Separate sessions made the three blind looks and the search of the literature. All of them ran the same model, Claude Opus 5.6, so they may share the same blind spots. The Git history covers one day. Its entries carry only the author's name, but Claude made them. The author set the question and the conditions and decides what is published. No outside expert has reviewed this work.

= Data and code

Everything is at #link(meta.repo). One command, rebuild.sh, works out the results again from small exact cut-outs of the original pictures, compares them with those in the repository, draws the figures and builds this paper. It compares every computed number in the text with the results, and all other numbers with tables that say where they come from. It cannot read the outside sources, and it cannot judge whether a sentence is true. Results that need the full originals are kept as they are and are named in the repository, with the programs that made them. The code is under the MIT licence and the text under CC BY 4.0. The Landsat and KH-9 pictures come from the US Geological Survey. This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.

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
