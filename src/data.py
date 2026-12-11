# Card data for the ecological model cards tool. Built into index.html by build.py.
SRC = {
 'T04': ['Class 4', 'Class 4 (7 Oct): data sources and the MAXENT challenge'],
 'T05': ['Class 5', 'Class 5 (13 Oct): significance tests and models vs reality'],
 'T06': ['Class 6', 'Class 6 (14 Oct): regression and the structure of a GLM'],
 'T07': ['Class 7', 'Class 7: species distribution models (guest lecture, A. Zarzo-Arias)'],
 'T08': ['Class 8', 'Class 8: distance sampling and density surface models (guest lecture, M. Pinto Martins)'],
 'T14': ['Class 14', 'Class 14 (17 Nov): tests as linear models and the BioCON exercise'],
 'T16': ['Class 16-17', 'Classes 16-17 (24-25 Nov): generalized linear and additive models'],
 'T18': ['Class 18', 'Class 18 (30 Nov): random effects and mixed models'],
 'T19': ['Class 19', 'Class 19 (8-9 Dec): models for special types of data'],
}

RESP = {'cont': 'Measurements (any number)', 'pos': 'Positive and skewed', 'count': 'Counts (0, 1, 2…)',
        'bin': 'Yes/no (present/absent)', 'prop': 'Proportions (shares)', 'cat': 'Categories', 'ord': 'Ordered classes',
        'event': 'Time until an event', 'pts': 'Point locations on a map', 'time': 'Time series',
        'mark': 'Marked animals', 'move': 'Movement tracks', 'comm': 'Many species at once'}

TAGS = {'rv': 'Repeat visits to the same site', 'det': 'Animals you may have missed', 'zero': 'Lots of zeros',
        'od': 'Extra spread (overdispersion)', 're': 'Grouped data (random effects)', 'nl': 'Curved effects',
        'cyc': 'Circular predictor (season, angle)', 'sp': 'Nearby sites are alike', 'tm': 'Nearby times are alike',
        'gaps': 'Gaps or uneven time steps', 'step': 'A before/after change', 'trunc': 'Zeros impossible',
        'cens': 'Values cut off at a limit', 'spread': 'Spread or extremes change', 'eff': 'Unequal effort or area',
        'obs': 'Measurement error', 'po': 'Presence-only records', 'many': 'Many correlated predictors'}

def C(**k):
    k.setdefault('gk', [])
    k.setdefault('dec', [])
    return k

M = {}

# ---------------- continuous / positive ----------------
M['lm'] = C(n='Linear model / ANOVA', a='LM, t-test, ANOVA, ANCOVA', r=['cont'], h=[], d=1,
 w='Fits straight lines to a response that is roughly normal (bell-shaped). Most classic tests are this model in disguise.',
 use='Your response is a measurement with about the same spread everywhere, and each observation is independent. A t-test, one- or two-way ANOVA and ANCOVA are all lm() with different predictors: just an intercept, one factor, two factors, or a factor plus a number.',
 as_=['Residuals are normal around 0 with the same spread (σ²) everywhere', 'Observations are independent (you know this from the design, not from a test)', 'The relationship is a straight line'],
 br='The response has limits (counts, proportions, weights that must be positive), so the line can predict impossible values such as negative abundance. Or several samples come from the same site, ring or animal, so they are not independent.',
 chk="plot(fit) gives four plots: residuals (observed minus fitted) against fitted values, a Q-Q plot, scale-location, and residuals against leverage with Cook's distance lines. Refit without a point that stands out; if your conclusions change, report both fits. Never delete data just because it weakens your result.",
 pkg='stats',
 code='fit <- lm(peso ~ comp, data = lagartos)\nsummary(fit)   # peso = 11.72 + 1.2 * comp, R² = 0.84\nplot(fit)\n# a two-sample t-test is the same model:\nlm(biomass ~ nitrogen, data = bio)',
 rel=['gamma', 'gls', 'gam', 'lmm', 'qreg'],
 fun='In the BioCON experiment, CO₂ was piped into whole rings of plots. So there are only 3 real replicates per CO₂ level, not 148 plots. Treating every plot as a replicate is called pseudoreplication: about 4 error degrees of freedom, not 292.',
 src=['T06', 'T14', 'T16'], dec=['smoothlin', 'start'])

M['gls'] = C(n='GLS', a='Regression with correlated errors', r=['cont'], h=['tm', 'sp', 'gaps'], d=3,
 w='A linear model that allows neighbouring errors (in time or space) to be similar.',
 use='A measurement taken in order (daily, yearly) where each residual still looks like the one before it, even after the predictors. Class example: three years of daily dissolved oxygen in a river.',
 as_=["Yₜ = μₜ + εₜ, with εₜ = φ·εₜ₋₁ + noise (AR1: today's error is a fraction φ of yesterday's, plus noise)", 'Residuals roughly normal', 'Equal time steps for corAR1; use corCAR1 for uneven times'],
 br='Your measurements are unevenly spaced in time but you used corAR1, or the response is not roughly normal.',
 chk='Plot the ACF (autocorrelation, how much each residual resembles earlier ones) of the normalized residuals, not of the raw data. After adding AR1, most bars should stay inside the dashed lines.',
 pkg='nlme',
 code='fit <- gls(oxygen ~ temp + log(flow) + date,\n           correlation = corAR1(form = ~ as.numeric(date)),\n           data = river)\nacf(residuals(fit, type = "normalized"))\n# irregular times: corCAR1(form = ~ time)',
 rel=['lm', 'arima', 'gamm', 'its', 'ss'],
 fun="Ignoring autocorrelation makes a run of similar days look like many independent facts. They are not. In the river example, each day's error was correlated 0.72 with the day before.",
 src=['T19'])

M['gamma'] = C(n='Gamma GLM', a='Gamma regression, log link', r=['pos'], h=[], d=2,
 w='For positive, right-skewed measurements whose spread grows as the values get bigger.',
 use='Body weight, biomass, or an average abundance with decimals. In class, the Loyn forest-bird abundance (an average of repeated counts) was modelled with a Gamma GLM.',
 as_=['The response is always above zero', 'The standard deviation grows in proportion to the mean (variance ∝ mean²)', 'Log link: effects multiply instead of add'],
 br='The data contain exact zeros (use a Tweedie or a two-part model), or observations come in groups (use a GLMM, a mixed model).',
 chk='Use plot(fit) as hints, and plot deviance and Pearson residuals against fitted values. Build confidence intervals on the log (link) scale and then back-transform them, so they stay positive.',
 pkg='stats, lme4',
 code='fit <- glm(abundance ~ log_area + grazing,\n           family = Gamma(link = "log"), data = birds)\nexp(coef(fit))   # ratios of expected abundance',
 rel=['lm', 'tweedie', 'gam', 'lmm', 'gamlss'],
 fun='A log link plus log(area) gives a power law: doubling patch area multiplied the expected number of birds by 2^0.214 = 1.16, about 16% more birds. Heavy grazing predicted 60% fewer birds than light grazing.',
 src=['T16', 'T18'], dec=['start'])

M['tweedie'] = C(n='Tweedie / two-part model', a='Zeros plus positive amounts', r=['pos', 'cont'], h=['zero'], d=3,
 w='For amounts that can be exactly zero or any positive number, like biomass caught or rainfall.',
 use='Biomass removed, distance moved, or animals per transect segment in a DSM. A Tweedie treats zeros and positive amounts as one distribution. A two-part model asks two questions: "any at all?" and then "how much?".',
 as_=['Tweedie: one rule links the mean and the spread of the total', 'Two-part: "any?" and "how much?" can have different predictors'],
 br='Whether something is there and how much of it there is depend on different things. A single Tweedie gives both the same predictors and the same effects.',
 chk='Check the share of zeros and the large values separately. Use gam.check() for Tweedie GAMs.',
 pkg='mgcv, glmmTMB',
 code='gam(biomass ~ s(depth), family = tw(), method = "REML", data = d)\n# two-part: binomial for (biomass > 0), then Gamma for the positives',
 rel=['gamma', 'hurdle', 'dsm'],
 fun='A Tweedie adds up a random number of positive amounts (a "compound Poisson"). When that number happens to be zero, you get an exact zero.',
 src=['T19', 'T08'], dec=['start'])

M['qreg'] = C(n='Quantile regression', a='rq, median regression', r=['cont', 'pos'], h=['spread'], d=3,
 w='Models the edges of the data (for example the heaviest 10%), not only the average.',
 use='Does habitat limit the maximum body size? Does climate hit poor harvests harder than typical ones? Class example: fledgling mass along food availability, with and without drought.',
 as_=['No distribution for the response is assumed', 'The shape of the quantile line (here straight) must still be right'],
 br='You read an upper-quantile slope as if it follows the same individuals. It only describes how the upper edge of the data moves.',
 chk='Compare slopes for several quantiles (0.1, 0.5, 0.9) side by side; get standard errors by bootstrap.',
 pkg='quantreg',
 code='fit <- rq(mass_g ~ food_index * drought,\n          tau = c(0.1, 0.5, 0.9), data = birds)\nsummary(fit, se = "boot")',
 rel=['lm', 'gamlss'],
 fun='Two populations can have the same average but different spread or extremes, and the interesting ecology may be in those extremes.',
 src=['T19'], dec=['spreadq'])

M['gamlss'] = C(n='Distributional regression', a='GAMLSS: location, scale, shape', r=['cont', 'pos', 'count'], h=['spread', 'nl'], d=4,
 w='Lets predictors change the spread and shape of the response, not only its average.',
 use='Fledgling mass rises with food, and so does the variation between chicks; drought changes both.',
 as_=['A distribution family that allows the values your response can take', 'A formula for each parameter: mu (the mean), sigma (the spread), and so on'],
 br='You give every parameter its own formula with too little data: the fit looks better, but it gets harder to interpret and to check.',
 chk='Check that predicted quantiles match the data, look at the extremes, and use randomised quantile residuals. A good fit for the mean does not prove the spread model is right.',
 pkg='gamlss',
 code='gamlss(mass_g ~ food_index + drought,\n       sigma.formula = ~ food_index + drought,\n       family = NO, data = birds)',
 rel=['qreg', 'gam', 'gamma'],
 fun='In gamlss, family = NO means Normal (what glm() calls gaussian()). A positive sigma coefficient means more spread.',
 src=['T19'], dec=['spreadq'])

M['cens'] = C(n='Censored-data model', a='Survival analysis, detection limits', r=['cont', 'pos', 'event'], h=['cens'], d=4,
 w='Keeps observations whose exact value is unknown, only that it is beyond a limit.',
 use='Concentrations reported as "below 0.2 mg/L", animals still alive when the study ends, or an instrument that maxes out. Survival analysis is the main toolkit for this.',
 as_=['Each censored value counts as "somewhere beyond its limit" in the model', 'You know the limit for every observation'],
 br='You replaced the censored values with zero or half the detection limit instead.',
 chk='Compare the fitted and observed distributions, including the share of censored values.',
 pkg='survival',
 code='library(survival)\n# below a detection limit: detected = 0 means "below conc"\nsurvreg(Surv(conc, detected, type = "left") ~ site,\n        dist = "lognormal", data = water)\n# survival beyond the end of the study (right-censored):\nsurvreg(Surv(days, died) ~ habitat, data = d)',
 rel=['ztrunc', 'gamma', 'lm'],
 fun="You can't tell truncation from censoring with a histogram. Truncation means some units never enter the data; censoring keeps them, with only partial information. Only how you sampled tells you which one you have.",
 src=['T19'], gk=['R code', 'How to check it'], dec=['truncens'])

M['gam'] = C(n='GAM', a='Generalized additive model', r=['cont', 'pos', 'count', 'bin', 'prop'], h=['nl', 'cyc'], d=3,
 w='Fits smooth curves instead of straight lines, for any GLM family.',
 use='An effect that bends, such as a species that is most common at middle water content. You choose the family and link exactly as in a GLM.',
 as_=['Effects change smoothly', 'The same family and link assumptions as a GLM', 'The flexibility k is big enough for the real shape'],
 br="You have few data (56 habitat patches can't support detailed wiggles), or you predict outside the range you sampled, where curves become unreliable.",
 chk='gam.check() and k.check() test whether the curve had enough flexibility (k). An edf (effective degrees of freedom) near 1 means the curve is almost straight. plot(fit) shows each effect on the link scale, centred on zero, not the predicted values.',
 pkg='mgcv',
 code='gam(abundance ~ s(log_area, k = 6) + grazing,\n    family = Gamma(link = "log"), method = "REML", data = birds)\n# cyclic smooth, end of year joins the start:\ns(day_of_year, bs = "cc")',
 rel=['gamma', 'logit', 'gamm', 'dsm', 'gamlss'],
 fun='For a peat mite in 70 soil cores, a GAM found a peak at middle water content that a straight logistic line could not show (about 3 edf, AIC 17 lower). But not every bend in a curve is a real biological threshold.',
 src=['T16', 'T19'], dec=['smoothlin'])

# ---------------- grouped ----------------
M['lmm'] = C(n='Mixed model (LMM / GLMM)', a='Random effects, lmer, glmer', r=['cont', 'pos', 'count', 'bin', 'prop'], h=['re'], d=3,
 w='Adds random effects for observations that share a site, plot, animal or observer.',
 use='Repeated measurements or grouped samples: 8 visits to each of 42 wetlands, 6 years of growth in 36 plots. Use an LMM for a normal response and a GLMM for counts, 0/1 or Gamma responses.',
 as_=['Make it random when your groups are a sample of a bigger set you want to say something about; fixed when the named levels themselves are your question. The number of levels does not decide this.', 'Group effects roughly normal (on the link scale)', 'A random slope needs the predictor to change within each group'],
 br='With few groups (roughly under 5) the model can\'t estimate how much groups differ, and often gives a "singular fit" warning. Random effects also don\'t remove leftover similarity in time or space.',
 chk='isSingular() and VarCorr(). For an LMM, Q-Q plots of residuals and of the random effects; for a GLMM, DHARMa simulated residuals. A convergence warning is a real problem, not decoration. Test predictions by leaving out whole groups.',
 pkg='lme4, glmmTMB, DHARMa',
 code='lmer(height_gain ~ year * treatment + (1 | plot), data = d)\nglmer(present ~ restored + water_depth + (1 | wetland),\n      family = binomial, data = d)\n# nested:  (1 | site/quadrat)\n# crossed: (1 | site) + (1 | observer)',
 rel=['lm', 'logit', 'pois', 'gamm', 'gee', 'sglmm'],
 fun='20 measurements from each of 5 ponds make 100 rows, but still only 5 ponds. More measurements teach you more about those 5 ponds, and nothing about new ones.',
 src=['T18', 'T14'], gk=['The "about 5 groups" rule of thumb'], dec=['fixrand', 'condmarg'])

M['gamm'] = C(n='GAMM', a='Additive mixed model', r=['cont', 'pos', 'count', 'bin', 'prop'], h=['re', 'nl', 'cyc'], d=4,
 w='A GAM with random effects: smooth curves plus differences between groups.',
 use='A curved pattern measured again and again in groups, such as chlorophyll following a seasonal curve in 18 ponds.',
 as_=['The smooth is the overall curve; each group is shifted up or down from it', 'Enough repeated measurements per group if you want a curve per group'],
 br='You fit a separate curve per group with little data per group, or you predict for new groups using effects fitted to old ones.',
 chk='gam.check() and the ACF of residuals within groups. Say whether predictions include the group effects: exclude = "s(pond)" gives the overall curve.',
 pkg='mgcv',
 code='gam(chlorophyll ~ nutrient + s(week, k = 8) + s(pond, bs = "re"),\n    method = "REML", data = ponds)\n# a random curve per site:\ns(week, site, bs = "fs")\n# a seasonal curve that wraps around, plus AR1 errors:\ngamm(y ~ s(day_of_year, bs = "cc", k = 20),\n     correlation = corAR1(form = ~ time), data = d)',
 rel=['gam', 'lmm', 'gls'],
 fun='s(pond, bs = "re") is a random intercept dressed up as a smooth: the penalty on wiggliness does the work of the random-effect variance.',
 src=['T18'], dec=['fixrand'])

M['gee'] = C(n='GEE', a='Generalized estimating equations', r=['cont', 'count', 'bin', 'prop'], h=['re'], d=4,
 w='Average effects for grouped data, without estimating each group.',
 use='You want the average effect across all wetlands, not the effect inside one typical wetland.',
 as_=['A guess ("working correlation") for how observations in a group are related', 'Robust ("sandwich") standard errors that still work if that guess is off', 'Many groups'],
 br='You need predictions for particular groups, or you have only a few groups.',
 chk='Try different working correlations; the robust and model-based standard errors should not differ wildly.',
 pkg='geepack',
 code='d <- d[order(d$wetland), ]   # geeglm needs each wetland\'s rows together\ngeepack::geeglm(present ~ restored + water_depth, id = wetland,\n                family = binomial, corstr = "exchangeable",\n                data = d)',
 rel=['lmm', 'logit'],
 fun='In a logistic GLMM, exp(β) is the odds ratio inside a typical wetland, not the average over all wetlands. Setting the random effect to zero (re.form = NA) is not the same as averaging over wetlands.',
 src=['T18'], gk=['"Many groups" assumption', 'Breaks when', 'How to check it'], dec=['condmarg'])

M['sglmm'] = C(n='Spatial GLMM', a='Gaussian random field, CAR, SPDE', r=['cont', 'count', 'bin'], h=['re', 'sp'], d=5,
 w='A mixed model whose random effect is a smooth surface over the map.',
 use='Samples close together are more alike than your predictors explain. The simpler course option is a spatial smooth s(x, y) in a GAM; for regions that share borders, CAR models.',
 as_=['Leftover variation follows a smooth surface (for points) or a neighbour structure (for regions)'],
 br='Very few locations, or a mesh (the grid of triangles used to fit the surface) at the wrong scale.',
 chk='A variogram (how similarity drops with distance) of the residuals before and after; check that the estimated range is plausible.',
 pkg='mgcv, sdmTMB, INLA',
 code='gam(count ~ s(depth) + s(x, y), family = nb(), data = d)   # simple\nmesh <- sdmTMB::make_mesh(d, c("x", "y"), cutoff = 10)\nsdmTMB::sdmTMB(count ~ depth, data = d, mesh = mesh,\n               family = sdmTMB::nbinom2())',
 rel=['lmm', 'gls', 'lgcp', 'dsm'],
 fun="Tobler's first law of geography (1970): everything is related to everything else, but near things are more related than distant things.",
 src=['T19', 'T08'], gk=['sdmTMB and SPDE details', 'How to check it', 'Fun fact'])

# ---------------- counts ----------------
M['pois'] = C(n='Poisson GLM', a='Log-linear model', r=['count'], h=['eff'], d=2,
 w='The starting model for counts.',
 use='Whole-number counts from a fixed effort: animals per trap-night, satellite males per female horseshoe crab.',
 as_=['The variance equals the mean', 'Counts are independent', 'Real whole-number counts (an average of counts is not a count)'],
 br='Animals clump, so the counts vary much more than the average would suggest.',
 chk='Dispersion ratio: sum of squared Pearson residuals divided by residual df. Well above 1 means more spread than a Poisson allows (overdispersion). First look for missing predictors, grouping or zeros before switching to NB.',
 pkg='stats',
 code='fit <- glm(satell ~ width, family = poisson, data = crabs)\nsum(residuals(fit, type = "pearson")^2) / df.residual(fit)\n# unequal effort: + offset(log(trap_nights))',
 rel=['nb', 'zi', 'ztrunc', 'lmm', 'gam'],
 fun='"The data came from counts" doesn\'t make them Poisson. The Loyn bird abundance was an average of 20-minute counts, with decimals like 5.3 and 1.5, so the class used a Gamma GLM.',
 src=['T16', 'T19'], dec=['countfam'])

M['nb'] = C(n='Negative binomial GLM', a='NB2', r=['count'], h=['od', 'eff'], d=2,
 w='A count model that allows more spread than a Poisson.',
 use='Counts that vary a lot (overdispersed): some nights or traps catch far more than others.',
 as_=['Variance = mean + mean²/θ (θ controls the extra spread)'],
 br='An NB already expects more zeros than a Poisson. If it still expects too few, you may have zero inflation.',
 chk='DHARMa tests for dispersion and zero inflation; compare simulated and observed zeros, also within each group.',
 pkg='glmmTMB, MASS',
 code='glmmTMB(moths ~ habitat + temperature + (1 | site),\n        family = nbinom2, data = moth)\n# unequal effort: the offset has a fixed slope of 1\nglmmTMB(count ~ habitat + offset(log(trap_nights)) + (1 | site),\n        family = nbinom2, data = surveys)',
 rel=['pois', 'zi', 'hurdle'],
 fun='Parasites are the classic example: most hosts carry a few, and a few hosts carry most of them.',
 src=['T19', 'T16'], gk=['Fun fact'], dec=['countfam'])

M['zi'] = C(n='Zero-inflated model', a='ZIP, ZINB', r=['count'], h=['zero', 'od'], d=3,
 w='Some observations are "switched off" and always zero; the rest follow an ordinary count model.',
 use='More zeros than even a negative binomial expects, and two kinds of zero make sense: "switched off" and "zero by chance".',
 as_=['P(0) = π + (1 − π)·f(0): a zero comes from the switch (π) or by chance from the count model', 'Both the switch and the count can have predictors', 'Expected count = (1 − π)·μ'],
 br='The zeros are really animals you missed (that needs a detection model), or the switch and the count parts swap roles and the fit becomes unstable.',
 chk='Does the model reproduce the number and pattern of zeros, the positive counts and the largest counts? Use DHARMa or randomised quantile residuals.',
 pkg='glmmTMB',
 code='zinb <- glmmTMB(moths ~ habitat + temperature + (1 | site),\n                ziformula = ~ habitat + temperature,\n                family = nbinom2, data = moth)\npredict(zinb, type = "zprob")   # extra-zero probability',
 rel=['nb', 'hurdle', 'nmix', 'occ', 'tweedie'],
 fun="Zeros come in three kinds: sampling zeros (it was there, you missed it), ecological zeros (it couldn't be there) and chance zeros (it could be there, but none turned up). Each needs a different model (Martin et al. 2005).",
 src=['T19'], dec=['zihurdle', 'countfam'])

M['hurdle'] = C(n='Hurdle model', a='Two-part count model', r=['count'], h=['zero', 'od'], d=3,
 w='Two questions: any at all? Then: how many, if some?',
 use='Presence and abundance are separate processes: first whether a species uses a site, then how many there are where it does.',
 as_=['All zeros come from the first (yes/no) part', 'Positive counts follow a count model with zero removed (zero-truncated)'],
 br='Zeros can also happen by chance in suitable places. Then the zero-inflated story fits the biology better.',
 chk='Check the zeros and the positive counts separately. Choose between zero-inflated and hurdle by which story fits the biology, not by AIC alone.',
 pkg='glmmTMB, pscl',
 code='glmmTMB(moths ~ habitat + temperature + (1 | site),\n        ziformula = ~ habitat + temperature,\n        family = truncated_nbinom2, data = moth)',
 rel=['zi', 'nb', 'ztrunc'],
 fun='In a zero-inflated model, the yes/no part is the chance of being "switched off". In a hurdle model, it is simply the chance of a zero. Same data, different questions.',
 src=['T19'], dec=['zihurdle', 'countfam'])

M['ztrunc'] = C(n='Zero-truncated count model', a='Positive-only counts', r=['count'], h=['trunc'], d=3,
 w='For counts that can never be zero, because zeros never enter the data.',
 use="Parasites counted only in infected fish, or group size (a group of zero animals doesn't exist).",
 as_=['P(Y = y | Y > 0) = P(Y = y) / (1 − P(0)): the usual probabilities, rescaled without zero', 'Results only apply to units that made it into the data'],
 br='You want to know what makes a fish infected at all, but the data contain no uninfected fish. That needs a different design.',
 chk='Compare the observed and predicted distributions of the counts.',
 pkg='glmmTMB',
 code='glmmTMB(parasites ~ length_cm + habitat,\n        family = truncated_nbinom2, data = fish)',
 rel=['pois', 'hurdle', 'cens'],
 fun="Sometimes zeros are impossible by nature: when modelling beaked whale group size from acoustic footprints, a group of size zero simply doesn't exist (Marques et al. 2019).",
 src=['T19'], dec=['truncens', 'countfam'])

# ---------------- detection ----------------
M['nmix'] = C(n='N-mixture model', a='Repeated counts, Royle 2004', r=['count'], h=['rv', 'det'], d=4,
 w='Estimates the true number of animals from repeated counts when you miss some.',
 use='Unmarked animals counted several times at each site within a short season.',
 as_=['True number Nᵢ ~ Poisson or NB(λᵢ); each count Yᵢⱼ ~ Binomial(Nᵢ, p), where p is the chance to count an animal', 'No animals arrive or leave between visits (closed population)', 'Both the abundance and the detection parts of the model are right'],
 br="Animals move in and out between visits, detection changes in ways you didn't model, or you have few repeat visits.",
 chk="Goodness of fit by parametric bootstrap; check that the estimate doesn't change when you raise K (the maximum abundance allowed). Treat very large abundance estimates as a warning sign.",
 pkg='unmarked',
 code='umf <- unmarkedFramePCount(y = counts, siteCovs = sc)\npcount(~ wind ~ forest, data = umf, K = 100)',
 rel=['occ', 'distance', 'pois'],
 fun="A published Bayesian model estimated up to 108 manatees in Deepwater Horizon oil areas, from surveys that saw zero. Your lecturer's review: it would give about the same number in 1998, in 2015, or in Australia. Complex models can lean hard on hidden assumptions.",
 src=['T19', 'T05'], gk=['The K check'], dec=['detect'])

M['distance'] = C(n='Distance sampling', a='Line and point transects, MCDS, MRDS', r=['count'], h=['det'], d=3,
 w='Uses how far away each animal was to work out how many you missed.',
 use='Transect or point counts with a distance to each animal. MCDS adds things that change detection (sea state, group size); MRDS uses two independent observers to check how many are missed even on the line.',
 as_=['Transects are placed independently of where the animals are', 'Animals on the line are always seen', 'Distances are measured accurately', 'Animals are recorded where they were before they reacted to you'],
 br='Animals flee or dive before you see them. Fixing a broken assumption needs a better design or model, not just another detection curve shape.',
 chk='Plot the detection function over the histogram of distances, and check goodness of fit. Try at least the half-normal and hazard-rate shapes.',
 pkg='Distance',
 code='ds(deer, truncation = 200, key = "hn")\nds(deer, truncation = 200, key = "hr")\n# MCDS:\nds(distdata, key = "hr", formula = ~ as.factor(beaufort) + size)',
 rel=['dsm', 'nmix', 'occ'],
 fun='In the deer example, half-normal, hazard-rate and uniform + cosine fits had AICs within 0.6 of each other. When AICs tie, choose by shape, assumptions and diagnostics.',
 src=['T19', 'T08'], dec=['detect'])

M['dsm'] = C(n='Density surface model', a='DSM, spatial distance sampling', r=['count'], h=['det', 'sp', 'nl', 'eff'], d=4,
 w='A GAM of counts per transect segment, corrected for missed animals with a distance-sampling detection curve.',
 use='Line-transect surveys where you want a density map, how abundance depends on the environment, and where the estimates are uncertain. With repeated surveys you can also see the distribution shift.',
 as_=['A good detection curve (the distance-sampling assumptions hold)', 'Survey effort cut into segments, each with its own predictor values', 'A prediction grid with every predictor and the area of each cell'],
 br='You predict outside the surveyed area or period, or choose models by AIC alone: the best-fitting model can be the most biased.',
 chk='gam.check(); compare AIC and deviance explained; map the CV (coefficient of variation) of predictions to see where estimates are uncertain.',
 pkg='dsm, Distance, mgcv',
 code='df_hr <- ds(distdata, key = "hr")\nfit <- dsm(count ~ s(depth) + s(x, y), ddf.obj = df_hr,\n           segment.data = segdata, observation.data = obsdata,\n           family = tw(), method = "REML")\nsum(predict(fit, preddata, preddata$area))\n# the offset (segment area x detection probability) is built in',
 rel=['distance', 'gam', 'tweedie', 'sglmm'],
 fun='47 sightings of pantropical spotted dolphins in the Gulf of Mexico (groups of 15 to 650 animals) became an estimate of about 28,000 dolphins. And a beaked whale model used beyond its survey area gave wildly wrong numbers (Bouchet et al. 2019).',
 src=['T08', 'T19'], dec=['detect'])

# ---------------- binary / proportions / categories ----------------
M['logit'] = C(n='Logistic GLM', a='Binomial GLM', r=['bin'], h=[], d=2,
 w='Models the chance that a species is present.',
 use='Presence or absence at sites, when you almost never miss the species. Class example: a peat mite present in 35 of 70 soil cores.',
 as_=['Every 0 is a true absence', 'Sites are independent'],
 br='The species is easy to miss, or nearby sites are alike.',
 chk='Binned or DHARMa residuals. Report predicted probabilities, not only log-odds; build intervals on the logit (link) scale.',
 pkg='stats',
 code='fit <- glm(present ~ water_content, family = binomial, data = mites)\nexp(coef(fit))   # odds ratios',
 rel=['occ', 'lmm', 'gam', 'binprop'],
 fun='A zero here quietly assumes you would always have seen the species if it were there.',
 src=['T16', 'T18'], gk=['Fun fact'], dec=['detect'])

M['occ'] = C(n='Occupancy model', a='Site occupancy, MacKenzie 2002', r=['bin', 'comm'], h=['rv', 'det'], d=4,
 w='Separates "is it there?" (ψ, occupancy) from "did I see it?" (p, detection).',
 use='Repeated visits to sites where the species can be missed. The visits only tell you about detection if each site stays occupied (or empty) during them.',
 as_=['zᵢ ~ Bernoulli(ψᵢ): site i is occupied or not; yᵢⱼ ~ Bernoulli(zᵢ·pᵢⱼ): you can only see it where it is', "Sites don't change status within a season (closed)", 'No false detections', 'Sites are independent'],
 br='You misidentify species, or animals move between sites between visits.',
 chk='MacKenzie-Bailey goodness-of-fit test (AICcmodavg::mb.gof.test).',
 pkg='unmarked, spOccupancy',
 code='umf <- unmarkedFrameOccu(y = detection_history,\n        siteCovs = site_covs, obsCovs = survey_covs)\noccu(~ wind + survey_date   # detection\n     ~ forest + elevation,  # occupancy\n     data = umf)\n# spatial or multi-species: spOccupancy::spPGOcc(), msPGOcc()',
 rel=['logit', 'nmix', 'dynocc'],
 fun='With a 30% chance per visit to spot it, three visits still miss 34% of occupied sites (0.7 × 0.7 × 0.7).',
 src=['T19'], gk=['MacKenzie-Bailey test', 'Fun fact'], dec=['detect'])

M['dynocc'] = C(n='Dynamic occupancy', a='Multi-season occupancy', r=['bin', 'time'], h=['rv', 'det', 'tm'], d=5,
 w='Occupancy across seasons, including sites gained (colonisation) and lost (local extinction).',
 use='The same sites surveyed several times within a season, over several seasons.',
 as_=["Sites don't change within a season, but can between seasons"],
 br='Too few seasons to tell colonisation and extinction apart.',
 chk='Goodness of fit by parametric bootstrap; check that no estimate is stuck at 0 or 1.',
 pkg='unmarked',
 code='colext(psiformula = ~1, gammaformula = ~forest,\n       epsilonformula = ~1, pformula = ~date, data = umf)',
 rel=['occ', 'ss'],
 fun="It turns Levins' 1969 idea of habitat patches blinking on and off into something you can estimate.",
 src=['T19'], gk=['Most of this card: the course only mentions multi-season occupancy in unmarked'], dec=['detect'])

M['binprop'] = C(n='Binomial GLM for proportions', a='k out of n', r=['prop'], h=[], d=2,
 w='Successes out of a known number of tries.',
 use='Occupied nest boxes out of those checked, eggs hatched out of eggs laid.',
 as_=['You know the number of tries', 'Tries are independent'],
 br='Tries within one unit are alike (eggs in one nest), so the data vary more than expected (overdispersion). Use quasibinomial, beta-binomial or a mixed model.',
 chk='Residual deviance divided by its degrees of freedom; well above 1 means extra spread.',
 pkg='stats, glmmTMB',
 code='glm(cbind(occupied, inspected - occupied) ~ habitat,\n    family = binomial, data = boxes)',
 rel=['beta', 'logit', 'lmm'],
 fun='3 out of 5 and 60 out of 100 are both 60%, but the second is much more certain. A percentage without its denominator throws information away.',
 src=['T16'], gk=['The overdispersion fixes in "Breaks when"'], dec=['start'])

M['beta'] = C(n='Beta regression', a='Proportions without a count', r=['prop'], h=[], d=3,
 w='For continuous shares between 0 and 1, like percent cover.',
 use='Percent cover or other shares with no number of tries behind them.',
 as_=['Values strictly between 0 and 1', 'Logit link for the mean, plus a precision parameter for the spread'],
 br='The data contain exact 0s or 1s. Squeeze them slightly inside (0, 1) or use a zero-one inflated beta.',
 chk='Residuals against fitted values; try letting the precision (how tightly values sit around the mean) depend on predictors.',
 pkg='betareg, glmmTMB',
 code='betareg(cover ~ grazing | grazing, data = plots)',
 rel=['binprop', 'lm'],
 fun='Its popular form comes from Ferrari and Cribari-Neto (2004), who described it with a mean and a "precision" instead of the usual two shape numbers.',
 src=['T16'], gk=['Everything beyond "strictly between 0 and 1, logit link, needs more than glm()": no worked example in the course'], dec=['start'])

M['multinom'] = C(n='Multinomial regression', a='Baseline-category logits', r=['cat'], h=[], d=3,
 w='For a response that falls into three or more unordered categories.',
 use='Which of four parasite types a bird carries, or none; which habitat type an animal uses.',
 as_=['Each observation falls in exactly one category', 'One equation for each category except the reference', 'The category probabilities add up to 1'],
 br='The categories are ordered (use an ordinal model), or many categories are rare.',
 chk='Compare predicted and observed category shares.',
 pkg='nnet',
 code='nnet::multinom(parasite_type ~ temperature + altitude, data = birds)',
 rel=['logit'],
 fun='exp(β) compares each category with a reference category, so with 5 categories you read 4 sets of coefficients.',
 src=['T16'], gk=['R package and code', 'Breaks when', 'How to check it'], dec=['start'])

# ---------------- points ----------------
M['csr'] = C(n='Homogeneous point process', a='Complete spatial randomness', r=['pts'], h=[], d=2,
 w='Points scattered completely at random: the baseline you compare real patterns with.',
 use='Asking whether trees, nests or burrows are clumped, evenly spaced or random. It is a baseline to test against, not an ecological explanation.',
 as_=['The same density of points everywhere', 'Points are placed independently of each other'],
 br='Real patterns almost always break it. That is the point: you test against it.',
 chk='Ripley\'s K or the L function compared with simulations of randomness (an "envelope"); counts per square (quadrats).',
 pkg='spatstat',
 code='plot(envelope(trees, Lest, nsim = 99))',
 rel=['ipp', 'lgcp'],
 fun="Ripley's K function (1977) counts how many neighbours a point has within each distance, compared with chance.",
 src=['T19'], gk=['Fun fact'])

M['ipp'] = C(n='Inhomogeneous Poisson process', a='IPP, ppm', r=['pts'], h=['po', 'eff'], d=3,
 w='The density of points follows habitat maps.',
 use='Mapped trees, nests or presence-only records together with habitat layers. Intensity means the expected number of points per unit area, not a probability.',
 as_=['log λ(s) = β₀ + β₁x₁(s) + ...: the log of the point density at location s is a linear model of the habitat there', 'Points are independent once habitat is accounted for', 'Habitat values are known everywhere in the study area, not only at the points'],
 br="Points still clump after the habitat predictors (dispersal, habitat you didn't measure). With presence-only data you are modelling ecology × where people searched.",
 chk='Residual maps, counts per square, and simulation envelopes for nearest-neighbour or K functions. A smooth surface that runs through the points does not prove the model is right.',
 pkg='spatstat',
 code='tree_ppp <- ppp(trees$x_m, trees$y_m, window = owin(c(0, 100), c(0, 100)))\nfit <- ppm(tree_ppp ~ elevation + canopy_openness,\n           covariates = list(elevation = elev_im, canopy_openness = canopy_im))\nexp(coef(fit))   # intensity ratios\n# presence-only records: add an effort layer (e.g. distance to road)\n# as a covariate, then predict with effort held fixed',
 rel=['csr', 'lgcp', 'sdm'],
 fun='Your lecturer floated a paper titled "If you have used MAXENT you have done it wrong with probability X", counting MaxEnt studies that ignored sampling effort. With presence-only data, what you see = where the species lives × where people looked.',
 src=['T19', 'T04'])

M['lgcp'] = C(n='Log-Gaussian Cox process', a='LGCP', r=['pts'], h=['sp'], d=5,
 w='A point model with a hidden random surface that makes points cluster.',
 use='Points still clump after you account for habitat.',
 as_=['The clustering comes from a smooth hidden random surface'],
 br='Few points, or very slow fits on fine grids.',
 chk='Compare the K function of your data with simulations from the fitted model.',
 pkg='spatstat, inlabru',
 code='fit <- kppm(tree_ppp ~ elevation, clusters = "LGCP",\n            data = list(elevation = elev_im))\nplot(envelope(fit, Lest, nsim = 39))',
 rel=['ipp', 'sglmm'],
 fun='The "Cox" is David Cox, who described these doubly random processes in 1955. He is the same Cox as in the Cox survival model.',
 src=['T19'], gk=["The LGCP model itself, its code and fun fact: the course covers clustering after covariates but doesn't name LGCP"])

# ---------------- time ----------------
M['arima'] = C(n='ARIMA', a='AR, MA, ARMA, ARIMA', r=['time'], h=['tm'], d=3,
 w='Each value depends on recent values (AR), recent random shocks (MA), or both.',
 use='One long, evenly spaced series that you want to describe or forecast. ARIMA first takes differences (this year minus last year) when the level or trend drifts.',
 as_=['Evenly spaced in time', 'Stable (stationary) after taking differences d times'],
 br="The series has gaps, or the counts have large measurement error. ARIMA describes how the series moves; it doesn't explain the ecological cause.",
 chk='ACF of the residuals. Test forecasts on the last part of the series (or a rolling start point), at the forecast distance you care about.',
 pkg='stats, forecast',
 code='fit <- arima(log_counts, order = c(1, 0, 0))   # AR(1)\npredict(fit, n.ahead = 10)',
 rel=['gls', 'ss', 'its'],
 fun='Splitting a time series into random training and test rows lets the model peek at the future. For time series, always test on later data.',
 src=['T19'])

M['its'] = C(n='Interrupted time series', a='Before-after trend model', r=['time'], h=['tm', 'step'], d=3,
 w='Asks whether a series changed level or slope after a known event.',
 use='A management action, dam removal or policy on a known date: model the trend before, the jump, and the change in slope.',
 as_=['A believable trend before the event', 'Seasons and autocorrelation are taken into account'],
 br='Something else changed at the same time. The estimate compares reality with what the model thinks would have happened without the event; that is not automatically a cause.',
 chk='ACF of the residuals; does the model fit the period before the event well?',
 pkg='nlme',
 code='gls(y ~ time + after + time_since_event,\n    correlation = corAR1(form = ~ time), data = d)',
 rel=['gls', 'arima'],
 fun="The event effect compares reality with the model's guess of what would have happened. If that guess is wrong, so is the effect.",
 src=['T19'], gk=['R code and variable names'])

M['ss'] = C(n='State-space model', a='Hidden process model', r=['time', 'count'], h=['tm', 'obs', 'gaps'], d=4,
 w='Models the true state (say, the real population) and your noisy measurements of it separately.',
 use='Population counts, timing of events (phenology) or monitoring data with measurement error or missing years.',
 as_=['True state: xₜ = f(xₜ₋₁) + process noise (real ups and downs)', 'Measurement: yₜ = g(xₜ) + observation error (counting mistakes)'],
 br="Short series can't tell real population changes from measurement noise.",
 chk='Check the residuals of both parts, and check that the two noise levels can be told apart.',
 pkg='MARSS, TMB',
 code='MARSS(t(log_counts), model = list(Q = "diagonal and equal"))',
 rel=['arima', 'dynocc', 'ssmove'],
 fun='The Kalman filter at the heart of these models helped steer the Apollo missions to the Moon.',
 src=['T19'], gk=['MARSS code', 'Fun fact'])

# ---------------- marked ----------------
M['lp'] = C(n='Closed capture-recapture', a='Lincoln-Petersen and relatives', r=['mark'], h=['det', 'rv'], d=3,
 w='Estimates population size from how many marked animals you catch again.',
 use='A closed population (no one arrives or leaves) sampled two or more times.',
 as_=['Closed: no births, deaths or movement during the study', 'Every animal has the same chance of being caught', 'Marks are not lost', 'Marked animals mix fully with the others'],
 br='Some animals are easier to catch than others, which makes the estimate too low. Or animals learn to like or avoid traps (trap-happy, trap-shy).',
 chk='Compare models with behaviour, time or individual differences in catchability, using AICc.',
 pkg='RMark',
 code='# by hand: N = M * C / R\n40 * 30 / 10   # 120\n# RMark (needs Program MARK):\npd <- process.data(ch, model = "Closed")\nmark(pd)',
 rel=['cjs', 'scr', 'nmix'],
 fun='40 marked, 30 caught, 10 of those marked: N̂ = 120, although only 60 animals were ever seen. The share of marked animals in the second catch estimates the share marked in the whole population.',
 src=['T19'], dec=['detect'])

M['cjs'] = C(n='Cormack-Jolly-Seber', a='CJS, open population', r=['mark'], h=['det', 'rv', 'tm'], d=4,
 w='Estimates survival from recaptures of marked animals, correcting for the ones you missed.',
 use='Marked animals seen or caught again over several occasions.',
 as_=['Marks are not lost', 'Every marked animal has the same chances of surviving and being seen', 'Animals that leave for good look the same as animals that died'],
 br='Animals learn to like or avoid traps, or lose their tags.',
 chk='RELEASE goodness-of-fit tests (R2ucare); estimate overdispersion ĉ; compare models with AICc.',
 pkg='RMark, marked',
 code='pd <- process.data(ch, model = "CJS")\ndd <- make.design.data(pd)\nmark(pd, dd, model.parameters = list(Phi = list(formula = ~ time)))',
 rel=['lp', 'scr'],
 fun='Cormack, Jolly and Seber each published the model independently in 1964 and 1965.',
 src=['T19'], gk=['Assumptions', 'RELEASE tests', 'Fun fact'])

M['scr'] = C(n='Spatial capture-recapture', a='SCR, SECR', r=['mark'], h=['det', 'sp'], d=5,
 w='Capture-recapture that uses where each animal was caught to estimate density.',
 use='Camera traps, hair snares or sound recorders that detect recognisable individuals at known places.',
 as_=['Each animal has a home-range centre', 'The chance of detection drops with distance from that centre to the detector', 'A habitat mask sets where centres can be'],
 br='Too few animals caught at more than one trap to estimate how far they move.',
 chk="Check that density doesn't change when you widen the mask buffer (the area around the traps where animals could live).",
 pkg='secr',
 code='ch <- read.capthist("captures.txt", "traps.txt")\nmask <- make.mask(traps(ch), buffer = 2000)\nsecr.fit(ch, mask = mask, model = D ~ forest)',
 rel=['lp', 'cjs', 'distance'],
 fun='Catching the same animal at different traps shows how far it moves. That turns "how many" into "how many per km²" without guessing the area you sampled.',
 src=['T19'], gk=['Breaks when', 'How to check it'], dec=['detect'])

# ---------------- toolbox deck ----------------
T = {}
T['hmm'] = C(n='Hidden Markov movement model', a='HMM, behavioural states', r=['move'], h=['tm'], d=4,
 w='Finds hidden behaviours, such as travelling and foraging, from step lengths and turning angles.',
 use='GPS or other tracks recorded at regular intervals, when you want to know when an animal switches behaviour and what drives the switches.',
 as_=['A hidden behaviour that switches according to fixed probabilities (a Markov chain)', 'Each behaviour has its own typical step lengths and turning angles', 'Regular time steps'],
 br='The time between fixes changes, or one "state" lumps several real behaviours together.',
 chk='Simulate tracks from the fitted model: do they reproduce the steps, turns and switching of the real track? Matching step lengths alone is not enough.',
 pkg='momentuHMM, moveHMM',
 code='d <- prepData(track, type = "UTM", coordNames = c("x_m", "y_m"))\nfitHMM(d, nbStates = 2,\n       dist = list(step = "gamma", angle = "vm"),\n       Par0 = list(step = c(25, 120, 20, 45), angle = c(0.8, 0.2)))',
 rel=['ssmove', 'ssf', 'ss'],
 fun='"State 1" and "State 2" mean nothing on their own. You name them travelling or foraging from their steps, turns and what you know about the animal. Your lecturer has fitted a related model to whale dives (Langrock, Marques et al. 2014).',
 src=['T19', 'T05'])

T['ssmove'] = C(n='Movement state-space model', a='Location-error model', r=['move'], h=['tm', 'obs', 'gaps'], d=5,
 w='Separates the true path from noisy GPS or Argos locations.',
 use='Tracks with large location error, gaps or irregular timing.',
 as_=['True location: xₜ = f(xₜ₋₁) + movement noise', 'Recorded location: yₜ = xₜ + location error'],
 br="Short or sparse tracks can't separate real movement from location error.",
 chk='Simulate from the fitted model and compare with the track; compare fitted and recorded locations.',
 pkg='aniMotum',
 code='fit <- aniMotum::fit_ssm(argos_data, model = "crw", time.step = 6)\nplot(fit)',
 rel=['hmm', 'ss'],
 fun='Without an observation model, location error looks like movement: a seal sitting still can appear to zigzag across kilometres of sea.',
 src=['T19'], gk=['Breaks when', 'R code details', 'Fun fact'])

T['ssf'] = C(n='Resource and step selection', a='RSF, SSF, iSSA', r=['move', 'bin'], h=[], d=4,
 w='Compares where animals went with where they could have gone.',
 use='Habitat selection from tracking data. An RSF (resource selection function) compares used with available locations; an SSF (step selection function) compares each real step with random steps the animal could have taken.',
 as_=['What counts as "available" is defined sensibly', 'Used and available points are comparable'],
 br='You read the coefficients as absolute habitat preference. They only describe selection compared with the "available" points you chose.',
 chk='Check how results change with the number and definition of available points.',
 pkg='amt, survival',
 code='# RSF\nglm(used ~ forest + elevation, family = binomial, data = pts)\n# step selection\namt::fit_issf(steps, case_ ~ forest + sl_ + log(sl_) + strata(step_id_))',
 rel=['hmm', 'logit', 'sdm'],
 fun='Change what you call "available" and the same animal can look like it loves or avoids a habitat. Fieberg et al. (2021) is the how-to guide.',
 src=['T19'], gk=['How to check it'])

T['sdm'] = C(n='Species distribution model', a='SDM, ENM, MaxEnt, ensembles', r=['bin', 'pts'], h=['sp', 'po'], d=3,
 w='Maps where a species could live from occurrences and environmental layers.',
 use='Presence/absence, presence-only or background points plus climate, habitat and human layers, for conservation, invasions or climate projections.',
 as_=['Records show where the species is, not just where people go', 'Map resolution matches how accurate the locations are', 'The study area for fitting (calibration area) is chosen with care', 'Predictors are not strongly correlated'],
 br='Sampling bias (records near roads and cities), clustered points, correlated predictors, or projecting into climates not in your data.',
 chk='Use at least two evaluation measures (AUC, Boyce index for presence-only, F-measures, confusion matrix), ideally on independent test data.',
 pkg='maxnet, biomod2, dismo',
 code='# presence-absence GLM version\nglm(present ~ temp + forest, family = binomial, data = d)\n# MaxEnt-style\nmaxnet::maxnet(p = pa, data = env)',
 rel=['ipp', 'logit', 'ml', 'gam'],
 fun='Turning a suitability map into suitable/unsuitable "is not necessary, better keep the continuous results". And AUC can be misleading (Lobo et al. 2008).',
 src=['T07', 'T04', 'T19'], gk=['R packages and code'])

M['penal'] = C(n='Penalized regression', a='Ridge, LASSO, elastic net', r=['cont', 'count', 'bin'], h=['many'], d=3,
 w="Shrinks coefficients so a model with many predictors doesn't fit noise.",
 use='Many correlated predictors (climate, habitat, remote sensing, eDNA, genomics), sometimes more predictors than sites, when the goal is prediction.',
 as_=['The same family and predictors you would choose anyway', 'The amount of shrinking (λ) is chosen by cross-validation', 'Cross-validation folds keep nearby sites or years together'],
 br="You read a non-zero coefficient as an important cause. Shrinking doesn't fix a bad design, confounding or spatial dependence.",
 chk='Compare several α values on the same folds; lambda.1se shrinks more than lambda.min; test on new sites, regions or years.',
 pkg='glmnet',
 code='x <- model.matrix(occurrence ~ ., data = habitat)[, -1]\ncv <- cv.glmnet(x, habitat$occurrence, family = "binomial",\n                alpha = 0.5, foldid = habitat$spatial_block)\ncoef(cv, s = "lambda.1se")',
 rel=['ml', 'logit', 'lm'],
 fun='Ridge keeps every predictor a little, LASSO drops some to exactly zero, and elastic net mixes both. With correlated predictors, LASSO can pick a different "winner" from a slightly different sample.',
 src=['T19'], dec=['collin'])

T['ml'] = C(n='Machine learning', a='Random forest, boosted trees, neural nets', r=['cont', 'count', 'bin', 'cat'], h=['many', 'nl'], d=4,
 w='Flexible prediction machines for complex patterns.',
 use='Prediction is the goal and you have plenty of data and predictors, such as distribution maps or classifying animal sounds.',
 as_=['The training data look like the places where you will predict', 'Resampling keeps groups, areas and time periods together'],
 br="You want to understand mechanisms or causes: good predictions don't reveal them.",
 chk='Cross-validate by leaving out whole groups, areas or time periods, never random rows.',
 pkg='randomForest, gbm, dismo',
 code='randomForest::randomForest(factor(present) ~ ., data = train)\ndismo::gbm.step(data = d, gbm.x = 2:8, gbm.y = 1, family = "bernoulli")',
 rel=['penal', 'sdm', 'gam'],
 fun='Your class heard a talk on machine learning for bioacoustics: models trained on many species can cluster calls of species they never heard during training.',
 src=['T19', 'T07', 'T04'], gk=['R code'])

M['pcareg'] = C(n='Regression on PCA axes', a='Principal component regression, composite predictors', r=['cont', 'pos', 'count', 'bin'], h=['many'], d=2,
 w='Combines a bundle of correlated predictors into a few independent axes, then uses those in an ordinary model.',
 use='Ten climate variables that all say "warm and dry" in slightly different ways. Run a PCA on the scaled predictors, keep the first axes, and use them as predictors in an LM, GLM or GAM with the family your response needs.',
 as_=['Predictors scaled before the PCA, otherwise the one with the biggest units dominates', 'You can give each axis an ecological meaning from its loadings', 'The response model still needs the right family and independent data'],
 br="An axis mixes things you need to separate, so you can't say whether temperature or rain does the work. Or the variable that matters for your species ends up on a minor axis you dropped.",
 chk='Read the loadings (how much each variable contributes) to name each axis; check collinearity in the final model; then the usual residual checks.',
 pkg='stats, performance',
 code='pc <- prcomp(d[, c("tmax", "tmin", "rain", "frost_days")], scale. = TRUE)\nsummary(pc)          # variance explained by each axis\npc$rotation[, 1:2]   # loadings: what each axis means\nd$warm_dry <- pc$x[, 1]\nfit <- glm(present ~ warm_dry + forest, family = binomial, data = d)\nperformance::check_collinearity(fit)',
 rel=['mlr', 'penal', 'lm', 'logit'],
 fun='The first climate axis is often altitude in disguise. Add altitude to the model as well, and the collinearity sneaks back in through the side door.',
 src=['T11', 'T07'], gk=['This card except the collinearity check: the course raises collinearity (Portal starter, SDM guest lecture) but does not teach PCA regression'], dec=['collin'])

M['ordinal'] = C(n='Ordinal regression', a='Cumulative link model, proportional odds', r=['ord'], h=[], d=3,
 w='For ordered scores such as cover classes, where 3 is more than 2 but not exactly "one unit" more.',
 use='Braun-Blanquet cover classes, a 1 to 5 body condition score, or damage scored none / low / medium / high. An LM on the scores assumes equal steps between classes; a multinomial model throws the order away.',
 as_=['The categories have a natural order', 'Proportional odds: a predictor shifts every cut-point by the same amount', 'Independent observations, or a random effect with clmm()'],
 br='A predictor affects the low and high classes differently (the "proportional odds" assumption fails), or some classes are almost empty.',
 chk='nominal_test() on the fit checks proportional odds; merge near-empty classes before fitting; compare predicted and observed class shares.',
 pkg='ordinal, MASS',
 code='library(ordinal)\nd$cover <- factor(d$cover, ordered = TRUE,\n                  levels = c("r", "+", "1", "2", "3", "4", "5"))\nfit <- clm(cover ~ grazing + moisture, data = d)\nnominal_test(fit)   # proportional odds check\n# plots grouped in sites:\nclmm(cover ~ grazing + (1 | site), data = d)',
 rel=['multinom', 'logit', 'ranks', 'lmm'],
 fun="Behind an ordinal model hides an invisible continuous variable, like true plant cover, chopped into classes at cut-points. The model estimates the cut-points, so the steps between classes don't have to be equal.",
 src=[], gk=['This whole card: ordered responses are not covered in the course slides'])

M['surv'] = C(n='Survival analysis', a='Time to event, Kaplan-Meier, Cox model', r=['event'], h=['cens'], d=3,
 w='How long until something happens: death, hatching, germination, leaving a site.',
 use='Days until a nest fails, seeds germinate or a tagged fish leaves the river. Units where nothing happened before the study ended stay in the data as censored times, not as missing values.',
 as_=['Censoring has nothing to do with risk (a nest is not dropped because it was about to fail)', 'Cox model: proportional hazards, so a predictor multiplies the risk by the same factor at all times', 'Independent units, or a random effect (called frailty) for groups'],
 br='The risks of two groups cross over time (one habitat is dangerous early, the other late). Or you found nests partway through their life (late entry) but count them from day 0.',
 chk='Plot Kaplan-Meier curves per group first; cox.zph() checks proportional hazards; count how many units are censored and why.',
 pkg='survival',
 code='library(survival)\nkm <- survfit(Surv(days, failed) ~ habitat, data = nests)\nplot(km)          # Kaplan-Meier curves\ncox <- coxph(Surv(days, failed) ~ habitat + height, data = nests)\nexp(coef(cox))    # hazard ratios\ncox.zph(cox)      # proportional hazards check',
 rel=['cens', 'logit', 'cjs', 'ztrunc'],
 fun='A nest still active when fieldwork ends is not missing data: it tells you it lasted at least that long. Drop those nests and survival looks shorter than it really is.',
 src=['T19'], gk=['R code, Kaplan-Meier and the Cox model: the course names survival analysis as the main framework for censoring and late entry, and points to Moore (2016)'])

M['mvglm'] = C(n='Multi-species model', a='Multivariate GLM, joint species model, community data', r=['comm', 'count', 'bin'], h=[], d=4,
 w='Models a whole sites × species table at once, instead of one species at a time.',
 use='Counts of 30 invertebrate species in grazed and ungrazed plots: does the community respond, and which species drive it? manyglm fits one GLM per species and tests them together; gllvm and Hmsc also estimate which species occur together. If species can be missed, use multi-species occupancy (spOccupancy::msPGOcc).',
 as_=['Each species gets a family that fits how its spread grows with its mean, often negative binomial', 'Independent sites, or resampling that respects the design', 'Joint models: species co-occurrence is captured by a few hidden variables'],
 br="Most species have only a few non-zero records. Or you read species that occur together as species interacting, when a shared habitat you didn't measure gives the same pattern.",
 chk='plot(fit) shows residuals against fitted values for all species (look for a fan shape); compare negative binomial with Poisson; look at rare species separately.',
 pkg='mvabund, gllvm, Hmsc, spOccupancy',
 code='library(mvabund)\nY <- mvabund(spp)            # sites x species table\nfit <- manyglm(Y ~ grazing, family = "negative.binomial")\nplot(fit)\nanova(fit, p.uni = "adjusted")   # community test + each species',
 rel=['nb', 'occ', 'ml', 'pois', 'logit'],
 fun='Distance-based methods, like PERMANOVA on Bray-Curtis, can mistake a change in variability for a change in the community. Common species are also the most variable, and model-based methods take that into account.',
 src=['T19'], gk=['This card except multi-species occupancy: the course names spOccupancy multi-species models but not mvabund, gllvm or Hmsc'])

for k in T:
    T[k]['deck'] = 'tool'
M.update(T)

# ---------------- classic tests deck ----------------
K = {}
K['ttest1'] = C(n='One-sample t-test', a='Compare a mean with a fixed value', r=['cont'], h=[], d=1, fam='lm',
 w='Is the mean different from a reference value? It is lm() with only an intercept.',
 use='One group of continuous measurements and a known reference, such as mean biomass vs 250 g m⁻².',
 as_=['Roughly normal values (or a large sample)', 'Independent observations'],
 br='The measurements come from a few sites or animals measured many times (pseudoreplication).',
 chk='A histogram or Q-Q plot of the values.',
 pkg='stats',
 code='t.test(d$biomass, mu = 250)\n# the same model:\nsummary(lm(I(biomass - 250) ~ 1, data = d))',
 rel=['ttest2', 'lm'],
 fun='lm(biomass ~ 1) also gives you the mean with its 95% interval: in the BioCON exercise, 201.7 (169.2 to 234.2) g m⁻².',
 src=['T14', 'T05'])
K['ttest2'] = C(n='Two-sample t-test', a='Student or Welch t-test', r=['cont'], h=[], d=1, fam='lm',
 w='Do two groups differ in their mean? It is lm() with one two-level factor.',
 use='Two independent groups, such as fertilised vs unfertilised plots.',
 as_=['Roughly normal within groups', 'Equal spread in both groups (Student) or not (Welch)', 'Independent observations'],
 br='The same plots or animals appear in both groups (use a paired test), or treatments were applied to only a few rings or sites.',
 chk='Boxplots per group; compare group spreads.',
 pkg='stats',
 code='t.test(biomass ~ nitrogen, data = d, var.equal = TRUE)\n# the same model:\nsummary(lm(biomass ~ nitrogen, data = d))',
 rel=['ttest1', 'paired', 'anova1', 'lm'],
 fun='The t-test and lm() give the same t and p; only the sign of t can flip, because t.test subtracts the groups in the other order.',
 src=['T14'], gk=['Welch variant'])
K['paired'] = C(n='Paired t-test', a='Before-after on the same units', r=['cont'], h=['re', 'step'], d=2, fam='lmm',
 w='Two measurements on the same units: a one-sample t-test on the differences.',
 use='The same nests, plots or animals measured before and after, or under two conditions.',
 as_=['Differences roughly normal', 'Pairs independent of each other'],
 br='More than two measurements per unit: use a mixed model with the unit as a random effect.',
 chk='Histogram of the differences.',
 pkg='stats, lme4',
 code='t.test(d$after, d$before, paired = TRUE)\n# the same idea:\nlm(I(after - before) ~ 1, data = d)\n# long format, one row per measurement:\nlmer(y ~ time + (1 | unit), data = long)',
 rel=['ttest2', 'rmanova', 'lmm'],
 fun='A paired test is the simplest mixed model: each unit gets its own baseline, and only the change matters.',
 src=[], gk=['This whole card: the course covers t-tests but not the paired version'])
K['anova1'] = C(n='One-way ANOVA', a='Compare 3+ group means', r=['cont'], h=[], d=1, fam='lm',
 w='Do several groups differ in mean? It is lm() with one factor.',
 use='One categorical predictor with three or more levels, such as four species-richness treatments.',
 as_=['Roughly normal within groups', 'Equal spread across groups', 'Independent observations'],
 br='Groups have very different spreads, or the "replicates" are subsamples of a few units.',
 chk='Residuals vs fitted and a Q-Q plot; spread per group. Post-hoc comparisons tell you which groups differ.',
 pkg='stats',
 code='anova(lm(biomass ~ richness_f, data = d))\n# classic call:\nsummary(aov(biomass ~ richness_f, data = d))',
 rel=['ttest2', 'anova2', 'ancova', 'lm'],
 fun='ANOVA codes a factor with k levels as k − 1 yes/no (dummy) variables. The F-test compares the model with and without them.',
 src=['T14'], gk=['Post-hoc comparisons'])
K['anova2'] = C(n='Two-way ANOVA', a='Two factors, with interaction', r=['cont'], h=[], d=2, fam='lm',
 w='Two factors at once, and whether the effect of one depends on the other.',
 use='A crossed design, such as CO₂ (ambient, enriched) × nitrogen (added or not).',
 as_=['Roughly normal residuals with equal spread', 'Independent observations', 'Ideally the same number of replicates in every combination (balanced)'],
 br='The factors were applied at different scales (CO₂ per ring, nitrogen per plot). That is a split-plot design and needs a mixed model.',
 chk='Plot the group means (interaction plot) and the residuals. With an interaction in summary(fit), each main-effect coefficient is its effect at the reference level of the other factor.',
 pkg='stats',
 code='fit <- lm(biomass ~ CO2 * nitrogen, data = d)\nanova(fit)   # rows: CO2, nitrogen, CO2:nitrogen\ninteraction.plot(d$CO2, d$nitrogen, d$biomass)',
 rel=['anova1', 'ancova', 'lmm', 'lm'],
 fun='In BioCON, the two-way ANOVA F values were 1.52 (CO₂), 18.4 (nitrogen) and 0.22 (interaction), identical from anova() and lm(). But CO₂ had only 3 real replicates per level.',
 src=['T14'], gk=['Unbalanced-design note'])
K['ancova'] = C(n='ANCOVA', a='Factor plus a continuous covariate', r=['cont'], h=[], d=2, fam='lm',
 w='Compares groups while adjusting for a number, such as body size or richness.',
 use='One or more factors plus a continuous predictor, such as biomass ~ log₂(richness) + CO₂ + nitrogen.',
 as_=['Same slope in every group (unless you add an interaction)', 'Roughly normal residuals, equal spread', 'Independent observations'],
 br='The slopes differ between groups but you forced them to be parallel, or the number you adjust for is itself changed by the treatment.',
 chk='Plot the response against the number, by group; test the group × number interaction.',
 pkg='stats',
 code='fit <- lm(biomass ~ log2_richness + CO2 + nitrogen, data = d)\nanova(fit)\n# do slopes differ by group?\nlm(biomass ~ log2_richness * nitrogen, data = d)',
 rel=['anova2', 'mlr', 'lm'],
 fun='ANCOVA mixes one number with categories. Five "different" tests (one- and two-sample t, one- and two-way ANOVA, ANCOVA) are all the same model, y = Xβ + ε, with different predictors.',
 src=['T14'])
K['rmanova'] = C(n='Repeated-measures ANOVA', a='Within-subject ANOVA, split-plot', r=['cont'], h=['re', 'tm'], d=3, fam='lmm',
 w='The same units measured several times. Today usually fitted as a mixed model.',
 use='Plots harvested every year, animals weighed every month, treatments applied at different scales (split-plot).',
 as_=['Units are independent of each other', 'Measurements within a unit are correlated', 'Classic RM-ANOVA also needs complete data and "sphericity" (similar correlation between all pairs of times)'],
 br='Missing measurements or uneven timing break classic RM-ANOVA; a mixed model handles both.',
 chk='The usual mixed-model checks; ACF of residuals within units for time trends.',
 pkg='lme4, nlme',
 code='lmer(log(biomass) ~ CO2 * nitrogen * year + (1 | ring/plot), data = bio)\n# add AR(1) between harvests with nlme::lme(..., correlation = corAR1())',
 rel=['paired', 'anova2', 'lmm', 'gls'],
 fun='The published BioCON analysis used a split-plot repeated-measures model. Your class reading suggests "flexible mixed models instead of old school ANOVAs".',
 src=['T14', 'T18'], gk=['Sphericity'])
K['slr'] = C(n='Simple linear regression', a='One continuous predictor', r=['cont'], h=[], d=1, fam='lm',
 w='A straight line through a cloud of points.',
 use='One continuous predictor, such as lizard weight against length.',
 as_=['The relationship is a straight line', 'Normal residuals with the same spread everywhere', 'Independent observations'],
 br='The relationship curves, the spread fans out, or the response cannot go negative.',
 chk='Scatterplot with the fitted line; residuals vs fitted; Q-Q plot.',
 pkg='stats',
 code='fit <- lm(peso ~ comp, data = lagartos)\nsummary(fit)\nabline(fit)',
 rel=['mlr', 'cor', 'lm', 'gam'],
 fun='Simulate data from your fitted line, refit, and repeat: you see how much the slope would wobble from sample to sample. That is the Class 6 exercise.',
 src=['T06'])
K['mlr'] = C(n='Multiple regression', a='Several predictors', r=['cont'], h=['many'], d=2, fam='lm',
 w='Several predictors at once; each slope is the effect holding the others fixed.',
 use='Body mass explained by hindfoot length, species, sex, plot type and year together.',
 as_=['Effects add up (unless you include interactions)', 'Predictors not too strongly correlated', 'Normal residuals with the same spread everywhere'],
 br='Predictors are strongly correlated (collinearity), so their separate effects cannot be told apart.',
 chk='plot(fit); VIF from performance::check_collinearity(fit). VIF = 1 / (1 − R²), where R² says how well the other predictors predict this one. State the reference level of each factor. drop1(fit, test = "F") tests a whole factor at once.',
 pkg='stats, performance',
 code='fit <- lm(log(weight) ~ hindfoot_length + species_id + sex +\n            plot_type + year_centered, data = rodents)\nperformance::check_collinearity(fit)',
 rel=['slr', 'ancova', 'lm', 'penal'],
 fun='Centring year (year − mean year) makes the intercept mean "a typical year" instead of "year 0", which is 2,000 years before the data.',
 src=['T11', 'T15'], dec=['collin'])
K['cor'] = C(n='Correlation', a='Pearson, Spearman', r=['cont'], h=['many'], d=1, fam='lm',
 w='How strongly two numbers move together, from −1 to 1.',
 use='Describing how two variables move together without calling one the response, or checking predictors for collinearity before a model.',
 as_=['Pearson: a straight-line relationship', 'Spearman: only that one goes up when the other does (ranks)', 'Independent pairs'],
 br='The relationship is curved, or a few outliers dominate. And correlation is not causation.',
 chk='Always plot the scatter first.',
 pkg='stats',
 code='cor.test(d$width, d$weight_kg)\n# the same p-value as the slope of\nlm(scale(weight_kg) ~ scale(width), data = d)',
 rel=['slr', 'mlr'],
 fun='The slope of a regression on standardised variables equals Pearson\'s r. In the horseshoe crab challenge, the course asks you to check how width and weight relate before putting both in one model.',
 src=['T16'], gk=['Pearson/Spearman details and the scaled-regression equivalence'], dec=['collin'])
K['chisq'] = C(n='Chi-square test', a='Contingency table, test of independence', r=['cat', 'count'], h=[], d=2, fam='pois',
 w='Are two categorical variables related? The same question as a Poisson (log-linear) GLM on the cell counts, which gives almost the same answer.',
 use='Counts in a table, such as nest outcome (success, fail) by habitat, or species by season.',
 as_=['Independent observations', 'Expected counts not too small (about 5 or more per cell)'],
 br='Small expected counts, or the same animals counted in several cells.',
 chk='Look at the expected counts and the standardised residuals in each cell.',
 pkg='stats',
 code='tab <- table(outcome = d$outcome, habitat = d$habitat)\nchisq.test(tab)\n# as a Poisson GLM: does the interaction matter?\nfit <- glm(Freq ~ outcome * habitat, family = poisson,\n           data = as.data.frame(tab))\nanova(fit, test = "Chisq")   # last row: the interaction',
 rel=['pois', 'logit', 'multinom'],
 fun='For a 2-column outcome (success or fail), the same question is a binomial GLM: glm(cbind(success, fail) ~ habitat, family = binomial).',
 src=[], gk=['This whole card: the course does not cover chi-square tests'])
K['ranks'] = C(n='Rank tests', a='Mann-Whitney / Wilcoxon, Kruskal-Wallis', r=['cont', 'ord'], h=[], d=1, fam='lm',
 w='t-test and ANOVA versions that use ranks instead of raw values.',
 use='Small samples with strong skew or outliers, when a transformation or a better family does not help. They also work for ordered scores (1 to 5), comparing two or more groups.',
 as_=['Independent observations', 'Groups have distributions of similar shape'],
 br='You need an effect size in real units, or the data are grouped. A GLM with the right family is often the better fix.',
 chk='Look at the group distributions.',
 pkg='stats',
 code='wilcox.test(y ~ group, data = d)\nkruskal.test(y ~ group, data = d)\n# approximately: lm(rank(y) ~ group, data = d)',
 rel=['ttest2', 'anova1', 'gamma'],
 fun='Most rank tests are close to a linear model on ranked data, as the "Common statistical tests are linear models" page from your class goodies shows.',
 src=[], gk=['This whole card (the course only links the "tests as linear models" page)'])
for k in K:
    K[k]['deck'] = 'classic'
M.update(K)

# ---------------- decision helpers ----------------
# node: q question, why note, a: list of answers [label, {'next': id} or {'end': text, 'go': [card ids], 'help': helper id}]
DEC = {}
DEC['start'] = dict(n='Where do I start?', src=['T19', 'T16'],
 intro='Answer a question or two about your data, and the helper points you to the right card. <details class="more"><summary>The course\'s full checklist</summary>Before choosing a model, your course asks: (1) what is one observation (a plot, a visit, an animal)? (2) are observations independent by design? (3) which values can the response take? (4) where do zeros or limits come from? (5) which part of the data answers your question: the average, the spread or the extremes? (6) what dependence is left? This helper starts with question 3.</details>',
 nodes={
  'a': dict(q='What did you record for each sample?', a=[
    ['A measurement::e.g. temperature, change in body mass (can be negative)', {'end': 'Start with a linear model. If the pattern bends, try a GAM. If observations come in groups, use a mixed model.', 'go': ['lm', 'gam', 'lmm']}],
    ['A positive amount with a few big values::e.g. biomass 0.2, 1.5, 40 g', {'next': 'pz'}],
    ['A count::e.g. 0, 3, 12 birds', {'end': 'Counts have their own helper.', 'help': 'countfam', 'go': ['pois']}],
    ['Yes or no::e.g. species seen (1) or not (0)', {'end': 'Binary data. First ask: could you have missed the species when it was there?', 'help': 'detect', 'go': ['logit']}],
    ['Successes out of a total::e.g. 3 of 8 eggs hatched', {'end': 'Binomial GLM with cbind(successes, failures). Keep the total (n) in the model; do not turn it into a bare percentage.', 'go': ['binprop']}],
    ['A share with no total behind it::e.g. 35% plant cover', {'end': 'Beta regression.', 'go': ['beta']}],
    ['One of several types::e.g. meadow, forest or wetland', {'end': 'Multinomial regression.', 'go': ['multinom']}],
    ['A ranked class::e.g. cover class 1 to 5', {'end': 'Ordinal regression keeps the order without pretending the steps are the same size. For a quick group comparison, a rank test.', 'go': ['ordinal', 'ranks']}],
    ['Time until something happens::e.g. days until a nest fails', {'end': 'Survival analysis. Units still waiting when the study ends are "censored": you know they lasted at least that long, so keep them.', 'help': 'truncens', 'go': ['surv', 'cens']}],
    ['Locations on a map::e.g. where each tree stands', {'end': 'The locations themselves are the response: use a point process.', 'go': ['csr', 'ipp', 'lgcp', 'sdm']}],
    ['One value per day or year, in order::e.g. a 30-year population index', {'end': 'Time-series models. Is it one long series, a noisy population count, or a before/after question?', 'go': ['gls', 'arima', 'ss', 'its']}],
    ['Marked animals caught again::e.g. ringed birds seen again', {'end': 'Capture-recapture.', 'go': ['lp', 'cjs', 'scr']}],
    ['A movement track::e.g. GPS points of one animal', {'end': 'Movement models in the toolbox deck.', 'go': ['hmm', 'ssmove', 'ssf']}],
    ['Many species per site::e.g. counts of 30 beetle species', {'end': 'Model all species together. If species can be missed, use multi-species occupancy.', 'go': ['mvglm', 'occ']}]]),
  'pz': dict(q='Are any values exactly zero?', a=[
    ['No::every value is above zero', {'end': 'Gamma GLM with a log link. If your question is about the spread or the extremes, see quantile or distributional regression.', 'go': ['gamma', 'qreg', 'gamlss']}],
    ['Yes, some are zero::e.g. empty hauls', {'end': 'Tweedie, or a two-part model if "is there any?" and "how much?" have different drivers.', 'go': ['tweedie']}]])})

DEC['countfam'] = dict(n='Which count model?', src=['T16', 'T19'],
 intro='Climb the ladder one step at a time. Each step adds one idea, and each needs a reason.',
 nodes={
  'a': dict(q='Is it a whole-number count (not an average)?', why='Averaged counts have decimals, so they are not Poisson (forest birds, Class 16).', a=[
    ['Yes', {'next': 'b'}], ['No::it is an average or has decimals', {'end': 'Not a count model: try a Gamma GLM, or a Tweedie if some averages are exactly zero.', 'go': ['gamma', 'tweedie']}]]),
  'b': dict(q='Can a zero appear in your data?', why='Not possible when you only sampled infected fish, or count group size (a group has at least one animal).', a=[
    ['Yes', {'next': 'c'}], ['No::only counts of 1 or more are recorded', {'end': 'Zero-truncated count model.', 'go': ['ztrunc']}]]),
  'c': dict(q='Could you have missed animals that were there?', a=[
    ['Yes', {'end': 'Use a detection model.', 'help': 'detect', 'go': ['nmix', 'distance', 'dsm']}], ['No::or detection is close to perfect', {'next': 'd'}]]),
  'd': dict(q='Fit a Poisson GLM. Is its dispersion ratio close to 1?', why='Dispersion ratio = sum of squared Pearson residuals ÷ residual df. Near 1 means the spread fits a Poisson. A big value can also mean a missing predictor or grouping, so check those first.', a=[
    ['Yes', {'end': 'Poisson GLM. Add an offset if effort differs between samples, and random effects if observations come in groups.', 'go': ['pois', 'lmm']}], ['No::it is well above 1', {'next': 'e'}]]),
  'e': dict(q='Does a negative binomial still give too few zeros?', why='Simulate from the fitted NB and compare zeros, overall and in each group. A negative binomial already expects more zeros than a Poisson.', a=[
    ['No::the NB gets the zeros right', {'end': 'Negative binomial GLM (or GLMM).', 'go': ['nb', 'lmm']}], ['Yes::still too few zeros', {'end': 'Zero-inflated or hurdle model.', 'help': 'zihurdle', 'go': ['zi', 'hurdle']}]])})

DEC['zihurdle'] = dict(n='Zero-inflated or hurdle?', src=['T19'],
 intro='Both models can produce extra zeros. They tell different stories, so choose by the biology, not just by AIC.',
 nodes={
  'a': dict(q='Could some zeros be animals that were there but you missed?', why='That is a "sampling zero": a detection problem, not zero inflation.', a=[
    ['Yes, they may be hiding', {'end': 'A detection model tells "missed" apart from "absent".', 'help': 'detect', 'go': ['occ', 'nmix']}], ['No', {'next': 'b'}]]),
  'b': dict(q='Can a zero also happen just by chance where conditions are suitable?', why='Example: moths were flying, but by bad luck none went into the trap.', a=[
    ['Yes: zeros come from an "off" state AND from chance', {'end': 'Zero-inflated model: two sources of zeros.', 'go': ['zi']}],
    ['No: whenever something is there, you always count at least one', {'end': 'Hurdle model: first "any at all?", then "how many?".', 'go': ['hurdle']}]])})

DEC['fixrand'] = dict(n='Fixed or random effect?', src=['T18'],
 intro='Your research question decides, not the number of levels. The number of levels then tells you how well a random effect can be estimated.',
 nodes={
  'a': dict(q='Are these particular levels what your question is about? (restored vs unrestored, three named regions)', why='If you care about these exact levels, make them fixed effects.', a=[
    ['Yes', {'end': 'Fixed effect: put it in the formula like any predictor, e.g. y ~ region.', 'go': ['lm', 'gamma']}], ['No', {'next': 'b'}]]),
  'b': dict(q='Do the levels stand in for a bigger set you want to say something about (sites, years, observers, animals)?', a=[
    ['Yes', {'next': 'c'}], ['No, and observations are not grouped by it', {'end': 'You probably do not need it in the model at all.', 'go': ['lm']}]]),
  'c': dict(q='Do you have about 5 or more levels?', why='Practical warning (general knowledge): with fewer levels the model has too little to estimate the between-group variance, and often reports it as zero (a "singular fit").', a=[
    ['Yes', {'next': 'd'}],
    ['No, only 2 to 4', {'end': 'A random effect is still the right idea, but its variance will be shaky. Either keep it and check isSingular(), or use a fixed effect and only make claims about these levels. Say which you chose and why.', 'go': ['lmm', 'lm']}]]),
  'd': dict(q='Does the predictor you care about change within each group (e.g. water depth differs between visits to the same site)?', why='A random slope (an effect that differs between groups) needs that predictor to vary inside each group.', a=[
    ['Yes', {'next': 'e'}], ['No, it only varies between groups', {'end': 'Random intercept: (1 | group). If a predictor never changes within a group, each group cannot have its own slope for it.', 'go': ['lmm', 'gamm']}]]),
  'e': dict(q='Is there enough data within each group to see how the slopes differ?', a=[
    ['Yes', {'end': 'Random intercept and slope: (x | group). Compare it with the random-intercept model. Keep the grouping the design needs, even if AIC prefers dropping it.', 'go': ['lmm', 'gamm']}],
    ['Not really', {'end': 'Stay with a random intercept. Random slopes with too little data give singular fits and unstable estimates.', 'go': ['lmm']}]])})

DEC['condmarg'] = dict(n='Typical group or population average?', src=['T18'],
 intro='With grouped data, a GLMM and a GEE answer different questions.',
 nodes={
  'a': dict(q='What do you want to say?', a=[
    ['What happens within a typical wetland (site, animal)', {'end': 'GLMM: its coefficients describe a typical group (a group whose random effect is average).', 'go': ['lmm']}],
    ['The average across all wetlands in the population', {'end': 'GEE, or average the GLMM predictions over all groups. Setting the random effect to zero does not give that average.', 'go': ['gee']}],
    ['A prediction for a sampled wetland', {'end': 'GLMM prediction including that wetland\'s random effect.', 'go': ['lmm']}]])})

DEC['detect'] = dict(n='Do I need a detection model?', src=['T19'],
 intro='Without information on detection, a low count can mean few animals, hard-to-see animals, or both.',
 nodes={
  'a': dict(q='Could the species be at a site but go unnoticed on a survey?', a=[
    ['No, detection is essentially perfect', {'end': 'A standard GLM is fine.', 'go': ['logit', 'pois']}], ['Yes', {'next': 'b'}]]),
  'b': dict(q='What did your survey record that tells you about detection?', a=[
    ['Repeat visits, detected / not detected', {'end': 'Occupancy model (dynamic occupancy across seasons).', 'go': ['occ', 'dynocc']}],
    ['Repeat counts of unmarked animals', {'end': 'N-mixture model, or the multi-season N-mixture model if you counted over several years. Treat huge abundance estimates as a warning sign.', 'go': ['nmix', 'nmixopen']}],
    ['The distance to each animal', {'end': 'Distance sampling. For maps, a density surface model.', 'go': ['distance', 'dsm']}],
    ['Identifiable individuals caught more than once', {'end': 'Capture-recapture. Spatial capture-recapture if you also know where they were caught.', 'go': ['lp', 'cjs', 'scr']}],
    ['None of these', {'end': 'You cannot separate "not there" from "not seen". Say "detected", not "present", and plan repeat visits next time.', 'go': ['logit']}]])})

DEC['smoothlin'] = dict(n='Straight line or smooth curve?', src=['T16'],
 intro='Decide what evidence would justify a curve before you look at the model output.',
 nodes={
  'a': dict(q='Does the ecology suggest a bend (an optimum, a level-off, a peak along a gradient)?', a=[
    ['Yes', {'next': 'b'}], ['No, a straight line (on the link scale) is believable', {'end': 'Keep the GLM. A transformed predictor such as log(area) may already handle the curve.', 'go': ['lm', 'gamma']}]]),
  'b': dict(q='Do you have enough data spread across the whole range of that predictor?', why='56 patches cannot support detailed wiggles. Trust broad patterns more than small local bends.', a=[
    ['Yes', {'end': 'Fit a GAM with a modest k (the maximum wiggliness). Keep the curve only if its edf is clearly above 1 (edf = 1 is a straight line), the shape makes ecological sense, and diagnostics or AIC support it.', 'go': ['gam', 'gamm']}],
    ['Not really', {'end': 'Stay with a straight or simply transformed effect, and say the curve could not be tested.', 'go': ['lm', 'gamma']}]])})

DEC['spreadq'] = dict(n='Mean, quantiles or whole distribution?', src=['T19'],
 intro='Ordinary regression models the average. Your question may be about the spread or the extremes instead.',
 nodes={
  'a': dict(q='Is your question about the average response?', a=[
    ['Yes', {'end': 'An ordinary GLM or GAM.', 'go': ['lm', 'gamma', 'gam']}], ['No, about the spread, limits or extremes', {'next': 'b'}]]),
  'b': dict(q='Do you want specific quantiles (e.g. the top 10%) without choosing a distribution?', a=[
    ['Yes', {'end': 'Quantile regression.', 'go': ['qreg']}], ['No, I want the whole distribution and to simulate from it', {'end': 'Distributional regression (GAMLSS): models the mean, spread and shape together.', 'go': ['gamlss']}]])})

DEC['truncens'] = dict(n='Truncated or censored?', src=['T19'],
 intro='Always write down which units made it into your data and why. A histogram cannot tell these two apart.',
 nodes={
  'a': dict(q='Are some units missing from the data because of their value? (only infected fish, only positive counts)', a=[
    ['Yes', {'end': 'Truncation: the model must account for the fact that only some values could be included.', 'go': ['ztrunc']}], ['No', {'next': 'b'}]]),
  'b': dict(q='Are some values only known as "below" or "above" a limit?', a=[
    ['Yes', {'end': 'Censoring: keep those units and model the chance of being beyond the limit.', 'go': ['cens']}],
    ['No', {'end': 'Neither: an ordinary model for your response type.', 'help': 'start', 'go': []}]])})

DEC['collin'] = dict(n='Correlated predictors?', src=['T15', 'T11', 'T19'],
 intro="Correlated predictors carry the same information, so the model can't tell which one is doing the work. What to do depends on your goal.",
 nodes={
  'a': dict(q='Do two or more predictors move together? Check pair plots, a correlation matrix or the VIF.', why='VIF (variance inflation factor) = 1 / (1 − R²), where R² comes from predicting one predictor from the others. Its standard error grows by √VIF. In the forest-bird data, "year of isolation" and "years since isolation" had correlation −1: the same thing twice. A VIF above about 5 to 10 is a common warning sign (general knowledge).', a=[
    ['No, they are fairly independent', {'end': 'No collinearity problem. Fit the model your response needs.', 'help': 'start', 'go': ['mlr']}],
    ['Yes', {'next': 'b'}]]),
  'b': dict(q='What is the model for?', why='Explaining needs stable coefficients you can interpret. Predicting only needs good predictions for new sites or years.', a=[
    ['Explaining which factors matter', {'next': 'c'}],
    ['Predicting or mapping', {'end': 'Keep all the predictors and shrink them: penalized regression or machine learning, tested on new sites, blocks or years.', 'go': ['penal', 'ml']}]]),
  'c': dict(q='Do the correlated predictors measure the same underlying thing?', a=[
    ['Yes, like several temperature variables', {'end': 'Keep the one that matches your question, or combine them into one axis. Your course: dropping a variable because of collinearity is an ecological choice, not a statistical one, so decide before you look at the results.', 'go': ['mlr', 'pcareg']}],
    ['No, different causes that happen to vary together', {'end': "The data can't separate them. Report their combined effect, or change the design so they vary separately. Ridge regression keeps both but shrinks them.", 'go': ['mlr', 'penal']}]])})

TRAPS = [
 dict(n='Collinearity', t='many', sym='Coefficients flip sign or get huge standard errors when you add or drop one predictor.', why="Correlated predictors carry the same information, so the model can't tell which one is doing the work. LASSO may pick a different winner from a slightly different sample.", spot='Pair plots and a correlation matrix while exploring; performance::check_collinearity(); ask whether two variables measure the same thing.', fix=['mlr', 'pcareg', 'penal'], src=['T15', 'T11', 'T07', 'T19'], help='collin'),
 dict(n='Imperfect detection', t='det', sym='Zeros at sites where you know the species lives.', why='Every missed animal pulls your estimate down and can make good habitat look worse than it is.', spot='Repeat visits: if a site goes "seen, missed, seen", detection is below 1.', fix=['occ', 'nmix', 'distance', 'dsm'], src=['T19'], help='detect'),
 dict(n='Pseudoreplication', t='re', sym='Tiny p-values from many samples taken at only a few sites.', why='Samples from the same site, ring or pond share everything about that place, so they are not independent.', spot='Count the units the treatment was actually applied to. BioCON had 3 CO₂ rings per level, not 148 plots.', fix=['lmm', 'gamm', 'gee'], src=['T18', 'T14'], help='fixrand'),
 dict(n='Overdispersion', t='od', sym='A Poisson model whose dispersion ratio is far above 1 (the data vary more than Poisson allows).', why='Standard errors come out too small, so effects look more certain than they are.', spot='Sum of squared Pearson residuals ÷ residual df, or DHARMa testDispersion(). Look for a missing predictor or grouping before switching family.', fix=['nb', 'lmm', 'zi'], src=['T16'], help='countfam'),
 dict(n='Spatial autocorrelation', t='sp', sym='Residuals that form patches on a map.', why='Nearby sites share information, so you have fewer independent data points than rows.', spot="A variogram or Moran's I of the residuals (both measure how similar nearby values are); maps of the residuals.", fix=['sglmm', 'gls', 'lgcp', 'dsm'], src=['T19'], help=''),
 dict(n='Too many zeros?', t='zero', sym='More zeros than a negative binomial expects.', why='A zero can mean unsuitable habitat, bad luck, or animals you missed, and each needs a different model. Lots of zeros on its own is not zero inflation.', spot='Simulate from the fitted negative binomial and compare the number of zeros, overall and within each group.', fix=['zi', 'hurdle', 'occ', 'tweedie'], src=['T19'], help='zihurdle'),
 dict(n='Extrapolation', t='nl', sym='Predictions that shoot off outside your data range.', why='Smooth curves are least reliable outside the data. A beaked whale density model used beyond its survey area gave wildly wrong numbers.', spot='Before predicting, check the range of every predictor and look for unusual combinations.', fix=['gam', 'dsm', 'lm'], src=['T16', 'T08'], help='smoothlin'),
 dict(n='Temporal autocorrelation', t='tm', sym='Residuals from one day or year look like the one before.', why='Treating them as independent makes you think you have more information than you do.', spot='The ACF (how much each residual resembles earlier ones) of the normalized residuals.', fix=['gls', 'arima', 'ss', 'gamm'], src=['T19'], help=''),
 dict(n='Wrong support', t='trunc', sym='The model allows values your data could never have: negative abundance, or zeros where zero is impossible.', why='Impossible values bias the coefficients and predictions.', spot='Write down which values the response can take, given how it was collected, and check predictions against that.', fix=['ztrunc', 'gamma', 'pois'], src=['T19', 'T16'], help='truncens'),
 dict(n='Censored values patched by hand', t='cens', sym='"Below detection limit" replaced by 0 or half the limit.', why='The made-up values distort the mean and the spread.', spot='Look for repeated identical values at a limit, or "<" in the raw data.', fix=['cens'], src=['T19'], help='truncens'),
 dict(n='Significant but irrelevant', t='', sym='A tiny p-value for an effect of 1.32 vs 1.34 eggs.', why='With a big enough sample, any difference becomes "significant". Only the size of the effect tells you if it matters ecologically.', spot='Report effect sizes with intervals, and ask whether that size matters biologically.', fix=['lm'], src=['T05'], help=''),
 dict(n='Stepwise selection finds the truth', t='many', sym='step() hands you one tidy final formula.', why='It finds the best model among those it happened to try. In the forest-bird bootstrap, one predictor was picked in 56% of resampled datasets and another in 24%. A single final model hides that wobble.', spot='Rerun the whole selection on bootstrap samples and report how often each term is kept. Also report the starting model and the criterion.', fix=['mlr', 'penal', 'lm'], src=['T15'], help='collin'),
 dict(n='High R² means a good model', t='', sym='R² = 0.77, so the model must be right.', why='R² only measures fit to the data you already have, and it never goes down when you add terms. A useful model can have R² = 0.04 and a poor one 0.98.', spot='Residual plots, AICc, and prediction error on data the model has not seen (cross-validation).', fix=['lm', 'gam'], src=['T15'], help=''),
 dict(n='Blind AIC', t='', sym='Choosing the model with the lowest AIC and stopping there.', why="AIC only ranks the models you gave it: the top one is the best of that set, which could still be useless. The best-fitting model can be the most biased, and AIC can't check zeros, spread or dependence.", spot='Run the diagnostic that checks the feature that made you choose the model (zeros, spread, dependence).', fix=['dsm', 'gam', 'zi'], src=['T15', 'T19', 'T08', 'T16'], help=''),
 dict(n='Leaky validation', t='many', sym='Great cross-validation scores that fall apart on new sites or years.', why='Random row splits put the same site, or the future, into both the training and test data.', spot='Leave out whole groups, map blocks, or later time periods.', fix=['penal', 'ml', 'lmm'], src=['T18', 'T19'], help=''),
 dict(n='Sampling bias in presence-only data', t='pts po', sym='The species seems to love roads, cities and nature reserves.', why='Records show where people look as well as where animals live: what you see = where animals are × where people search.', spot='Map record density against access and effort. Add bias predictors or effort offsets, or thin the records.', fix=['ipp', 'sdm'], src=['T07', 'T19', 'T04'], help=''),
]

SRC['T15'] = ['Class 15', 'Class 15 (18 Nov): model selection and validation']
SRC['T11'] = ['Class 10-11', 'Classes 10-11: Portal Project regression starter (exploratory analysis)']

# ---- 2026-12-09: additions from the course study notes (course website) ----
SRC['SN'] = ['Study notes', 'Ecological Modelling 101 study notes on the course website: a student-made, plain-language summary of the classes']
def _add(k, **f):
    m = M[k]
    for key, v in f.items():
        if key in ('as_', 'gk'): m[key] = m[key] + v
        elif key == 'src': m['src'] = m['src'] + [s for s in v if s not in m['src']]
        elif key.startswith('plus_'): m[key[5:]] = m[key[5:]] + v
        else: m[key] = v

_add('sdm',
     as_=['The species could actually reach the calibration area. BAM rule: it needs the right Biotic setting (food, competitors), the right Abiotic setting (climate, soil) and Movement access. Perfect habitat on an island it never reached stays empty.'],
     plus_br=' A calibration area that is too small cuts the niche short (niche truncation). Pseudo-absences and background points are not real absences, just a comparison set.',
     plus_chk=' Say what the map shows in words: "these areas are environmentally similar to where the species was recorded, given these variables". It does not prove presence or show causes. Ensembles average several methods but do not remove bias in the data.',
     src=['SN'])
_add('dsm',
     as_=['Coordinates in projected units (km or m), not raw longitude and latitude, so one unit of distance means the same everywhere'],
     plus_chk=' If detection depends on something you only know for seen groups (like group size), first correct each sighting for its own detection probability and model abundance.est instead of count.',
     fun='Pantropical spotted dolphins in the Gulf of Mexico: 8,334 km of survey, only 47 sightings (groups of 15 to 650 animals), and an estimate of about 28,000 dolphins. Preparing the data (cutting effort into segments, matching sightings, building grids) often takes longer than the modelling: sometimes months. And a beaked whale model used beyond its survey area gave wildly wrong numbers (Bouchet et al. 2019).',
     src=['SN'])
_add('gam',
     plus_br=' A separate curve per group, s(x, by = group), needs plenty of data per group: with 7 to 15 bird patches per grazing level, all five curves shrank to straight lines.',
     plus_code='\n# 2D surface, different units (depth x temperature):\nte(depth, temp)\n# one curve per group (needs lots of data per group):\ns(log_area, by = grazing)',
     src=['SN'])
_add('nb', plus_chk=' In a class simulation the Poisson dispersion ratio was 4.62; switching to a negative binomial dropped the AIC from 1814 to 1316.', src=['SN'])
_add('gamma', plus_chk=' For the birds, the straight-line model predicted negative abundance at 4 of 500 candidate sites; the Gamma GLM predicted 3.8 to 65.9 birds, never below zero. Positive is not the same as accurate, though.', src=['SN'])
_add('lmm',
     plus_chk=' If a predictor varies both between and within groups (a deeper wetland vs a deeper visit), split it: the group average plus the deviation from it, so each part gets its own effect.',
     plus_code='\n# split a predictor into between- and within-group parts:\nd$depth_grp <- ave(d$water_depth, d$wetland)\nd$depth_within <- d$water_depth - d$depth_grp\nglmer(present ~ depth_grp + depth_within + (1 | wetland), family = binomial, data = d)',
     src=['SN'])
_add('ancova',
     plus_use=' Class example (study notes): fish from 4 museums, weight against length. weight ~ length + museum gives parallel lines (same body shape); weight ~ length * museum gives each museum its own slope, a hint of different species.',
     src=['SN'])

TRAPS += [
 dict(n='Ignoring fitting warnings', t='re', sym='"Singular fit" or "failed to converge" messages that get scrolled past.',
      why='A singular fit means a variance was estimated at about zero, or a correlation at ±1: the random-effect structure is too rich for the data. A convergence warning means the numbers may not be the real best fit.',
      spot='isSingular() and VarCorr(). For convergence: check how factors are coded, rescale predictors, look for rare combinations, then try another optimiser. Simplify for a stated reason, not until the warning disappears.',
      fix=['lmm', 'gamm'], src=['T18', 'SN'], help='fixrand'),
 dict(n='Longitude and latitude as distances', t='sp', sym='A spatial smooth s(lon, lat) that treats a degree east-west like a degree north-south.',
      why='A degree of longitude shrinks towards the poles, so distances in degrees are distorted. Smooths and correlation ranges then mean different things in different places.',
      spot='Project the coordinates to km or m before modelling (sf::st_transform), as in the dolphin DSM.',
      fix=['dsm', 'sglmm', 'gam'], src=['T08', 'SN'], help=''),
 dict(n='A pretty map without its uncertainty', t='sp', sym='A smooth, colourful density or suitability map, shown on its own.',
      why='Pixels far from any survey effort are guesses, but they look just as confident as well-sampled ones.',
      spot='Map the CV (standard error ÷ estimate) next to the prediction, and show where the survey effort or records were.',
      fix=['dsm', 'sdm', 'sglmm'], src=['T08', 'T07', 'SN'], help=''),
]

# ---- 2026-12-09: wider trap triggers, so more ticks light a relevant trap ----
_TRIG = {'Imperfect detection': 'det rv bin mark', 'Pseudoreplication': 're rv', 'Overdispersion': 'od count',
         'Temporal autocorrelation': 'tm time gaps step', 'Wrong support': 'trunc pos prop',
         'Censored values patched by hand': 'cens event', 'Spatial autocorrelation': 'sp pts',
         'Leaky validation': 'many re', 'A pretty map without its uncertainty': 'sp po'}
for _t in TRAPS:
    if _t['n'] in _TRIG: _t['t'] = _TRIG[_t['n']]
assert all(n in [t['n'] for t in TRAPS] for n in _TRIG)

# v11: short follow-up note on the count helper's detection step
DEC['countfam']['nodes']['c']['why'] = 'If yes, the next helper asks what your survey recorded (repeat visits, distances or marks).'

# v12: the start card is now a guided set of short questions
DEC['start']['intro'] = DEC['start']['intro'].replace('Answer a question or two about your data, and the helper points you to the right card.', 'Answer a few short questions about your data. You get one card to start with, plus others worth a look.')
assert DEC['start']['intro'].startswith('Answer a few')

# v13: tag what each card really handles (Vincent: 1 response + 2 ticks often showed nothing)
def _h(k, *tags):
    for t in tags:
        if t not in M[k]['h']: M[k]['h'].append(t)
_h('tweedie', 're', 'eff')
_add('tweedie', plus_code='\n# with random effects and unequal effort:\nglmmTMB(biomass ~ depth + (1 | site) + offset(log(effort)),\n        family = tweedie, data = d)\n# two-part (hurdle Gamma) with random effects:\nglmmTMB(biomass ~ depth + (1 | site), ziformula = ~ depth,\n        family = ziGamma(link = "log"), data = d)',
     gk=['The glmmTMB code with random effects and the hurdle Gamma'])
_h('zi', 're', 'eff'); _h('hurdle', 're', 'eff')
_h('gamlss', 'zero', 're')
_add('gamlss', plus_code='\n# exact zeros plus positive amounts (zero-adjusted Gamma): grams of prey\n# brought to each nest per hour, often exactly 0, repeated visits per nest:\ngamlss(prey_g ~ food_index + random(nest), nu.formula = ~ food_index,\n       family = ZAGA, data = feeding)',
     gk=['The zero-adjusted (ZAGA) and random() line'])
_h('gamm', 'tm')
_h('gam', 'sp', 'eff')
_add('gam', plus_code='\n# smooth over space (coordinates in km, not degrees) and unequal effort:\ngam(count ~ s(x_km, y_km) + offset(log(effort)), family = nb(), data = d)',
     gk=['The spatial smooth and offset line'])
_h('gls', 'spread')
_add('gls', plus_code='\n# spread that differs between sites or grows with a covariate:\ngls(oxygen ~ temp, weights = varIdent(form = ~ 1 | site), data = river)',
     gk=['The varIdent line for changing spread'])
_h('binprop', 'od'); _h('beta', 'zero', 're'); _h('ordinal', 're')
_add('beta', plus_code='\n# exact zeros and plots grouped in sites (zero-inflated beta mixed model):\nglmmTMB(cover ~ grazing + (1 | site), ziformula = ~ grazing,\n        family = beta_family(), data = plots)',
     gk=['The glmmTMB line for exact zeros and random effects'])
_h('surv', 're')
_add('surv', plus_code='\n# nests grouped in sites (a shared "frailty"):\ncoxph(Surv(days, failed) ~ habitat + frailty(site), data = nests)',
     gk=['The frailty line for grouped units'])
_h('nmix', 'od', 'zero')
_add('nmix', plus_code='\n# extra spread or extra zeros in true abundance:\npcount(~ wind ~ forest, data = umf, K = 100, mixture = "NB")   # or "ZIP"',
     gk=['The mixture = "NB" / "ZIP" line'])
_h('mvglm', 'od')
_h('lmm', 'od', 'eff')
_add('lmm', plus_code='\n# counts with extra spread and unequal effort:\nglmmTMB(count ~ treatment + (1 | site) + offset(log(effort)),\n        family = nbinom2, data = d)   # or an observation-level effect (1 | obs_id)',
     gk=['The glmmTMB line for extra spread and effort'])

_h('gamlss', 'od')
for _k in ('gls', 'gamm'):
    if 'time' not in M[_k]['r']: M[_k]['r'].append('time')   # trend models for a series (the guide already sends time series here)

# "Combine" hints (general knowledge): when no card ticks every box, a base card can take a standard add-on
# explained on another card. ADDON[tag] = [card, phrase]; BY_RESP overrides by response; groups list bases and the add-ons they take.
ADDON = {'re': ['lmm', 'random effects'], 'nl': ['gam', 'smooth terms'], 'cyc': ['gam', 'a cyclic smooth'],
         'sp': ['sglmm', 'a spatial smooth or spatial random effect'], 'tm': ['gls', 'an AR1 correlation'],
         'gaps': ['gls', 'a continuous-time correlation'], 'eff': ['pois', 'an offset for effort'],
         'od': ['nb', 'a negative binomial family'], 'many': ['penal', 'shrinkage'], 'step': ['its', 'a before/after term'],
         'spread': ['gamlss', 'a formula for the spread'], 'zero': ['zi', 'a part for the extra zeros'],
         'obs': ['ss', 'an observation model']}
BY_RESP = {'zero': {'pos': ['tweedie', 'a part for the zeros'], 'cont': ['tweedie', 'a part for the zeros'], 'prop': ['beta', 'a zero-inflated part']},
           'od': {'prop': ['binprop', 'a beta-binomial family']}}
ONLY_RESP = {'od': ['count', 'prop', 'comm'], 'zero': ['count', 'pos', 'cont', 'prop', 'comm'], 'spread': ['cont', 'pos', 'time'], 'eff': ['count', 'pos', 'bin', 'comm', 'pts']}
GROUPS = [
    dict(cards=['lm', 'gamma', 'tweedie', 'gam', 'lmm', 'gamm', 'sglmm', 'pois', 'nb', 'zi', 'hurdle', 'ztrunc', 'logit', 'binprop', 'beta', 'ordinal', 'multinom', 'mvglm', 'gls', 'gamlss'],
         add=['re', 'nl', 'cyc', 'sp', 'tm', 'gaps', 'eff', 'od', 'many', 'step', 'spread', 'zero']),
    dict(cards=['nmix', 'occ'], add=['re', 'nl', 'cyc', 'eff']),
    dict(cards=['dynocc', 'distance', 'dsm', 'lp', 'cjs', 'scr'], add=['nl', 'cyc', 'eff']),
    dict(cards=['cens', 'surv'], add=['re', 'nl', 'cyc']),
    dict(cards=['ipp', 'lgcp'], add=['nl', 'cyc', 'eff', 'sp'], over={'sp': ['lgcp', 'a clustering surface'], 'nl': ['gam', 'smooth habitat effects']}),
    dict(cards=['arima', 'its', 'ss'], add=['step', 'nl', 'cyc', 'obs', 'gaps', 'eff', 'od'], over={'gaps': ['ss', 'a state-space model for missing steps']}),
]
COMB = dict(addon=ADDON, byresp=BY_RESP, only=ONLY_RESP, groups=GROUPS)

# v15 (2026-12-10 review): the filter follows the course rule for zeros (try NB first),
# and "repeat visits" is clearly about detection, not repeated measures
_h('nb', 'zero')
_add('nb', plus_use=' It is also the first model to try when you see lots of zeros. An NB already expects many more zeros than a Poisson, so only reach for zero inflation if the NB still predicts too few.')
for _t in TRAPS:
    if _t['n'] == 'Too many zeros?' and 'nb' not in _t['fix']: _t['fix'].insert(0, 'nb')
TAGS['rv'] = 'Repeat visits to check detection'
# the D ~ forest model needs a forest value at every mask point (found while writing the card test)
M['scr']['code'] = M['scr']['code'].replace('mask <- make.mask(traps(ch), buffer = 2000)\n',
    'mask <- make.mask(traps(ch), buffer = 2000)\nmask <- addCovariates(mask, forest_map)   # forest value at each mask point\n')
assert 'addCovariates' in M['scr']['code']
M['scr']['gk'] = M['scr']['gk'] + ['The addCovariates line']
# gbm.step gives up on small or noisy data with its default learning rate (found in the PC test run)
M['ml']['code'] = M['ml']['code'].replace('dismo::gbm.step(data = d, gbm.x = 2:8, gbm.y = 1, family = "bernoulli")',
    'dismo::gbm.step(data = d, gbm.x = 2:8, gbm.y = 1, family = "bernoulli",\n                tree.complexity = 3, learning.rate = 0.005)\n# if it says "restart model with a smaller learning rate", lower learning.rate')
assert 'learning.rate' in M['ml']['code']
M['ml']['gk'] = M['ml']['gk'] + ['The tree.complexity and learning.rate values']

# v16 (2026-12-10): two general-knowledge cards Vincent asked for (not in the lectures)
M['nmixopen'] = C(n='Multi-season N-mixture', a='Open-population N-mixture, Dail-Madsen', r=['count', 'time'], h=['rv', 'det', 'tm', 'od', 'zero'], d=5,
 w='Repeated counts over several seasons, to follow how many animals there are while correcting for the ones you miss.',
 use='The same sites counted a few times within each season, over several seasons or years. You want the trend, or survival and new arrivals (recruitment), not just the number of animals seen.',
 as_=['Closed within a season: no animals arrive or leave between the repeat counts of one season',
      'Between seasons, animals at a site survive (ω, omega) and new ones arrive (γ, gamma)',
      'On each visit, animals are seen independently and all with the same chance (that chance may change with year or weather), and nobody is counted twice'],
 br='Few sites or few seasons make survival and new arrivals hard to tell apart, and estimates can run off to huge numbers. Animals moving between sites break the model. A K (the upper limit for abundance) that is too small cuts the estimates short.',
 chk='Refit with a bigger K: the estimates should not change. Check the fit with a parametric bootstrap (unmarked::parboot). As a sanity check, compare with a closed N-mixture model fitted to each season.',
 pkg='unmarked',
 code='umf <- unmarkedFramePCO(y = counts, siteCovs = sc,\n        yearlySiteCovs = ysc, numPrimary = 6)   # 6 seasons\nfit <- pcountOpen(lambdaformula = ~ forest,  # abundance in season 1\n                  gammaformula = ~ 1,        # new arrivals\n                  omegaformula = ~ 1,        # survival\n                  pformula = ~ year,         # detection may change\n                  data = umf, K = 40)\n# only a trend in abundance: dynamics = "trend"\n# extra spread or extra zeros in abundance: mixture = "NB" or "ZIP"',
 rel=['nmix', 'dynocc', 'ss', 'cjs'],
 fun='Royle published the N-mixture model in 2004; Dail and Madsen made it "open" in 2011, so the same idea can now follow a population through the years.',
 src=[], gk=['This whole card: multi-season N-mixture models are not covered in the lectures'], dec=['detect'])

M['car'] = C(n='CAR model for areas', a='Conditional autoregressive, BYM, Markov random field', r=['count', 'bin', 'cont'], h=['sp', 're', 'eff'], d=4,
 w='For data per area (municipalities, atlas squares): neighbouring areas share a random effect, so they are allowed to be alike.',
 use='Each value belongs to an area with borders, not to a point: hares per municipality, cases per county, presence per atlas square. Neighbouring areas are more alike than your predictors explain.',
 as_=['Who neighbours whom is decided in advance, usually "shares a border"',
      'Leftover variation is similar between neighbours',
      'Areas of different size need an offset for area or effort'],
 br='The neighbour rule treats a tiny and a huge neighbour the same, so very uneven areas can fit badly. Areas with no neighbours (islands) need special care. A patchy predictor can overlap with the spatial effect, so its estimate can change a lot when you add the CAR term (spatial confounding).',
 chk="Moran's I of the residuals (spdep::moran.test) before and after adding the CAR term, and a map of the residuals. Check that every area has at least one neighbour (spdep::card(nb) > 0).",
 pkg='spdep, CARBayes, mgcv',
 code='library(spdep)\nnb <- poly2nb(regions)                 # who shares a border\nglm_fit <- glm(hares ~ forest + offset(log(area_km2)),\n               family = poisson, data = regions)\nmoran.test(residuals(glm_fit), nb2listw(nb))   # leftover pattern?\n# Bayesian CAR (Leroux), with CARBayes:\nCARBayes::S.CARleroux(hares ~ forest + offset(log(area_km2)),\n    family = "poisson", data = regions, W = nb2mat(nb, style = "B"),\n    burnin = 2000, n.sample = 12000)\n# the same idea in mgcv (intrinsic CAR = Markov random field):\nregions$id <- factor(1:nrow(regions)); names(nb) <- levels(regions$id)\ngam(hares ~ forest + s(id, bs = "mrf", xt = list(nb = nb)) +\n      offset(log(area_km2)), family = poisson, data = regions, method = "REML")',
 rel=['sglmm', 'gam', 'lmm', 'pois'],
 fun='The CAR idea comes from Julian Besag (1974). The BYM model (Besag, York and Mollié 1991) became the standard way to map disease risk, and ecologists use the same model for atlas squares and hunting districts.',
 src=[], gk=['This whole card: area-based (CAR) models are only mentioned in passing in the lectures'])

M['nmix']['rel'] = M['nmix']['rel'] + ['nmixopen']
M['dynocc']['rel'] = M['dynocc']['rel'] + ['nmixopen']
M['sglmm']['rel'] = M['sglmm']['rel'] + ['car']
for _t in TRAPS:
    if _t['n'] == 'Spatial autocorrelation' and 'car' not in _t['fix']: _t['fix'].append('car')
    if _t['n'] == 'Imperfect detection' and 'nmixopen' not in _t['fix']: _t['fix'].append('nmixopen')
GROUPS[0]['cards'].append('car')
GROUPS[1]['cards'].append('nmixopen')
