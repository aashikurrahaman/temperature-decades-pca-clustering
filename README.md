# Is it getting warmer? 230 years of monthly temperatures, analysed in R

*M1 International Master in Transportation and Energy, INSA Hauts-de-France · Statistics · February and March 2026*

Our statistics course was run as a project. Prof. Pierre Loslever gave us a five-stage method for analysing data, the R software, and a data set whose conclusions people argue about: a single temperature record, with a mean for every month from 1781 to 2010. The question that came with it was easy to ask and harder to answer well: do these data show global warming? The three of us worked through the method, ran a principal component analysis (PCA) and a hierarchical clustering on the decades, and defended our answer, yes, in two oral presentations.

This page tells that story with the plots we made in R. It also adds a re-analysis I made later, when I went back over our slides. The PCA holds up, but our reading of its first axis does not; our clustering had the year in it; and the answer to the question, still yes, is more interesting than the one we gave.

| | |
|---|---|
| **Team** | Nirav Prajapati, Ashikur Rahaman, Dhiman Chandra Sarker |
| **Teacher** | Prof. Pierre Loslever |
| **Period** | 16 February to 9 March 2026; two oral defences (decks dated 1 and 9 March 2026) |
| **Software** | R, with FactoMineR for the PCA and the cluster package for the cluster plot |
| **Data** | `Temperature.csv` from the course: monthly mean temperatures, 1781 to 2010 |

## In short

- **What we did:** averaged the 230 years into a table of 23 decades × 12 months, then analysed that table with a PCA and with clustering.
- **What we concluded then:** three groups of decades, "pre-1950 cooler, 1950–1990 intermediate, post-1990 warmer", and a clear yes to global warming.
- **What still holds:** the 1990s and the 2000s are the two warmest decades in 230 years. 2001–2010 averages 7.54 °C: 1.58 °C above 1851–1900 and 0.6 °C above any decade before 1990. All twelve months warmed.
- **What I would correct** (new on this page):
  1. The first PCA axis is not a contrast between cold and warm months. It measures how warm a decade was overall (r = 0.98 with its annual mean).
  2. The decade's year went into the clustering as a 13th variable. Without it, the stable warm group pairs **1791–1810 with 1991–2010**, and no clustering shows the three-period story we told.
  3. A straight line through all 230 years is a weak summary (+0.28 ± 0.14 °C per century). The record cools through the 1800s and warms through the 1900s, by +1.24 ± 0.27 °C per century.

## The question and the data

`Temperature.csv` has one row per year and 15 columns: the year, `dcly`, the twelve months and `Tyear`. Temperatures are in °C with one decimal.

![The data as R reads them](images/r_data_loaded.png)

*Figure 1. The data as R reads them: 230 rows and 15 columns. `dcly` is the December of the year before (1782's `dcly`, 1.2 °C, is 1781's December), so that a winter can be counted across the turn of the year. `Tyear` is the mean of the calendar year.*

The course material does not say where the record comes from: one weather station, or an average over a region. That matters for the conclusion, and I come back to it at the end.

## Part 1: the five-stage method

The method comes from the course notes [1, 2]. Our first defence (deck dated 1 March 2026) presented the method itself on small examples, among them a table of ten cars (driving environment, speed, load, fuel consumption and noise). The final deck (9 March 2026) summarised the method and applied it to the temperatures.

| Stage | What it is for | What we used |
|---|---|---|
| 1 Characterising the data | Describe each variable with a few numbers | Mean, median, modes, trimmed mean; range, interquartile range, variance, absolute deviation; coefficient of variation, root mean square, skewness, standard error |
| 2 Coding the data | Make variables comparable, or turn them into classes | Standardisation (z-scores), min–max normalisation, fuzzy coding, categorisation |
| 3 Building a two-entries table | Individuals in rows, variables in columns | Averaging (decade means), cross-tabulation |
| 4 Analysing the table | Find the structure | Principal component analysis, hierarchical clustering |
| 5 Showing the results to a non-specialist | Plots and plain words | Line charts, box plots, a heat map, dendrograms |

For stage 1 we worked through one small sample, y = {28, 35, 35, 40, 45, 55, 55, 60, 70, 85}. I re-ran every indicator for this page. The values match our slides; two labels need correcting (marked *).

| Indicator | In R | Value |
|---|---|---|
| Mean | `mean(y)` | 50.8 |
| Median | `median(y)` | 50 |
| Modes | `table(y)` | 35 and 55 |
| Trimmed mean (10 % cut at each end) | `mean(y, trim = 0.1)` | 49.375 |
| Range | `max(y) - min(y)` | 57 |
| Interquartile range | `IQR(y)` | 22.5 |
| Variance* | `var(y)` | 314.18 |
| Median absolute deviation* | `mad(y)` | 18.53 |
| Coefficient of variation | `sd(y) / mean(y) * 100` | 34.9 % |
| Root mean square | `sqrt(mean(y^2))` | 53.51 |
| Skewness | `skewness(y)`, moments package | 0.56 |
| Standard error of the mean | `sd(y) / sqrt(length(y))` | 5.61 |

\*Our slide shows the variance formula with n in the denominator, but `var()` divides by n − 1 (with n it would be 282.76). The slide also calls `mad()` the *mean* absolute deviation. In R, `mad()` is the *median* absolute deviation, scaled by 1.4826 so that it estimates the standard deviation of normal data [4]. The mean absolute deviation of y is 14.2.

<details>
<summary>The small examples we used for PCA and clustering</summary>

For the PCA we built four variables that all grow with the first: v1 = 1 to 10, v2 = v1², v3 = v2³ and v4 = √v3 (that is, v1³).

<p align="center">
  <img src="images/toy_pca_variables.png" width="40%" alt="PCA graph of the four example variables">
  <img src="images/toy_pca_individuals.png" width="58%" alt="PCA graph of the ten example individuals">
</p>

*Figure 2. Left: the four variables are almost one, so the first component carries 94.49 % of the variance and all four arrows point the same way. The second (5.28 %) only sorts them by how fast they grow, from v1 at the bottom to v3 at the top. Right: the ten individuals lie on a curve, because the variables are related by powers, not by straight lines, and a PCA can only fit straight lines.*

For the clustering we used 15 individuals and five variables (y1 = 1 to 15, y2 = 2·y1, y3 = y1², and two random columns), standardised them, and joined them with Ward's criterion.

<p align="center"><img src="images/toy_dendrogram_ward.png" width="45%" alt="Dendrogram of the 15 example individuals"></p>

*Figure 3. The dendrogram of the 15 individuals (Euclidean distance, Ward's criterion). Two columns were random (`rnorm`, `runif`) and no seed was set, so the tree changes each time the code runs.*

</details>

## Part 2: the temperature record, stage by stage

### Stages 1 to 3: from 230 years to 23 decades

We first averaged each month over each decade:

```r
Temp <- read.table("Temperature.csv", sep = ";", header = TRUE)
decade <- floor((Temp$Year - 1) / 10) * 10           # 1781-1790 -> 1780, ..., 2001-2010 -> 2000
mean_table <- aggregate(Temp[, 3:14], by = list(decade), mean)
data_table <- mean_table[, -1]                         # drop the decade column, Group.1
```

Subtracting 1 before dividing makes the decades run 1781–1790 to 2001–2010, so the 230 years split into 23 full decades.

![The table of decade means](images/r_decade_table.png)

*Figure 4. Our two-entries table: 23 decades × 12 months, each cell the mean of ten values. The line `data_table <- mean_table[, -1]` removes the decade column that `aggregate()` adds. Keep it in mind for later.*

We built a table of medians the same way and compared the two.

<p align="center">
  <img src="images/mean_vs_median_first_decade.png" width="49%" alt="Mean and median for each month of 1781-1790">
  <img src="images/mean_vs_median_january.png" width="49%" alt="Mean and median January temperature for each decade">
</p>

*Figure 5. Left: for 1781–1790 the mean and the median of each month nearly coincide. Right: in January they can differ by more than 1 °C. In 1851–1860 (decade 8), the mean January is −1.1 °C and the median about +0.2 °C: one or two very cold Januaries pull a decade's mean down.*

![Box plots of the decade means, month by month](images/boxplots_by_month.png)

*Figure 6. One box per month, each holding the 23 decade means. The seasonal cycle runs from −2.0 °C in January to 15.0 °C in July. The decades differ least in summer (standard deviation 0.5 to 0.7 °C from June to September) and most in December and May (about 1.0 °C).*

Before the PCA, each month was standardised (stage 2): every column of the table then has mean 0 and standard deviation 1.

### Stage 4: principal component analysis

![Correlation circle of the PCA](images/pca_correlation_circle.png)

*Figure 7. Our correlation circle, from FactoMineR [3]. Dim 1 carries 38 % of the variance and Dim 2 15.7 %. Every month points to the right; December, March and February point up, June and July down.*

On the slide, we read Dim 1 as "the temperature gradient between cold and warm months" and Dim 2 as transitional seasonal changes. We also noted three groups of months: summer (July, August, September), winter (January, February, December), and the transitional months in between.

![Map of the decades](images/pca_decade_map.png)

*Figure 8. Our map of the decades, coloured by a clustering into three groups. 2001–2010 sits far to the right; 1911–1920 and 1971–1980 at the bottom. As I found later, this map is not the PCA of Figure 7 (see "Looking again").*

### Stage 4: clustering

![Cluster plot](images/cluster_plot.png)

*Figure 9. A cluster plot of a k-means split into three groups: six decades on the right (1791–1810, 1941–1950 and 1981–2010), three at the top (1911–1920, 1951–1960 and 1971–1980) and fourteen on the left. Its footnote reads "52.27 % of the point variability".*

![Dendrogram of the decades](images/dendrogram_complete.png)

*Figure 10. Our dendrogram, cut into three groups: red, 1791–1810 with 1991–2010; blue, eight decades from 1781–1790 to 1931–1940; green, the other eleven. The caption under the tree reads `hclust (*, "complete")`.*

### Stage 5: what we told a non-specialist

<p align="center">
  <img src="images/seasonal_curves.png" width="56%" alt="One curve per decade through the twelve months">
  <img src="images/heatmap_raw_values.png" width="42%" alt="Heat map of the decade table">
</p>

*Figure 11. Left: one line per decade through the twelve months. Right: the decade table as a heat map, rows numbered 1 (1781–1790) to 23 (2001–2010); in R's default colours, red is cold and pale yellow is warm.*

Our results slide described three groups of decades: pre-1950 cooler, 1950–1990 intermediate, and post-1990 warmer. The recent decades, it said, form a distinct warm cluster, "confirming global warming"; it also noted that the decades around 1800 and 1810 were relatively warm. The heat map, we wrote, confirmed that the seasonal pattern is stable. Our conclusion: yes, the data suggest a long-term rise in temperature, especially in recent decades.

## Looking again

*This section is my re-analysis, made after the course. Everything in it can be re-run from the decade table with `analysis/reanalysis.R` and `analysis/make_figures.py`.*

### 1 The PCA is right, but its first axis measures warmth, not seasons

I re-ran the PCA on our decade table and got exactly our numbers: 37.95 % for Dim 1 and 15.67 % for Dim 2. It is the reading that needs correcting.

Standardising each month removes the seasonal cycle. Afterwards, January and July both have mean 0 and standard deviation 1, so no axis can set cold months against warm ones. What is left is how each decade departs from the usual temperature of each month.

![Correlation of each month with Dim 1 and Dim 2](figures/pca_months.svg)

*Figure 12. The correlation of each month with the first two components, the same numbers as the arrows in Figure 7, drawn as bars.*

- **Dim 1** correlates positively with all twelve months, from 0.39 (December) to 0.87 (August). A decade scores high when most of its months were warmer than usual: over the 23 decades, the Dim 1 score and the decade's annual mean temperature correlate at r = 0.98. Dim 1 is simply *how warm the decade was*. 2001–2010 (+5.5), 1991–2000 (+3.7), 1801–1810 (+2.9) and 1791–1800 (+2.8) score highest; 1881–1890 (−2.8) lowest.
- **Dim 2** sets December (+0.75), March (+0.66) and February (+0.50) against June (−0.47), July (−0.33) and September (−0.28). It separates decades with mild winters from decades with warm summers. Two decades stand out on the mild-winter side, 1911–1920 (+3.75) and 1971–1980 (+2.81). The clearest opposite is 1851–1860 (−2.73), with cold Februaries, Marches and Novembers.
- The groups of months on the circle are real, but they mean that those months rise and fall together from one decade to the next, not that their temperatures are alike.

### 2 The clustering had the year in it

`aggregate()` returns the decade as the first column, `Group.1`. For the PCA we removed it (Figure 4); for the clustering, it seems, we did not. I can reproduce our dendrogram exactly, every merge at the same height, only by clustering 13 standardised columns: the twelve months and the decade. The top merge then sits at 8.90, 1791–1800 joins 1801–1810 at 3.59, and 1991–2000 joins 2001–2010 at 3.97, as in Figure 10. The other two figures match the same 13 columns:

- the cluster plot's "52.27 %" is the share of the first two components of those 13 columns (the twelve months alone give 53.62 %);
- the decade map (Figure 8) is a PCA of the 13 columns, not the PCA of Figure 7. 1911–1920, for example, sits at (−1.47, −3.37) in that PCA and at about (−1.45, −3.35) on our map. Its colours match a k-means split of the same columns.

Once standardised, the decade counts as much as any month in the distance between two decades. Decades close in time are pulled together whatever their temperatures, so the groups partly sort the decades by date.

Two more things made our groups unreliable:

- **k-means depends on where it starts.** R's `kmeans()` starts from one random choice unless told otherwise [4]. The colours of the decade map match one such run; the cluster plot matches the best of fifty. The two splits are almost equally good (within-group sums of squares 173.3 and 172.7), yet five decades change group between them. When two nearly equally good answers disagree that much, the data do not contain three well-separated groups.
- **The method changed between slides.** Our method slide used Ward's criterion (`ward.D2`); the dendrogram was drawn with complete linkage, `hclust`'s default.

### 3 What the decades do group into

![Seven ways of splitting the decades into three groups](figures/cluster_comparison.svg)

*Figure 13. Every grouping in our deck and three re-runs without the year, side by side. In each row, the three groups are coloured by their mean temperature. The data are in `data/decade_results.csv`.*

Re-run on the twelve months only, the three methods agree on one thing: **1791–1800, 1801–1810, 1991–2000 and 2001–2010 form the warm group**; k-means adds 1941–1950 and 1981–1990. Below that they disagree. Complete linkage and k-means set apart the two mild-winter decades, 1911–1920 and 1971–1980, while Ward makes a middle group of six decades spread between 1821 and 1990.

None of the seven rows shows the story on our results slide, pre-1950 cooler, 1950–1990 intermediate, post-1990 warmer: that story does not come from the clusters. Our slide did note that the decades around 1800 and 1810 were also warm. The clusters go further and put them in the same group as 1991–2010.

### 4 So, is it getting warmer?

For this record, yes, and the decade means show it more directly than any clustering.

![Mean temperature of each decade](figures/decade_temperature.svg)

*Figure 14. The annual mean temperature of each decade. The dashed line is the average of 1851–1900, close to the 1850–1900 period that the IPCC uses as its pre-industrial baseline [8].*

| | Value |
|---|---|
| Mean of 1851–1900 | 5.96 °C |
| Mean of 1991–2010 | 7.37 °C, +1.41 °C |
| Mean of 2001–2010 | 7.54 °C, +1.58 °C |
| The five warmest decades | 2001–2010 (7.54 °C), 1991–2000 (7.20), 1791–1800 (6.94), 1801–1810 (6.92), 1981–1990 (6.89) |
| The coldest decades | 1881–1890 (5.71 °C), 1871–1880 (5.77), 1901–1910 (5.90) |
| Straight-line trend, 1781–2010 | +0.28 ± 0.14 °C per century |
| Straight-line trend, 1781–1900 | −0.64 ± 0.28 °C per century |
| Straight-line trend, 1901–2010 | +1.24 ± 0.27 °C per century |
| Months warmer in 1991–2010 than in 1851–1900 | 12 of 12, from +0.21 °C (September) to +2.19 °C (March) |

A straight line through 230 years misses the shape of the record. It starts warm, cools through the 19th century to its coldest decades in the 1870s and 1880s, and warms through the 20th: since 1961–1970, each decade has been warmer than the one before. The anomaly map below shows the same, month by month.

![Each decade's months compared with their long-term average](figures/anomaly_heatmap.svg)

*Figure 15. Each cell is a month of a decade minus that month's 1781–2010 average, so the seasonal cycle is gone and the decades can be compared. On the raw scale of Figure 11, the seasonal cycle (17 °C from January to July) dwarfs the differences between decades, whose annual means span only 1.83 °C; that is why that heat map could only show the seasons. The coldest cell is May 1871–1880 (−2.47 °C).*

For scale: the IPCC puts the rise in *global* surface temperature between 1850–1900 and 2001–2020 at 0.99 °C [8]. A single place on land can warm more or less than the global average, so the two numbers are not directly comparable.

**Three cautions:**

1. **One record, of unknown origin.** A single record, from one station or one region, cannot show global warming on its own. And without its history (station moves, new instruments, a town growing around it), a change in the local climate cannot be told apart from a change in how it was measured.
2. **The warm 1790s and 1800s are warm mainly in summer.** From April to September these two decades average +0.71 and +0.83 °C above the long-term mean, against +0.45 and +0.29 °C from October to March; 1991–2010 is warm in both halves of the year. Before thermometers were screened from the sun, summer readings tended to come out too warm, and long central-European series have been corrected for this "early instrumental warm bias" [9]. The course material does not say whether ours was, so the early warm decades should be read with care.
3. **The ± values are rough.** They are ordinary least-squares standard errors on decade means, which assume that the decades scatter independently around the line. Our slide said the recent decades were "significantly" warmer, but we never ran a significance test.

## Differences between this page and our slides

| Slide | What we said | What I would say now |
|---|---|---|
| 6 | `mad(y)` = 18.53 is the mean absolute deviation | It is the median absolute deviation, scaled by 1.4826; the mean absolute deviation is 14.2 |
| 6 | The variance divides by n | `var()` divides by n − 1: 314.18 (282.76 with n) |
| 25 | Data overview: the first column of values is labelled "Jan" | That column is `dcly`, the previous December; the months after it are shifted by one |
| 32 | Dim 1 is the gradient between cold and warm months | Dim 1 is the overall warmth of a decade: all months positive, r = 0.98 with the annual mean |
| 32 | Dim 2 shows transitional seasonal changes | Dim 2 sets mild winters against warm summers |
| 33 | The decade map shows our PCA | It is a different PCA, of 13 columns including the decade |
| 33 to 35 | Three clusters of decades | All three figures include the decade as a variable, and the two k-means runs (slides 33 and 34) disagree on five decades |
| 23 and 35 | Ward's criterion | The dendrogram uses complete linkage |
| 37 | Pre-1950 cooler, 1950–1990 intermediate, post-1990 warmer | No clustering shows this; the stable warm group is 1791–1810 with 1991–2010 |
| 38 | The heat map confirms that the seasonal pattern is stable | The raw values can only show the seasons; anomalies (Figure 15) show the decades |
| 39 | Box plot titled "Temperature Variation by Decade" | One box per month, each holding the 23 decade means |
| 41 | The recent decades are significantly warmer | They are clearly warmer (2001–2010 is 1.58 °C above 1851–1900), but no test was run |

## How we worked

![Gantt chart of the project](images/gantt.png)

*Figure 16. Our Gantt chart, organised as plan, do, check, act: planning on 16 February, the method stage by stage in the second half of February, the temperature data stage by stage in the first week of March, checks along the way, and the final deck and defence on 9 March.*

The course came with a checklist for the slides: file name, page numbers on every slide, a summary and objectives, the font and size, R code in blue, a Gantt chart, references, a conclusion with perspectives, and a signed declaration in red. We shared these tasks out among the three of us. In our closing slides we listed what the project taught us: the five-stage method, PCA and clustering on real data, R itself, and organising the work as a team. We also compared the project format with lectures and exams: the project gave more practice with real data and with teamwork, where lectures and exams focus on theory.

## What I would do next

1. **Work with the 230 yearly values** instead of 23 decade means: a trend test that allows for one year resembling the next, and a change-point analysis to date when the warming begins.
2. **Use `dcly`.** It is in the file so that a winter can run from December to February across the turn of the year, but we never used it. Seasonal means would show the mild-winter decades more directly than Dim 2 does.
3. **Find out where the record comes from**, whether it has been homogenised, and how it compares with a regional series.
4. **Cluster with care:** leave identifiers out of the input, set a seed and use many starts for k-means (`nstart = 50`), and check that the groups survive a change of method before interpreting them.

## Reproduce

```
Rscript analysis/reanalysis.R       # PCA, clusterings and trends  ->  data/*.csv
python analysis/make_figures.py     # figures 12 to 15             ->  figures/*.svg
```

Run both from the repository root. The R script needs FactoMineR (`install.packages("FactoMineR")`); the Python script needs only the standard library. I used R 4.5.2.

The course's `Temperature.csv` is not included; it was course material. `data/decade_means.csv` is our decade table, typed from our R output (Figure 4) and checked against the standardised table on slide 30: the recomputed z-scores match to within 0.0002.

## Files

```
├── README.md
├── analysis/
│   ├── reanalysis.R          PCA, clusterings with and without the decade, trends
│   └── make_figures.py       draws figures/*.svg from the CSV files
├── data/
│   ├── decade_means.csv      23 decades × 12 months, °C: the input
│   ├── decade_anomalies.csv  each decade-month minus that month's 1781–2010 mean
│   ├── decade_results.csv    per decade: annual mean, PCA scores and the seven groupings
│   ├── pca_eigenvalues.csv   variance carried by each component
│   └── pca_months.csv        correlation of each month with Dim 1 and Dim 2
├── figures/                  figures 12 to 15
└── images/                   plots and R output from our slides
```

## References

1. P. Loslever, *Statistics lecture notes* (S&S_4e), INSA Hauts-de-France, 2025. Course material.
2. P. Loslever, *R tutorial* (Tutoriel_R_h), INSA Hauts-de-France, 2025. Course material.
3. S. Lê, J. Josse and F. Husson, "FactoMineR: an R package for multivariate analysis", *Journal of Statistical Software*, 25(1), 1–18, 2008. [doi:10.18637/jss.v025.i01](https://doi.org/10.18637/jss.v025.i01)
4. R documentation: [`hclust`](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/hclust.html), [`kmeans`](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/kmeans.html), [`mad`](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/mad.html).
5. M. Maechler et al., [cluster: "Finding Groups in Data"](https://CRAN.R-project.org/package=cluster), R package, with `clusplot`.
6. UC Business Analytics R Programming Guide, [Hierarchical cluster analysis](https://uc-r.github.io/hc_clustering).
7. J. Frost, [Principal component analysis guide](https://statisticsbyjim.com/basics/principal-component-analysis/), Statistics By Jim.
8. IPCC, [*Climate Change 2021: The Physical Science Basis*, Summary for Policymakers](https://www.ipcc.ch/report/ar6/wg1/chapter/summary-for-policymakers/), statement A.1.2.
9. R. Böhm, P. D. Jones, J. Hiebl, D. Frank, M. Brunetti and M. Maugeri, ["The early instrumental warm-bias: a solution for long central European temperature series 1760–2007"](https://ueaeprints.uea.ac.uk/31343/), *Climatic Change*, 101, 41–67, 2010. [doi:10.1007/s10584-009-9649-4](https://doi.org/10.1007/s10584-009-9649-4)

---

*Team project by Nirav Prajapati, Ashikur Rahaman and Dhiman Chandra Sarker for Prof. Pierre Loslever's statistics course at INSA Hauts-de-France. The section "Looking again", the figures in `figures/`, the scripts and this write-up were added later by Ashikur Rahaman.*
