# Quiz mode: field scenarios. Each has the scenario (q), four card ids (opts), the best card (a),
# feedback for every option (why) and the classes it draws on (src).
QUIZ = []

def Q(**k):
    QUIZ.append(k)

Q(q='You visit 40 ponds three times each at night and record whether you saw great crested newts. You want the share of ponds that have newts.',
  opts=['logit', 'occ', 'nmix', 'pois'], a='occ',
  why={'logit': 'A logistic GLM on "seen at least once" treats every miss as a true absence, so it underestimates occupancy.',
       'occ': 'Yes. Repeat visits with seen / not seen are exactly what an occupancy model needs to tell "absent" from "missed".',
       'nmix': 'N-mixture models need counts of animals, not seen / not seen.',
       'pois': 'You did not count animals, and a count model would still ignore detection.'}, src=['T19'])

Q(q='Three counts of calling frogs at each of 50 ponds within two weeks. You want mean abundance per pond.',
  opts=['occ', 'nmix', 'pois', 'lmm'], a='nmix',
  why={'occ': 'Occupancy uses seen / not seen; you have counts and want abundance.',
       'nmix': 'Yes. Repeated counts of unmarked animals while no animals arrive or leave: N-mixture. Check that assumption, and treat huge estimates as a warning.',
       'pois': 'A Poisson GLM on the counts estimates "frogs you heard", not frogs present.',
       'lmm': 'A pond random effect handles grouping, but not frogs you failed to hear.'}, src=['T19'])

Q(q='Bird abundance in 56 forest patches is the average of several 20-minute counts, so it has decimals (5.3, 1.5) and is right-skewed. Predictor: log patch area.',
  opts=['pois', 'gamma', 'nb', 'lm'], a='gamma',
  why={'pois': 'An average of counts is not a count: it has decimals and is not Poisson.',
       'gamma': 'Yes. Positive, skewed, and the spread grows with the mean: the class used a Gamma GLM with a log link.',
       'nb': 'Negative binomial is also for whole-number counts.',
       'lm': 'Possible as a first look, but it can predict negative abundance and assumes constant spread.'}, src=['T16'])

Q(q='Moths per trap-night. The Poisson dispersion ratio is 6.8, and a negative binomial simulation reproduces the number of zeros well.',
  opts=['pois', 'nb', 'zi', 'gamma'], a='nb',
  why={'pois': 'A ratio of 6.8 means standard errors that are far too small.',
       'nb': 'Yes. The counts are overdispersed, but NB already predicts the zeros, so no zero inflation is needed.',
       'zi': 'Only if NB still predicts too few zeros. Here it does not.',
       'gamma': 'Gamma is for positive continuous values; trap-nights with zero moths would break it.'}, src=['T16', 'T19'])

Q(q='Parasites counted only in fish that turned out to be infected. Does parasite load rise with fish length?',
  opts=['pois', 'ztrunc', 'hurdle', 'zi'], a='ztrunc',
  why={'pois': 'A Poisson expects zeros that can never appear in your data, which biases the slope.',
       'ztrunc': 'Yes. Zeros are impossible by design, so the model must only allow counts of 1 or more.',
       'hurdle': 'A hurdle needs zeros in the data to model "any at all?". You have none.',
       'zi': 'Zero inflation is about too many zeros; you have none.'}, src=['T19'])

Q(q='Cliff sections are either unused by seabirds (zero) or used by a group of several birds. A used section always has at least one bird.',
  opts=['zi', 'hurdle', 'nb', 'occ'], a='hurdle',
  why={'zi': 'Zero inflation assumes zeros can also happen by chance in suitable sections. Here they cannot.',
       'hurdle': 'Yes. One part decides "used at all?", a second part (a count that starts at 1) says how many.',
       'nb': 'NB may fit the spread but mixes the two processes into one.',
       'occ': 'Occupancy is about missed detections; nothing suggests birds are being missed.'}, src=['T19'])

Q(q='At each of 40 sites you check between 3 and 60 nest boxes and record how many are occupied. Does forest age matter?',
  opts=['binprop', 'beta', 'lm', 'logit'], a='binprop',
  why={'binprop': 'Yes. k out of n: glm(cbind(occupied, empty) ~ age, family = binomial) keeps the denominators.',
       'beta': 'Beta regression is for shares with no count behind them. Here you know n.',
       'lm': 'Raw shares ignore n and can be predicted above 100%.',
       'logit': 'Close: it is the same family, but you need the k-out-of-n form, not one 0/1 per site.'}, src=['T16'])

Q(q='You estimate percentage plant cover by eye in each quadrat. There is no count behind the number.',
  opts=['binprop', 'beta', 'lm', 'ordinal'], a='beta',
  why={'binprop': 'There is no number of trials, so there is no binomial denominator.',
       'beta': 'Yes. A continuous share strictly between 0 and 1. Watch out for exact 0s and 1s.',
       'lm': 'It can predict cover below 0 or above 100%.',
       'ordinal': 'Only if you scored classes instead of a percentage.'}, src=['T16'])

Q(q='Plant cover recorded as Braun-Blanquet classes (r, +, 1, 2, 3, 4, 5) in grazed and ungrazed plots.',
  opts=['multinom', 'ordinal', 'lm', 'ranks'], a='ordinal',
  why={'multinom': 'It ignores that the classes are ordered.',
       'ordinal': 'Yes. Ordered classes with unequal steps: an ordinal (cumulative link) model.',
       'lm': 'Scoring the classes 1 to 7 assumes equal steps between them.',
       'ranks': 'A rank test can compare the two groups, but gives no model for covariates.'}, src=[])

Q(q='Days until each nest fails. When the season ends, 40% of nests are still active.',
  opts=['lm', 'surv', 'pois', 'cens'], a='surv',
  why={'lm': 'You would have to drop or invent the active nests: both bias survival downwards.',
       'surv': 'Yes. Time until an event, where some units are still waiting at the end (censored): Kaplan-Meier and a Cox model.',
       'pois': 'Days are not counts of events here.',
       'cens': 'The censoring idea is right; the survival card is the specific tool for time to event.'}, src=['T19'])

Q(q='Pesticide concentrations in streams; 60% of samples are reported as "below 0.2 mg/L".',
  opts=['lm', 'cens', 'ztrunc', 'tweedie'], a='cens',
  why={'lm': 'Only after replacing non-detects with invented values, which distorts mean and spread.',
       'cens': 'Yes. Keep the non-detects as "somewhere below 0.2" in a censored model.',
       'ztrunc': 'Truncated data would be missing those samples entirely. Here they are in the data.',
       'tweedie': 'The non-detects are not true zeros.'}, src=['T19'])

Q(q='Amphibian presence in 42 wetlands, each visited 8 times. You want the effect of restoration within a typical wetland.',
  opts=['logit', 'lmm', 'gee', 'occ'], a='lmm',
  why={'logit': 'Treats 336 visits as independent: pseudoreplication.',
       'lmm': 'Yes. A binomial GLMM with (1 | wetland) gives the effect for a typical wetland.',
       'gee': 'GEE gives the population-averaged effect, a different question.',
       'occ': 'Worth considering if detection is imperfect, but the question here is about grouping.'}, src=['T18'])

Q(q='Same wetlands. A policy maker asks: across the whole region, how much more often are amphibians found in restored wetlands on average?',
  opts=['logit', 'lmm', 'gee', 'gamm'], a='gee',
  why={'logit': 'Right target, but its standard errors ignore the grouping.',
       'lmm': 'GLMM coefficients describe a typical wetland, not the average over all wetlands.',
       'gee': 'Yes. GEE gives the region-wide average effect, with standard errors that account for the grouping.',
       'gamm': 'Nothing here needs a smooth curve.'}, src=['T18'])

Q(q='Three years of daily dissolved oxygen in a river. Residuals from a linear model are strongly correlated from one day to the next.',
  opts=['lm', 'gls', 'arima', 'lmm'], a='gls',
  why={'lm': 'Treats 1,000 correlated days as independent facts, so p-values are too small.',
       'gls': "Yes. Keep the regression on temperature and flow, and let each day's error depend on the day before (AR(1)). Class example: φ = 0.72.",
       'arima': 'Describes how one series moves over time, but is a less direct way to estimate predictor effects.',
       'lmm': 'There is no grouping factor; the dependence is in time.'}, src=['T19'])

Q(q='A dam was removed in month 30. You have monthly fish counts for 30 months before and 30 after, and counts were already rising.',
  opts=['ttest2', 'its', 'arima', 'lm'], a='its',
  why={'ttest2': 'Comparing before and after means confuses the existing trend with the removal effect.',
       'its': 'Yes. Model the trend before, the jump, and the change in slope, with errors that are correlated over time.',
       'arima': 'Describes the series but does not target the intervention.',
       'lm': 'A segmented lm is the right structure, but it ignores autocorrelation.'}, src=['T19'])

Q(q='A 35-year population index with large sampling error and a few missing years.',
  opts=['arima', 'ss', 'lm', 'its'], a='ss',
  why={'arima': 'Needs evenly spaced data and treats counting error as real population change.',
       'ss': 'Yes. A state-space model separates the true population from counting error and copes with missing years.',
       'lm': 'A straight trend through noisy, autocorrelated data overstates certainty.',
       'its': 'There is no intervention date.'}, src=['T19'])

Q(q='All trees in a 1 ha plot are mapped, and you have an elevation map. Does tree density change with elevation?',
  opts=['csr', 'ipp', 'logit', 'pois'], a='ipp',
  why={'csr': 'Complete spatial randomness is the "nothing going on" model you test against, not the answer.',
       'ipp': 'Yes. The tree locations are the response: an inhomogeneous Poisson process with elevation as a predictor.',
       'logit': 'There are no absences to model; you mapped every tree.',
       'pois': 'Counting trees per grid cell is an approximation that loses the exact locations.'}, src=['T19'])

Q(q='Line transects for deer, with the perpendicular distance to every deer seen. You want deer per km².',
  opts=['pois', 'distance', 'nmix', 'dsm'], a='distance',
  why={'pois': 'Counts alone assume every deer in the strip was seen.',
       'distance': 'Yes. The fall-off in detections with distance tells you how many were missed.',
       'nmix': 'N-mixture needs repeated counts, not distances.',
       'dsm': 'Only if you also want a density map along environmental gradients.'}, src=['T19', 'T08'])

Q(q='Ship surveys with distances to every dolphin group. You want a density map of the Gulf with uncertainty.',
  opts=['distance', 'dsm', 'gam', 'sglmm'], a='dsm',
  why={'distance': 'Gives one overall density, not a map.',
       'dsm': 'Yes. First fit a detection function, then a GAM of counts per segment, with area × detection probability as an offset.',
       'gam': 'A GAM on raw counts maps animals seen, not animals present.',
       'sglmm': 'Handles space but not the animals you missed.'}, src=['T08'])

Q(q='Dippers ringed and re-sighted every spring for 6 years. A live bird is not always seen. How many survive each winter?',
  opts=['lp', 'cjs', 'surv', 'logit'], a='cjs',
  why={'lp': 'Lincoln-Petersen estimates abundance in a population where no animals arrive or leave.',
       'cjs': 'Yes. Cormack-Jolly-Seber separates survival from the chance of being seen again.',
       'surv': 'Survival analysis assumes you know when each bird died.',
       'logit': '"Seen next year" confuses dying with being missed.'}, src=['T19'])

Q(q='You want a distribution map for a beetle from 25 climate and remote-sensing layers that are strongly correlated with each other.',
  opts=['mlr', 'penal', 'pcareg', 'gam'], a='penal',
  why={'mlr': 'With many correlated predictors the coefficients become unstable.',
       'penal': 'Yes, for prediction: ridge, LASSO or elastic net, tested with cross-validation on map blocks.',
       'pcareg': 'A good option if you want to explain a few named climate axes, less so for a prediction map.',
       'gam': 'Smooths for 25 correlated layers will overfit.'}, src=['T19', 'T15'])

Q(q='A mite occurs mostly at intermediate water content and is rare in both very dry and very wet cores.',
  opts=['logit', 'gam', 'qreg', 'lm'], a='gam',
  why={'logit': 'A straight line on the logit scale can only go up or down; it misses the peak.',
       'gam': 'Yes. A smooth of water content in a binomial GAM finds the optimum.',
       'qreg': 'Quantile regression is for continuous responses.',
       'lm': '0/1 data need a binomial model.'}, src=['T16'])

Q(q='Does drought lower the maximum mass that chicks reach, even if the average changes little?',
  opts=['lm', 'qreg', 'gamlss', 'gamma'], a='qreg',
  why={'lm': 'Models the mean only.',
       'qreg': 'Yes. Upper quantiles (tau = 0.9) describe the upper limit directly.',
       'gamlss': 'Also possible if you want the whole distribution; quantile regression is more direct here.',
       'gamma': 'Models the mean of a positive response.'}, src=['T19'])

Q(q='The same 20 plots measured before and after a prescribed burn.',
  opts=['ttest2', 'paired', 'anova1', 'chisq'], a='paired',
  why={'ttest2': 'Treats before and after as independent groups, ignoring that each plot appears twice.',
       'paired': 'Yes. Each plot is its own control; only the change matters.',
       'anova1': 'Two groups only, and the same plots in both.',
       'chisq': 'For counts in a table, not continuous measurements.'}, src=['T14'])

Q(q='BioCON: CO₂ was piped into 6 rings (3 per level) and nitrogen was added to plots inside each ring: about 50 plots per ring, roughly 300 in total.',
  opts=['anova2', 'lmm', 'lm', 'ttest2'], a='lmm',
  why={'anova2': 'Treats about 300 plots as replicates for CO₂, which was applied to only 6 rings.',
       'lmm': 'Yes. A split-plot mixed model with (1 | ring/plot) tests each treatment at the scale it was applied.',
       'lm': 'Same pseudoreplication problem as the plain two-way ANOVA.',
       'ttest2': 'Ignores nitrogen and the rings.'}, src=['T14', 'T18'])

Q(q='Chlorophyll measured weekly in 18 ponds follows a seasonal curve, and some ponds are always greener.',
  opts=['gam', 'gamm', 'lmm', 'arima'], a='gamm',
  why={'gam': 'Gets the curve but treats weekly samples from one pond as independent.',
       'gamm': 'Yes. A smooth of week plus a random effect for pond.',
       'lmm': 'Handles ponds but forces a straight line through a seasonal curve.',
       'arima': 'Eighteen short series with shared structure fit a mixed model better.'}, src=['T18', 'T16'])

Q(q='Satellite males around each female horseshoe crab: whole-number counts from a defined unit. Does female width matter?',
  opts=['lm', 'pois', 'gamma', 'logit'], a='pois',
  why={'lm': 'Can predict negative satellites.',
       'pois': 'Yes, as a start: a Poisson GLM. Then check the dispersion ratio.',
       'gamma': 'Gamma cannot handle the zeros.',
       'logit': 'Only if you reduce counts to "any satellites?".'}, src=['T16'])

Q(q='Counts of 30 invertebrate species in grazed and ungrazed plots. Does the community respond, and which species drive it?',
  opts=['mvglm', 'nb', 'chisq', 'multinom'], a='mvglm',
  why={'mvglm': 'Yes. One model for the whole sites × species table, with a test for each species.',
       'nb': 'Fine for one species, but 30 separate tests give more false positives.',
       'chisq': 'Throws away the plot-level replication.',
       'multinom': 'For one categorical response per unit, not a table of counts.'}, src=['T19'])

# ---- 2026-12-09: scenarios from the course study notes ----
Q(q='Birds counted on transects between 1 and 3 km long, in forest and farmland. Does habitat change how many birds there are?',
  opts=['pois', 'lm', 'binprop', 'gamma'], a='pois',
  why={'pois': 'Yes. A count GLM with + offset(log(km)) models birds per km, so long and short transects are compared fairly. Check the dispersion ratio next.',
       'lm': 'Ignores that longer transects collect more birds, and can predict negative counts.',
       'binprop': 'There is no "out of n" here: birds per transect is a count, not successes out of trials.',
       'gamma': 'Counts include zeros and are whole numbers; a Gamma model can\'t handle the zeros.'}, src=['T16', 'SN'])
Q(q='Fish from 4 museums, each weighed and measured. Is it one species, or does each museum hold a different one? A different body shape would show as a different weight-length slope.',
  opts=['ancova', 'anova1', 'slr', 'lmm'], a='ancova',
  why={'ancova': 'Yes. Compare weight ~ length, weight ~ length + museum (parallel lines) and weight ~ length * museum (a slope per museum).',
       'anova1': 'Compares mean weight only, so bigger fish in one museum would look like a different species.',
       'slr': 'One line for all fish assumes the answer (one species) instead of testing it.',
       'lmm': 'Here the 4 museums are the question itself, so museum is a fixed effect.'}, src=['SN'])
Q(q='Bat calls counted every hour around the clock at 10 sites. Activity peaks at night, and 23:00 should connect smoothly to 00:00.',
  opts=['gamm', 'pois', 'arima', 'multinom'], a='gamm',
  why={'gamm': 'Yes. A cyclic smooth s(hour, bs = "cc") makes the ends join, and s(site, bs = "re") handles the 10 sites.',
       'pois': 'A straight line in hour cannot make a night peak, and it ignores the sites.',
       'arima': 'You want the daily shape across sites, not the dynamics of one long series.',
       'multinom': 'The response is a count, not one of several categories.'}, src=['T16', 'T18', 'SN'])
Q(q='Plant cover in 4 fixed quadrats inside each of 15 sites, measured every year for 5 years. The same 8 observers took turns visiting every site.',
  opts=['lmm', 'gee', 'lm', 'anova2'], a='lmm',
  why={'lmm': 'Yes. Quadrats are nested in sites, and observers cross sites: (1 | site/quadrat) + (1 | observer).',
       'gee': 'GEE handles one level of grouping well, but this design has two nested levels plus crossed observers.',
       'lm': 'Treats 300 measurements as independent: pseudoreplication.',
       'anova2': 'Site × observer as fixed effects uses many coefficients and still ignores the nesting.'}, src=['T18', 'SN'])
Q(q='Dolphin groups seen from a ship, with distances. Rough seas (Beaufort scale) and small groups seem to make sightings harder.',
  opts=['distance', 'nmix', 'occ', 'pois'], a='distance',
  why={'distance': 'Yes. Multiple-covariate distance sampling: ds(distdata, key = "hr", formula = ~ as.factor(beaufort) + size).',
       'nmix': 'N-mixture needs repeated counts at the same places, not distances.',
       'occ': 'Occupancy uses detected / not detected; you have distances and want density.',
       'pois': 'Counts alone ignore the dolphins missed far from the ship and in rough seas.'}, src=['T08', 'SN'])

# v16: general-knowledge cards (not in the lectures)
Q(q='Volunteers counted calling natterjack toads three times each spring at 60 ponds for 8 years. The ponds are slowly getting overgrown, and you want to know whether the toads are declining.',
  opts=['nmixopen', 'pois', 'nmix', 'dynocc'], a='nmixopen',
  why={'nmixopen': 'Yes. Repeat counts within each spring estimate detection, and the multi-season model follows abundance across the years, so "fewer toads" and "harder to hear" are kept apart.',
       'pois': 'A Poisson GLM of counts on year mixes up a real decline with toads that are just harder to hear in overgrown ponds.',
       'nmix': 'A closed N-mixture model covers one season. Fitting it year by year works as a check, but it does not model survival and new arrivals between years.',
       'dynocc': 'Dynamic occupancy needs seen / not seen and estimates sites gained or lost, not how many toads there are.'}, src=[])

Q(q='You have the number of roe deer shot in each of 120 hunting districts, and the forest cover of each district. Neighbouring districts have similar numbers.',
  opts=['car', 'pois', 'lmm', 'csr'], a='car',
  why={'car': 'Yes. One value per area, and neighbours are alike: a CAR model gives neighbouring districts a shared random effect. Add an offset for district area.',
       'pois': 'A Poisson GLM treats 120 districts as independent, so its intervals are too narrow and "significant" effects appear too often.',
       'lmm': 'A random effect per district does not know which districts are neighbours, and with one value per district it only adds extra spread.',
       'csr': 'Point-process models are for point locations, not counts per area.'}, src=[])
