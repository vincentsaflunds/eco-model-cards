# Worked examples: simulated data, one "wrong" and one "right" analysis per card.
# Numbers come from exdata.json, made by the R scripts in src/examples/ (ex1.R, ex2.R, ex3.R).
# Text fields may use {key} placeholders filled from that card's "nums".
EXT = {}

def E(**k):
    return k

EXT['lm'] = E(t='Are South-island lizards heavier?',
 story='Lizards on the South island happen to be longer. Length drives weight; the island itself makes no difference.',
 wcode='t.test(peso ~ island)', rcode='lm(peso ~ comp + island)',
 take='The t-test says South lizards are {w} g heavier ({wp}). Add length to the model and the island effect shrinks to {r} g ({rp}). Same lm(), different question: compare lizards of the same length.')

EXT['gls'] = E(t='Does temperature lower river oxygen?',
 story='200 days of oxygen and temperature. Both drift up and down slowly, but temperature has no effect at all.',
 wcode='lm(oxygen ~ temp)', rcode='gls(oxygen ~ temp, correlation = corAR1(form = ~ t))',
 take='lm treats 200 days as 200 independent facts, so its interval is too narrow. Across 200 simulated rivers, lm called the non-existent effect significant {fpw}% of the time. GLS did so {fpr}% of the time, close to the 5% a test promises.')

EXT['gamma'] = E(t='Birds in small forest patches',
 story='Abundance is always positive, skewed, and rises faster in big patches.',
 wcode='lm(abundance ~ log_area)', rcode='glm(abundance ~ log_area, family = Gamma(link = "log"))',
 take='The straight line predicts {wmin} birds in the smallest patches: negative abundance. The Gamma GLM stays positive and follows the curve. Doubling the patch area multiplies abundance by {ratio}.')

EXT['tweedie'] = E(t='Biomass caught along a depth gradient',
 story='{zeros}% of hauls catch nothing. A Gamma model cannot handle exact zeros, so the zeros get dropped.',
 wcode='glm(biomass ~ depth, family = Gamma, subset = biomass > 0)', rcode='gam(biomass ~ depth, family = tw())',
 take='Dropping the empty hauls answers "how much, when something is caught?", so it overstates the average catch. At 80 m it predicts {at80w} kg, the Tweedie {at80r} kg, and the truth is {at80t} kg.')

EXT['qreg'] = E(t='Does food raise the heaviest chicks?',
 story='Most chicks stay light, but with more food a few grow much heavier.',
 wcode='lm(mass_g ~ food_index)', rcode='rq(mass_g ~ food_index, tau = 0.9)',
 take='The mean rises {bm} g across the food range, but the 90th percentile (the heaviest 10% of chicks) rises {b90} g. If your question is about the upper limit, the mean hides half the story.')

EXT['gamlss'] = E(t='How variable are well-fed chicks?',
 story='Average mass rises with food, and so does the spread between chicks.',
 wcode='lm(mass_g ~ food_index)', rcode='gamlss(mass_g ~ food_index, sigma.formula = ~ food_index)',
 take='lm assumes the same spread everywhere, so at high food {ow}% of chicks fall outside its 95% range. Letting the spread (sigma) change with food brings that to {or}%.')

EXT['cens'] = E(t='Pollutant below the detection limit',
 story='{nd}% of water samples read "below 0.2 mg/L". The real values are lower, but not zero.',
 wcode='conc[non_detect] <- 0.1   # half the limit', rcode='survreg(Surv(conc, detected, type = "left") ~ 1, dist = "lognormal")',
 take='Filling in half the limit gives a typical value of {half} mg/L, and dropping the non-detects gives {drop}. The censored model gives {cm}, close to the truth (0.15), because it treats each non-detect as "somewhere below 0.2".')

EXT['gam'] = E(t='A mite that likes it neither dry nor wet',
 story='Occurrence peaks at intermediate water content, as in your class peat-mite example.',
 wcode='glm(present ~ water, family = binomial)', rcode='gam(present ~ s(water), family = binomial)',
 take='The straight logistic line can only go up or down, so it misses the peak. The GAM finds the hump using about {edf} edf (1 would be a straight line), and its AIC is {daic} lower.')

EXT['lmm'] = E(t='Does restoration change ponds?',
 story='3 restored and 3 control ponds, 20 samples from each. Restoration has no effect; ponds just differ.',
 wcode='lm(y ~ treatment)', rcode='lmer(y ~ treatment + (1 | pond))',
 take='lm counts 120 replicates and finds an effect ({wp}). The mixed model knows there are only 6 ponds: its standard error is {se_r}, not {se_w}. Over 200 simulations, lm gave a false positive {fpw}% of the time, the mixed model {fpr}%.')

EXT['gamm'] = E(t='Nutrients and chlorophyll in 12 ponds',
 story='Each pond follows the same seasonal curve but has its own level. Nutrients (measured once per pond) do nothing.',
 wcode='gam(chl ~ nutrient + s(week))', rcode='gam(chl ~ nutrient + s(week) + s(pond, bs = "re"))',
 take='Ignoring ponds turns 240 rows into fake replicates for a predictor measured once per pond ({wp}). With a random effect for pond: {rp}.')

EXT['gee'] = E(t='Restored wetlands: which odds ratio?',
 story='Amphibian presence in 60 wetlands, 8 visits each. Wetlands differ a lot.',
 wcode='glmer(present ~ restored + (1 | wetland), family = binomial)', rcode='geeglm(present ~ restored, id = wetland, corstr = "exchangeable")',
 wl='Typical wetland', rl='Regional average',
 take='Both are right, for different questions. Within a typical wetland the odds ratio is about {cond} (true {tc}). Averaged over all wetlands it is {marg} (true {tm}). Report the one your question needs.')

EXT['sglmm'] = E(t='Does depth drive fish counts?',
 story='Fish clump in space for reasons you did not measure, and depth happens to follow the same pattern. Depth has no effect.',
 wcode='gam(count ~ depth, family = nb())', rcode='gam(count ~ depth + s(x, y), family = nb())',
 take='The model without space gives depth the credit for the spatial pattern ({wp}). Across 100 simulations it found a false depth effect {fpw}% of the time; with a smooth of location, {fpr}%. Better, but a predictor that copies the spatial pattern stays hard to separate.')

EXT['pois'] = E(t='Satellite males around horseshoe crabs',
 story='Counts of satellite males rise with female width, as in the class horseshoe crab data.',
 wcode='lm(satell ~ width)', rcode='glm(satell ~ width, family = poisson)',
 take='The straight line predicts {wmin} satellites for small females. The Poisson GLM stays positive: each extra cm multiplies the expected count by {rr}.')

EXT['nb'] = E(t='Moths in meadow and forest traps',
 story='Catches are clumped: most nights few, some nights many (dispersion ratio {disp}, where 1 would fit a Poisson). Habitat makes no difference.',
 wcode='glm(moths ~ habitat, family = poisson)', rcode='glm.nb(moths ~ habitat)',
 take='Poisson thinks the counts are far more precise than they are. In 300 simulations it called habitat significant {fpw}% of the time; the negative binomial did so {fpr}% of the time, much closer to the 5% a test promises.')

EXT['zi'] = E(t='Moth traps that were switched off',
 story='Some trap-nights are dead (wrong weather, broken light) and catch nothing. The rest catch an ordinary negative-binomial number.',
 wcode='glmmTMB(moths ~ 1, family = nbinom2)', rcode='glmmTMB(moths ~ 1, ziformula = ~ 1, family = nbinom2)',
 take='{z}% of trap-nights are zeros. A negative binomial alone expects {zw}%, the zero-inflated model {zr}%, with {pi}% extra "switched-off" zeros. AIC drops by {daic}.')

EXT['hurdle'] = E(t='Seabirds on cliff sections',
 story='A section is either unused (zero) or used by a group of several birds.',
 wcode='glm(birds ~ 1, family = poisson)', rcode='glmmTMB(birds ~ 1, ziformula = ~ 1, family = truncated_poisson)',
 take='{z}% of sections are empty, but a Poisson expects only {zw}%. The hurdle model splits "used at all?" ({p0}% zeros) from "how many, if used?", and fits both.')

EXT['ztrunc'] = E(t='Parasites in infected fish only',
 story='Only fish with at least one parasite reach the lab ({nfish} fish). Bigger fish carry more parasites: the true slope is 0.06.',
 wcode='glm(parasites ~ length, family = poisson)', rcode='glmmTMB(parasites ~ length, family = truncated_poisson)',
 take='Ignoring the missing zeros flattens the slope to {w}. The zero-truncated model gets back to {r}.')

EXT['nmix'] = E(t='Frogs counted three times per pond',
 story='Each frog is seen on a visit with probability 0.4. Ponds hold 6 frogs on average.',
 wcode='mean(apply(counts, 1, max))', rcode='pcount(~ 1 ~ 1, data = umf, K = 80)',
 take='Even the best of three counts averages only {naive} frogs. The N-mixture model estimates {est} per pond, with a detection probability of {p}. It works here because no frogs arrive or leave between visits and detection stays the same, exactly as simulated.')

EXT['distance'] = E(t='Deer along transects',
 story='Deer far from the line are easy to miss. The true density is 100 deer per km².',
 wcode='n / (2 * w * L)', rcode='ds(deer, key = "hn", truncation = 0.2)',
 take='Treating the strip out to 200 m on each side of the line as fully searched gives {naive} deer per km². Distance sampling estimates that only {pa}% of deer in the strip are seen, and gives {est}.')

EXT['dsm'] = E(t='Dolphins along a depth gradient',
 story='Observers see about 45% of the dolphins in each segment. Density peaks around 1,200 m.',
 wcode='gam(count ~ s(depth) + offset(log(area)), family = tw())', rcode='dsm(count ~ s(depth), ddf.obj = df_hr, ...)   # offset: area × p',
 take='The shape is the same, but raw counts put the peak at {peak_w} dolphins per km². With detection built into the offset, the DSM gives {peak_r}; the truth is {peak_t}.')

EXT['logit'] = E(t='Presence of a mite along water content',
 story='Presence (1) or absence (0) in soil cores.',
 wcode='lm(present ~ water)', rcode='glm(present ~ water, family = binomial)',
 take='The straight line runs from {wmin} to {wmax}: probabilities below 0 and above 1. The logistic curve stays between 0 and 1.')

EXT['occ'] = E(t='The case of the hiding newts',
 story='100 ponds, 3 torchlit visits each. A visit spots newts in an occupied pond only about a third of the time (35%).',
 wcode='mean(rowSums(y) > 0)', rcode='occu(~ 1 ~ 1, data = umf)',
 take='Newts were seen in {naive}% of ponds. Using the seen-missed-seen pattern, the occupancy model estimates {est}% (truth {truez}%). It puts the chance of spotting newts on one visit at {p}% (truth 35%): estimates from one study wobble around the truth.')

EXT['dynocc'] = E(t='Did ponds really lose their newts?',
 story='Two seasons, 400 ponds, 3 visits each. In truth 10% of occupied ponds lose their newts.',
 wcode='mean(!seen_year2[seen_year1])', rcode='colext(~ 1, ~ 1, ~ 1, ~ 1, data = umf)',
 take='At face value {naive}% of ponds "lost" their newts, but most were newts you simply missed in year 2. The dynamic occupancy model estimates {est}%.')

EXT['binprop'] = E(t='Nest boxes occupied in older forest',
 story='Some sites have 3 boxes, some 60. Occupancy rises steeply with forest age.',
 wcode='lm(occupied / inspected ~ age)', rcode='glm(cbind(occupied, inspected - occupied) ~ age, family = binomial)',
 take='The straight line on raw shares predicts {wmax} (over 100% occupied) in the oldest forest, and gives a 3-box site as much weight as a 60-box site. The binomial GLM keeps the box counts and stays between 0 and 1.')

EXT['beta'] = E(t='Plant cover under grazing',
 story='Cover is a share between 0 and 1 with no count behind it.',
 wcode='lm(cover ~ grazing)', rcode='betareg(cover ~ grazing)   # or glmmTMB(..., family = beta_family())',
 take='The straight line predicts a cover of {wmin} at high grazing, below zero. Beta regression bends towards 0 instead.')

EXT['multinom'] = E(t='Meadow, forest or wetland?',
 story='Each animal uses one of three habitats; choice shifts with temperature.',
 wcode='3 separate glm(..., family = binomial)', rcode='nnet::multinom(habitat ~ temperature)',
 take="Separate logistic models don't know the choices compete: their probabilities add up to anything from {minsum} to {maxsum}. The multinomial model keeps the total at exactly 1.")

EXT['csr'] = E(t='Are the trees clumped?',
 story='{n} mapped trees. Compare their L function (a measure of clumping at each distance) with 99 simulations of complete spatial randomness.',
 wcode='', rcode='plot(envelope(trees, Lest, nsim = 99))',
 take='At short distances the trees sit far above the random range: they are clumped. Next question: does habitat explain it (inhomogeneous process) or not (Cox process)?')

EXT['ipp'] = E(t='Trees thin out downhill',
 story='{n} trees. Their density roughly doubles for every 100 m of elevation.',
 wcode='ppm(trees ~ 1)', rcode='ppm(trees ~ elev)',
 take='A homogeneous model assumes the same density everywhere. The inhomogeneous model finds density multiplies by {ratio} per 100 m (truth about 2.0).')

EXT['lgcp'] = E(t='Clumped trees and a useless covariate',
 story='Trees cluster for reasons you did not measure; elevation has no effect.',
 wcode='ppm(trees ~ elev)', rcode='kppm(trees ~ elev, clusters = "LGCP")',
 take='The Poisson model treats each of {n} trees as independent: standard error {sew}. The Cox process allows for clumping: standard error {ser}, and its interval easily includes zero.')

EXT['arima'] = E(t='Is the population declining?',
 story='40 years of a population index that wanders up and down with no real trend.',
 wcode='lm(log_count ~ year)', rcode='arima(log_count, order = c(1, 0, 0), xreg = year)',
 take='A series that wanders looks like a trend. Over 300 simulations, lm found a significant trend {fpw}% of the time, the AR(1) model {fpr}%. Still above 5%: with only 40 points, wandering and trend are hard to tell apart.')

EXT['its'] = E(t='Did the dam removal work?',
 story='Fish counts were already rising before month 30; the removal then dropped them by 4 (simulated).',
 wcode='t.test(count ~ after)', rcode='gls(count ~ t + after + since, correlation = corAR1(form = ~ t))',
 take='Comparing the before and after means says counts rose by {w}: the trend that was already there wins. The segmented model estimates a change of {r} (95% CI {rlo} to {rhi}); the truth is {truth}.')

EXT['ss'] = E(t='A noisy population index',
 story='Yearly counts with sampling error around a slowly changing true population.',
 wcode='plot(log_counts)   # taken at face value', rcode='StructTS(log_counts, type = "level")   # or MARSS',
 take='The raw counts jump around the truth (typical error {rw}). By separating real population change from counting error, the state-space estimate follows the true population more closely (error {rs}).')

EXT['lp'] = E(t='Newts in a pond',
 story='150 newts; on each of two nights you catch about 30% of them and mark the first catch.',
 wcode='length(unique(newts_seen))', rcode='(M + 1) * (C + 1) / (R + 1) - 1   # Chapman',
 take='You saw {seen} different newts. {M} were marked on night 1, {C} caught on night 2, and {R} of those were marked: the estimate is {ch} (truth 150).')

EXT['cjs'] = E(t='How many dippers survive the winter?',
 story='Marked birds, 6 years. Survival is 0.8, but a live bird is only seen half the time.',
 wcode='mean(seen_next_year)', rcode='mark(pd, model.parameters = list(Phi = list(formula = ~ 1)))',
 take='Only {ret}% of birds are seen the next year, which looks like low survival. The CJS model separates death from missed sightings: survival {phi}%, detection {p}%.')

EXT['penal'] = E(t='Four near-identical predictors',
 story='x1 to x4 correlate at {r}. Only x1 matters (coefficient 1).',
 wcode='lm(y ~ x1 + x2 + x3 + x4)', rcode='cv.glmnet(X, y, alpha = 0)   # ridge',
 take='lm splits the effect between the four in an unstable way, with wide intervals. Ridge pulls them towards a shared value. Neither can tell you that x1 is the cause: the data cannot separate near-copies.')

EXT['pcareg'] = E(t='tmax and tmin in one model',
 story='Daily maximum and minimum temperature correlate at {r} (VIF {vif}). Both warmth measures matter equally.',
 wcode='lm(y ~ scale(tmax) + scale(tmin))', rcode='lm(y ~ PC1)   # PC1 of prcomp(cbind(tmax, tmin), scale. = TRUE)',
 take='With both in the model, each coefficient is uncertain and they trade off against each other. The first PCA axis holds {pc1}% of their variation and gets one stable "warmth" effect.')

EXT['ordinal'] = E(t='Cover classes in grazed plots',
 story='Braun-Blanquet cover classes r to 5, with very unequal steps between classes.',
 wcode='lm(as.numeric(cover) ~ grazing)', rcode='clm(cover ~ grazing)',
 take='{ow}% of grazed plots are in class r. Scoring the classes 1 to 7 and fitting lm predicts {w1}%, and puts {below}% of the probability below the lowest class. The ordinal model predicts {r1}%.')

EXT['surv'] = E(t='How long do nests last?',
 story='Nests were found at different times, so {cens}% were still active when you stopped watching them. True median: 25 days.',
 wcode='median(days[failed == 1])', rcode='survfit(Surv(days, failed) ~ 1)',
 take='Dropping the active nests gives a median of {drop} days; counting them as failed on the day you stopped watching gives {asfail}. Both are far too short, because the longest-lasting nests are the ones most likely to still be active. Kaplan-Meier, which treats them as "lasted at least this long", gives {km} days (95% CI {klo} to {khi}).')

EXT['scr'] = E(t='How many pine martens live here?',
 story='49 hair traps on a 3 × 3 km grid, checked 5 times. Martens roam about 1 km from home, so many animals caught at the edge live outside the grid. True density: 4 per km². The model was fitted by hand here with the same likelihood secr uses.',
 wcode='n_caught / grid_area', rcode='secr.fit(ch, mask = mask, detectfn = "HN")',
 take='{n} martens were caught. Dividing by the 9 km² grid gives {grid} per km², about twice the truth, because the grid "catches" animals from a wider area. The old fix of adding half the distance animals moved gives {adhoc}, but that buffer is a rule of thumb with no honest uncertainty. Spatial capture-recapture estimates where each animal lives and gives {est} per km² (95% CI {lo} to {hi}).')

EXT['mvglm'] = E(t='Does grazing change the beetle community?',
 story='30 beetle species counted in 20 grazed and 20 ungrazed plots, 100 simulated studies of each kind. Plots differ in ways that affect all species at once. The community test here is a permutation test of the same idea as anova(manyglm).',
 wcode='for each species: glm.nb(y ~ grazing)', rcode='anova(manyglm(Y ~ grazing), p.uni = "adjusted")',
 take='When grazing does nothing, 30 separate tests still found at least one "significant" species in {fpw}% of studies; one community test did so in {fpr}%. When 3 species really respond (3 times more common), the community test detects it in {pwr}% of studies. Adjusting the 30 p-values (Holm) helps, but still gave {holm0}% false alarms, because single-species tests with 20 plots per group are a bit too optimistic.')

EXT['nmixopen'] = E(t='Are the natterjack toads declining?',
 story='60 ponds, each counted 3 times every spring for 6 years. The real population is stable, but reeds grow in, so the chance of seeing each toad drops from 0.6 to 0.3. The model was fitted by hand here with the same likelihood pcountOpen uses.',
 wcode='glm(count ~ year, family = poisson)', rcode='pcountOpen(~ 1, ~ 1, ~ 1, ~ year, data = umf)',
 take='Raw counts change by {glm}% from year 1 to 6 (95% CI {glo} to {ghi}%), so a Poisson GLM reports a crash. The multi-season N-mixture model sees that detection fell from {p1} to {p6} and estimates a change of {est}% (95% CI {lo} to {hi}%): no sign of a decline. Fewer toads seen is not the same as fewer toads.')

EXT['car'] = E(t='Do hares like forest?',
 story='Hare counts in 100 municipalities on a grid, in 200 simulated landscapes. Forest cover has no effect at all, but hares and forest are both patchy, so neighbouring municipalities are alike.',
 wcode='glm(hares ~ forest, family = poisson)', rcode='gam(hares ~ forest + s(id, bs = "mrf", xt = list(nb = nb)), family = poisson)',
 take='The Poisson GLM treats 100 municipalities as 100 independent facts and finds a "significant" forest effect in {fpw}% of landscapes. A negative binomial GLM allows extra spread but still does so in {fpnb}%. The CAR model lets neighbours share a random effect and does so in {fpr}%, close to the 5% a test promises.')

