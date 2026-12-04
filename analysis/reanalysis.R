# Re-analysis of the decade table from our statistics project.
#
# Run from the repository root:   Rscript analysis/reanalysis.R
# Needs R (we used 4.5) and FactoMineR:   install.packages("FactoMineR")
#
# Input   data/decade_means.csv      23 decades x 12 months, mean temperature in °C
# Output  data/pca_eigenvalues.csv   variance carried by each principal component
#         data/pca_months.csv        correlation of each month with Dim 1 and Dim 2
#         data/decade_anomalies.csv  each decade-month minus that month's 1781-2010 mean
#         data/decade_results.csv    per decade: annual mean, PCA scores, every clustering
#         and a summary printed to the console.

suppressPackageStartupMessages(library(FactoMineR))

X <- read.csv("data/decade_means.csv", row.names = 1, check.names = FALSE)
decades  <- rownames(X)
midpoint <- seq(1785.5, 2005.5, by = 10)   # middle of each decade
annual   <- rowMeans(X)                    # mean of the 12 monthly means, °C
show <- function(title) cat("\n==", title, "==\n")

## 1  PCA on the 12 standardised months (the deck's correlation circle, slide 32)
pca <- PCA(X, scale.unit = TRUE, ncp = 5, graph = FALSE)
eig <- pca$eig
write.csv(data.frame(dimension = seq_len(nrow(eig)), eigenvalue = round(eig[, 1], 4),
                     percent = round(eig[, 2], 2), cumulative_percent = round(eig[, 3], 2)),
          "data/pca_eigenvalues.csv", row.names = FALSE, quote = FALSE)
load <- pca$var$coord[, 1:2]   # with standardised data these are correlations
write.csv(data.frame(month = rownames(load), dim1 = round(load[, 1], 3), dim2 = round(load[, 2], 3)),
          "data/pca_months.csv", row.names = FALSE, quote = FALSE)
score <- pca$ind$coord[, 1:2]

show("PCA of the 12 months")
cat(sprintf("Dim 1 %.2f %%, Dim 2 %.2f %%, together %.2f %%\n", eig[1, 2], eig[2, 2], eig[2, 3]))
cat("months with a negative Dim 1 correlation:", sum(load[, 1] < 0), "of 12\n")
cat(sprintf("correlation of the Dim 1 score with the decade's annual mean: %.3f\n", cor(score[, 1], annual)))
cat("Dim 2, positive end:", paste(names(sort(load[, 2], decreasing = TRUE))[1:3], collapse = ", "),
    "| negative end:", paste(names(sort(load[, 2]))[1:3], collapse = ", "), "\n")

## 2  Anomalies: how far each decade-month sits from that month's long-term mean
A <- sweep(as.matrix(X), 2, colMeans(X))
write.csv(data.frame(decade = decades, round(A, 2), check.names = FALSE),
          "data/decade_anomalies.csv", row.names = FALSE, quote = FALSE)

## 3  Clustering into 3 groups on the 12 standardised months
Z <- scale(X)
complete <- cutree(hclust(dist(Z), "complete"), 3)
ward     <- cutree(hclust(dist(Z), "ward.D2"), 3)
set.seed(1); km <- kmeans(Z, 3, nstart = 50)$cluster

## 4  The deck's clustering figures: the decade's start year was left in as a 13th column
# aggregate(..., by = list(decade), mean) puts the decade in column 1 (Group.1); the PCA input
# dropped it (mean_table[, -1]), the clustering inputs did not.
M13 <- cbind(Group.1 = seq(1780, 2000, by = 10), X)
Zy  <- scale(M13)
tree_y <- hclust(dist(Zy))                                       # hclust's default: complete linkage
deck_tree <- cutree(tree_y, 3)
set.seed(2); km_one  <- kmeans(Zy, 3)                            # a single random start
set.seed(1); km_best <- kmeans(Zy, 3, nstart = 50)               # best of 50 starts

show("Reproducing the deck's figures from the 13 columns (year included)")
coph <- as.matrix(cophenetic(tree_y))
cat(sprintf("dendrogram (slide 35): top merge %.2f, 1791-1800 with 1801-1810 at %.2f, 1991-2000 with 2001-2010 at %.2f\n",
            max(tree_y$height), coph["1791-1800", "1801-1810"], coph["1991-2000", "2001-2010"]))
pr <- prcomp(M13, scale. = TRUE)
cat(sprintf("decade map (slide 33) is a PCA of the 13 columns: 1911-1920 at (%.2f, %.2f), 2001-2010 at (%.2f, %.2f)\n",
            pr$x["1911-1920", 1], pr$x["1911-1920", 2], pr$x["2001-2010", 1], pr$x["2001-2010", 2]))
v <- princomp(M13, cor = TRUE)$sdev^2
cat(sprintf("cluster plot (slide 34): first two components carry %.2f %% (the deck prints 52.27 %%)\n", 100 * sum(v[1:2]) / sum(v)))
cat(sprintf("k-means within-group sum of squares: one start %.2f, best of 50 %.2f\n", km_one$tot.withinss, km_best$tot.withinss))

## 5  Label every grouping by warmth, so they can be compared side by side
by_warmth <- function(k) {
  r <- rank(tapply(annual, k, mean))                 # 1 = coolest group
  c("cool", "middle", "warm")[r[as.character(k)]]
}
story <- ifelse(midpoint < 1950, "cool", ifelse(midpoint < 1990, "middle", "warm"))   # slide 37
res <- data.frame(decade = decades, annual_mean = round(annual, 3), anomaly = round(annual - mean(annual), 3),
                  dim1 = round(score[, 1], 3), dim2 = round(score[, 2], 3),
                  story_slide37 = story,
                  deck_dendrogram = by_warmth(deck_tree),
                  deck_pca_plot = by_warmth(km_one$cluster),
                  deck_cluster_plot = by_warmth(km_best$cluster),
                  complete_months = by_warmth(complete),
                  ward_months = by_warmth(ward),
                  kmeans_months = by_warmth(km))
write.csv(res, "data/decade_results.csv", row.names = FALSE, quote = FALSE)

show("Three groups, labelled cool / middle / warm by their mean temperature")
groupings <- names(res)[6:12]
for (g in groupings) {
  warm <- res$decade[res[[g]] == "warm"]
  cat(sprintf("%-18s warm group (%d): %s\n", g, length(warm), paste(substr(warm, 1, 4), collapse = " ")))
}
always <- Reduce(intersect, lapply(c("complete_months", "ward_months", "kmeans_months"),
                                   function(g) res$decade[res[[g]] == "warm"]))
cat("warm in all three re-runs:", paste(always, collapse = ", "), "\n")

## 6  Is it getting warmer?
show("Decade means and trends")
trend <- function(sel) {
  f <- summary(lm(annual[sel] ~ midpoint[sel]))$coefficients
  sprintf("%+.2f ± %.2f °C per century", 100 * f[2, 1], 100 * f[2, 2])
}
cat("straight line through all 23 decades:", trend(TRUE), "\n")
cat("1781-1900:", trend(midpoint < 1900), "\n")
cat("1901-2010:", trend(midpoint > 1900), "\n")
period <- function(a, b) mean(annual[midpoint > a & midpoint < b])
base <- period(1850, 1900)
cat(sprintf("1851-1900 mean %.2f °C; 1991-2010 %.2f (%+.2f); 2001-2010 %.2f (%+.2f)\n",
            base, period(1990, 2010), period(1990, 2010) - base, annual[23], annual[23] - base))
cat("warmest five decades:", paste(sprintf("%s %.2f", names(sort(annual, TRUE))[1:5], sort(annual, TRUE)[1:5]), collapse = ", "), "\n")
change <- colMeans(X[midpoint > 1990, ]) - colMeans(X[midpoint > 1850 & midpoint < 1900, ])
cat("change per month, 1851-1900 to 1991-2010:", paste(sprintf("%s %+.2f", names(change), change), collapse = ", "), "\n")
half <- function(d) c(summer_half = mean(A[d, c("apr", "may", "jun", "jul", "aug", "sep")]),
                      winter_half = mean(A[d, c("oct", "nov", "dec", "jan", "feb", "mar")]))
cat("anomalies by half-year (Apr-Sep / Oct-Mar):\n")
print(round(sapply(c("1791-1800", "1801-1810", "1991-2000", "2001-2010"), half), 2))
