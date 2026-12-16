# Sensitivity to publication year

The two cohorts have different publication histories. To assess how much this matters, we combined final serious L2 and L3 decisions into one outcome. This measures how often a screening entry reached either tier. A paper may require further review without containing an error.

## A common distribution of publication years

Let $n_{cy}$ count entries and $k_{cy}$ count those reaching either tier in cohort $c$ and year $y$. We retained years $Y$ present in both lists and weighted each year by its share of the pooled entries in those years. The standardized percentage in [@eq:yearmix] applies identical weights to both cohorts.

$$
P_c=100\sum_{y\in Y}\frac{n_{Ey}+n_{My}}{\sum_{t\in Y}(n_{Et}+n_{Mt})}\frac{k_{cy}}{n_{cy}}.
$$ {#eq:yearmix}

We used the publication year recorded in each registry [@release]. Publisher records can assign different dates to online and print versions. Changing the date source for only the papers we examined would make the two groups harder to compare.

The shared years run from 2006 through 2024. Restriction removes six multidisciplinary entries. Before restriction, the combined outcome occurred in 5.5% of entomology entries and 1.0% of multidisciplinary entries. The difference was 4.5 percentage points. Restriction alone gives a gap of 4.494 points. Applying the common weights gives 4.474 points.

## Sensitivity to an individual year

![Each point shows the standardized gap after dropping the indicated year and recalculating all weights. The horizontal line uses all shared years. The vertical scale shows percentage points.](figures/yearmix.png){#fig:yearmix width=97% fig-alt="Omitting individual years gives gaps from 4.181 to 4.804 percentage points."}

The smallest gap in [@fig:yearmix] occurs when we omit 2012. The largest occurs when we omit 2011. Every recalculation leaves entomology higher, with gaps from 4.181 to 4.804 percentage points. This range describes sensitivity to the included years. It has no confidence level.

The annual counts explain the direction of these changes. In 2012, seven of 96 entomology entries reached either tier, compared with none of 92 multidisciplinary entries. Omitting that year removes a large contrast. In 2011, both cohorts had two such entries, with denominators of 69 and 79. Removing that small contrast gives more weight to years with larger differences.

**Interpretation.** The year distribution accounts for little of the observed contrast under these weights. The adjustment leaves differences in journal selection, field, methods and access to supporting material unresolved. Small annual denominators can also give a single decision substantial influence.
