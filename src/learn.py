# Learn deck: lessons on reading data and model output, from beginner to advanced.
# Fields: n title, lvl 1-3, w one line, plain explanation, read steps, ex course example, watch common mistake,
# code, fig figure key, cards related model ids, src class codes, gk general-knowledge parts.
SRC = {}
LVL = {1: 'Level 1 · Reading data', 2: 'Level 2 · Reading a model', 3: 'Level 3 · Checking a model'}

def L(**k):
    k.setdefault('gk', []); k.setdefault('fig', ''); k.setdefault('cards', [])
    return k

LEARN = {}
LEARN['vars'] = L(n='Response, predictor, observation', lvl=1,
 w='The three words every model sentence is made of.',
 plain='The response (or outcome) is what you want to explain: body mass, number of moths, presence. Predictors (also called explanatory variables or covariates) are what might explain it: age, habitat, temperature. One observation is one row of your data. The observational unit is what that row stands for: one plot in one year, one trap on one night. In an R formula the response goes left of ~ and the predictors go right: mass ~ age.',
 read=['Say out loud what one row is: "one site on one night".', 'Name the response and the values it can take (any number, positive, whole counts, 0/1).', 'List the predictors. For each one, does it change between groups only, or also within a group?'],
 ex='Polar-bear body mass (response) and age (predictor): β₀ is the expected mass at age 0, β₁ is how much mass changes with one more year of age, and ε is the variation that age does not explain.',
 watch='A regression shows that two things go together, not that one causes the other. Your lecturer calls it a correlative model, not a causal model.',
 code='fit <- lm(mass ~ age, data = bears)\n# response ~ predictors',
 cards=['lm'], src=['T06', 'T19'])

LEARN['eda'] = L(n='Look before you model', lvl=1,
 w='Exploratory data analysis: the plots and tables you make before any model.',
 plain='Exploratory data analysis (EDA) catches problems while they are still cheap to fix: missing values, typos, odd groups, uneven designs. The course template checks five things before modelling: is the data clean, what does the response look like, how does it relate to each predictor, are groups balanced over time, and do predictors move together.',
 read=['Count rows, groups and missing values. Is missingness concentrated in some years or species?', 'Plot the response on its own (histogram). Are there several bumps or impossible values?', 'Plot the response against each predictor. Straight? Curved? Does the spread grow?', 'Count observations per group and year. Any empty combinations?', 'Check whether two predictors move together (species and body size, year and plot type). If they do, the model will struggle to separate them.'],
 ex='Portal rodents: plotting weight against hindfoot length by species shows a few large species driving the overall line. A mix of species can make a histogram with several bumps.',
 watch="Don't let EDA plots choose the final model. A smooth line drawn on an exploratory plot is not yet a fitted ecological model.",
 code='summary(d)\nhist(d$weight)\nplot(weight ~ hindfoot_length, data = d)\ntable(d$species_id, d$plot_type)',
 cards=['lm', 'gam'], src=['T11', 'T16'])

LEARN['hist'] = L(n='Reading a histogram', lvl=1,
 w='What shape your response has, and why that is only a first hint.',
 plain='A histogram sorts your values into bins and stacks them. Look at four things: which values are possible (negative? only positive? whole numbers?), skew (a long tail on one side), several bumps (often a mix of groups), and pile-ups at 0 or at a limit. These are hints for choosing a response family (the distribution in the model). But the family describes the response after the predictors are accounted for, not the raw histogram.',
 read=['Where does it start and stop? Can it go below zero?', 'Is it symmetric or does it have a long tail?', 'Are there lots of zeros, or many values stuck at a detection limit?', 'Several bumps? Colour by group and look again.'],
 ex='Bird abundance in the forest-bird (Loyn) data had decimals and a long right tail, so it was not a Poisson count. The course fitted a Gamma GLM.',
 watch='"Similar-looking histograms can arise from different sampling processes." Pick the family from how the data were collected, not from the histogram alone.',
 code='hist(d$abundance, breaks = 30)\nmean(d$abundance == 0)   # share of zeros',
 fig='hist', cards=['gamma', 'pois', 'zi'], src=['T16', 'T11'])

LEARN['h0'] = L(n='Null hypothesis and test statistic', lvl=1,
 w='How a significance test is set up, in a nutshell.',
 plain='You start with a research question and a null hypothesis, H0: a simple "nothing going on" version of reality, such as "trees in A and B are the same size" or "my coin is fair". A test statistic is a number computed from the data whose behaviour you know if H0 is true. You collect data, compute it, and ask: how surprising would this be if H0 were true?',
 read=['Write H0 as a sentence about the population, not the sample.', 'Know what the test statistic measures. For example, t is a difference measured in standard errors.', 'Failing to reject H0 can mean no effect, or not enough data to see it.'],
 ex='Throwing 8 heads in a row with a fair coin has a probability of 1/256, about 0.004. Yet in a big class where everyone flips, someone may manage it. Each person gets their own result, but reality is one: the coins are (probably) fair.',
 watch='"Fail to reject" is not "accept". Not finding evidence is not the same as finding evidence that there is nothing.',
 code='t.test(d$biomass, mu = 250)\n# the same test as a linear model:\nsummary(lm(I(biomass - 250) ~ 1, data = d))',
 cards=['lm'], src=['T05', 'T14'])

LEARN['pval'] = L(n='What a p-value is (and isn\'t)', lvl=1,
 w='The probability of data at least this extreme if H0 were true.',
 plain='A p-value is the chance of getting data this extreme or more, if H0 is true. A small p-value means your data would be surprising under H0, so you reject H0. It is NOT the chance that H0 is true, which is what you really want to know. Getting that needs prior beliefs about the hypotheses (a Bayesian approach).',
 read=['p < 0.05: data would be unusual if H0 were true.', 'p > 0.05: the data fit with H0, but that does not prove H0 is true.', 'Always look at the effect size and its interval next to the p-value.'],
 ex='Prosecutor\'s fallacy: "90% of accidents happen within 50 km of home" tells you how likely being near home is, given an accident. It does not tell you how likely an accident is when you are near home: people are just near home most of the time. Lucia de Berk was jailed on a "1 in 342 million" figure that was really about 1 in 50.',
 watch='A p-value of 0.03 for "a new treatment helps" and for "sending positive thoughts to another continent helps" is the same number, but you should want far more evidence for the unlikely claim.',
 code='summary(fit)$coefficients   # last column: Pr(>|t|)',
 fig='pval', cards=['lm'], src=['T05'])

LEARN['errors'] = L(n='Type I and type II errors', lvl=1,
 w='Two ways a yes/no decision can be wrong.',
 plain='A type I error is rejecting H0 when it was true: crying wolf when there was no wolf. A type II error is not rejecting H0 when it was false: missing a wolf that was there. Tests keep type I errors at the level you choose (often 5%). Type II errors depend on how much data you have and how big the effect is.',
 read=['Significance level α = how often you accept making a type I error.', 'Small samples make type II errors likely even for big effects.', 'Big samples can detect any real difference, however tiny.'],
 ex='In conservation, a type II error (deciding a population is fine when it is declining) may be worse than a type I error.',
 watch='Which error is worse is a judgement that depends on the case, not a statistical rule.',
 code='power.t.test(n = 10, delta = 1, sd = 2)   # chance to detect a real effect',
 cards=[], src=['T05'], gk=['The power.t.test code'])

LEARN['effect'] = L(n='Significant vs relevant: effect sizes', lvl=1,
 w='How big the effect is matters more than whether p < 0.05.',
 plain='With enough data, any difference, however tiny, becomes statistically significant. So "is there a difference?" is often a silly question: trees in two areas are never exactly the same size. Ask instead: "how big is the difference, and does that size matter ecologically?" Only the effect size can be interpreted.',
 read=['Read the estimate in real units (grams, eggs, animals per km²).', 'Read its interval: what range of effects is plausible?', 'Ask an ecologist, not a statistician, whether that size matters.'],
 ex='Species A lays 1.32 eggs on average and species B 1.34. Even if that is significant, is it biologically relevant? (Cohen 1994, "The earth is round (p < .05)").',
 watch='Ecological statistics is much more than significance tests. The course moves towards building competing models and asking which one the data support best.',
 code='coef(fit)\nconfint(fit)   # effect sizes with 95% intervals',
 fig='ci', cards=['lm'], src=['T05'])

# ---------- level 2 ----------
LEARN['se'] = L(n='Standard errors and confidence intervals', lvl=2,
 w='How sure you are about an estimate.',
 plain="Every estimate comes with a standard error (SE): roughly how much it would change if you repeated the study. A 95% confidence interval is about the estimate ± 2 × SE. If the interval for a slope does not include 0, the data clearly point to an effect in that direction. If it does include 0, the data can't tell whether the effect is positive, negative or absent.",
 read=['Interval far from 0: a clear effect.', 'Interval crossing 0: unclear, which is not the same as "no effect".', 'Narrow interval: precise; wide: uncertain.', "For GLMs, build the interval on the link scale (the model's internal scale), then convert it back."],
 ex='Lizards: slope 1.2 with SE 0.054, so the plausible range is about 1.2 ± 2 × 0.054 = 1.09 to 1.31 g per unit of length.',
 watch='An interval built directly on the real scale can go below zero for a count or a weight. Build it on the link scale, then convert.',
 code='confint(fit)\nlp <- predict(fit, newdata = nd, type = "link", se.fit = TRUE)\nexp(cbind(lwr = lp$fit - 1.96 * lp$se.fit,\n          upr = lp$fit + 1.96 * lp$se.fit))',
 fig='ci', cards=['lm', 'gamma'], src=['T06', 'T16'])

LEARN['summary'] = L(n='Reading summary(lm)', lvl=2,
 w='A guided tour of the most common output in R.',
 plain='summary(fit) prints the formula, the residuals, a table of coefficients, and some overall numbers. Each coefficient row has: Estimate (the effect), Std. Error (its uncertainty), t value (estimate ÷ SE), and Pr(>|t|), the p-value for "this coefficient is really 0". R² is the share of variation the model explains. The F-test asks whether the model explains anything at all.',
 read=['Residuals: they average 0 by design; their range shows how far off the model can be.', 'Estimate: the intercept is the expected response when every predictor is 0. A slope is the change in the response for one unit more of the predictor.', 'Std. Error and t value: is the estimate large compared with its uncertainty?', 'Pr(>|t|): the p-value for that coefficient.', 'Multiple R²: the share explained. 1 − R² is the share NOT explained.'],
 ex='Lizards (lagartos.txt): peso = 11.72 + 1.2 × comp, residuals from −6.51 to 4.71, R² = 0.84, so 16% of the variation in weight is not explained by length. With one predictor, the overall F-test gives the same answer as the slope test.',
 watch='A big R² does not mean the model is right, and a small p-value does not mean the effect is big. R² never goes down when you add a term, so it rewards complexity. Adjusted R² adds a penalty but still only looks at the data you have. "Residual standard error" estimates σ (the typical scatter); it is not the RMSE.',
 code='fit <- lm(peso ~ comp, data = lagartos)\nsummary(fit)\nsummary(fit)$sigma   # residual standard error',
 cards=['lm'], src=['T06', 'T15'])

LEARN['factors'] = L(n='Factors, reference levels and interactions', lvl=2,
 w='How R turns categories into coefficients.',
 plain='For a categorical predictor (a factor), R takes the first level as the reference. The intercept belongs to that reference level, and every other level gets a coefficient: its difference from the reference. An interaction (a * b) lets the effect of one predictor depend on another, for example a different yearly trend in thinned and control plots.',
 read=['Find the reference level: it has no row of its own.', 'Read each other level as "compared with the reference".', 'With an interaction, the "main effect" of a is its effect when b is at its reference level (or 0).', 'Plot fitted lines for each group. It is easier than reading interaction coefficients.', 'A non-significant difference between two levels does not prove they are equal. To test the whole factor at once, use drop1() or anova(), not the single rows.'],
 ex='Forest growth: the year coefficient is the average yearly change in control plots, the treatment coefficient compares thinned with control at year 0, and the interaction is how much the yearly change differs after thinning. In the Gamma bird model, heavy grazing had 0.40 times the abundance of light grazing (the reference). Class 15 also asks: should grazing be a factor (4 coefficients, no assumption of equal steps) or a 1 to 5 score (1 coefficient, equal steps)? A factor is safer unless there is a scientific reason for the score.',
 watch='Don\'t keep an interaction only because its p-value is small. Explain what different slopes would mean biologically.',
 code='d$treatment <- factor(d$treatment)   # relevel() needs a factor\nlevels(d$treatment)\nd$treatment <- relevel(d$treatment, ref = "control")\nfit <- lm(height_gain ~ year * treatment, data = d)\ndrop1(fit, test = "F")   # tests whole terms, not single contrasts',
 cards=['lm', 'lmm', 'anova2'], src=['T18', 'T16', 'T11', 'T15'])

LEARN['link'] = L(n='Link scale vs response scale', lvl=2,
 w='Why GLM coefficients look strange, and how to translate them.',
 plain='A GLM models a transformed mean: g(mean) = β₀ + β₁x. The function g is the link. With a log link, coefficients add on the log scale, so exp(β) is how many times bigger the mean gets. With a logit link, exp(β) is an odds ratio. The inverse link turns predictions back into real units, and with a log link predictions are always positive.',
 read=['Identity link (no transform): β is a difference in real units.', 'Log link: exp(β) multiplies the expected value (1.16 means 16% more).', 'Logit link: exp(β) multiplies the odds (odds = p / (1 − p)).', 'Use predict(..., type = "response") for real-unit predictions.'],
 ex='Gamma GLM for birds: the log(area) slope was 0.214, so doubling the area multiplies expected abundance by 2^0.214 = 1.16. Wetland amphibians: restored wetlands had about 7.24 times the odds of the species being there.',
 watch='The "exponential family" (Gaussian, Poisson, Gamma, binomial...) is not the same thing as the exponential distribution.',
 code='exp(coef(fit))\npredict(fit, newdata = nd, type = "response")',
 cards=['gamma', 'pois', 'logit', 'lmm'], src=['T06', 'T16', 'T18'])

LEARN['resid'] = L(n='Reading residual plots', lvl=2,
 w='The pictures that tell you whether a model is lying.',
 plain='A residual is observed minus fitted: what the model could not explain. Plot residuals against fitted values. You want a shapeless cloud around 0. A funnel means the spread grows with the mean (try a log transform or a Gamma GLM). A curve means the model misses a bend (try a transformation or a GAM). Also plot residuals against each predictor, and against time or space.',
 read=['Residuals vs fitted: look for curvature, funnels, clusters, isolated points.', 'Residuals vs each predictor: a pattern means that predictor is poorly modelled.', 'Scale-location plot: does the spread change along the fitted values?', "Residuals vs leverage: leverage means unusual predictor values. Points beyond the Cook's distance lines pull hard on the fit.", 'Refit without a flagged point. Do the conclusions change? If so, report both fits.'],
 ex='BioCON: the residuals fanned out and fertilised groups varied more, so a log transformation or a Gamma GLM with log link was worth trying. The largest Cook\'s distance was about 0.08, so no single plot drove the slopes. Forest birds (Class 15): dropping the most influential patch moved the "moderately heavy" grazing effect from −1.59 to −0.18, but the area and heavy-grazing effects held.',
 watch="Plots are prompts, not proofs. They can't tell you whether observations are independent: that comes from the study design. Never delete data just because it weakens a result.",
 code='par(mfrow = c(2, 2))\nplot(fit)\ninf <- which.max(cooks.distance(fit))\ncoef(update(fit, data = d[-inf, ]))   # sensitivity check',
 fig='resid', cards=['lm', 'gamma', 'gam'], src=['T14', 'T15', 'T16', 'T11'])

LEARN['qq'] = L(n='Reading a Q-Q plot', lvl=2,
 w='Do the residuals look like the distribution you assumed?',
 plain='A Q-Q plot puts your sorted residuals against the values a normal distribution would give. If the assumption holds, the points sit near the straight line. Points that curve away at one end mean a long tail (skew). An S-shape means the tails are heavier or lighter than normal.',
 read=['Points on the line: the assumed distribution is reasonable.', 'Upper end bends upwards: a long right tail; consider a log or Gamma.', 'A few points far off at the ends: possible outliers; check them against the field data.'],
 ex='In BioCON the Q-Q plot had a long right tail, one of the reasons to try log(biomass). For mixed models, the course also checks a Q-Q plot of the random effects.',
 watch='For count or 0/1 GLMs, ordinary Q-Q plots of residuals are misleading. Use simulated (DHARMa) residuals instead.',
 code='qqnorm(resid(fit)); qqline(resid(fit))\nqqnorm(ranef(lmm)$plot[, 1])   # random effects',
 fig='qq', cards=['lm', 'lmm'], src=['T14', 'T18'])

# ---------- level 3 ----------
LEARN['glmres'] = L(n='GLM residuals and overdispersion', lvl=3,
 w='Why GLMs have three kinds of residuals, and how to check the spread.',
 plain='Response residuals are in real units. Pearson residuals are divided by the standard deviation the model expects, so they check whether the spread matches the model. Deviance residuals show which observations the model fits badly. For a Poisson model, the dispersion ratio (sum of squared Pearson residuals ÷ residual df) should be near 1.',
 read=['Dispersion ratio near 1: fine. Well above 1: overdispersion (more spread than the model allows).', 'Overdispersion makes standard errors too small, so effects look more certain than they are.', 'Before switching to a negative binomial, look for missing predictors, grouping or extra zeros.'],
 ex='The horseshoe crab challenge (satellite males): start with a Poisson GLM, check whether its spread assumption is believable, and find out why if it is not.',
 watch='A negative binomial is one possible response to overdispersion, not an automatic repair.',
 code='residuals(fit, type = "pearson")\nsum(residuals(fit, type = "pearson")^2) / df.residual(fit)',
 cards=['pois', 'nb', 'gamma'], src=['T16'])

LEARN['dharma'] = L(n='Simulated residuals (DHARMa)', lvl=3,
 w='A residual check that works for counts, 0/1 data and mixed models.',
 plain='DHARMa simulates many datasets from your fitted model. For each observation it asks: what share of the simulated values are below the real one? If the model is right, these scaled residuals are spread evenly between 0 and 1. Built-in tests then check that evenness, the spread, the zeros and outliers.',
 read=['Q-Q plot: points on the diagonal = good.', 'Residuals vs predicted: flat lines near 0.25, 0.5 and 0.75 mean no pattern.', 'Each test gives a p-value; here a small p-value is bad news.', 'Repeat the checks for the groups that matter: a check on all data together can hide a failure in one group.'],
 ex="Binomial GLMM for wetland amphibians: ordinary residual plots don't work for 0/1 data, so the course uses DHARMa tests for evenness, spread and zeros, plus residuals against water depth.",
 watch='Check the feature that made you choose the model. For a zero-inflated model, check the zeros.',
 code='res <- DHARMa::simulateResiduals(fit, n = 500)\nplot(res)\nDHARMa::testDispersion(res)\nDHARMa::testZeroInflation(res)',
 cards=['lmm', 'zi', 'nb'], src=['T18', 'T19'])

LEARN['select'] = L(n='Choosing between models', lvl=3,
 w='p-values, stepwise search, AIC and validation answer different questions.',
 plain='Choosing a model starts before any model is fitted. State the goal (describe, explain or predict), then write a small set of candidate models, each one an ecological idea. Tests ask whether extra terms explain enough extra variation (anova(small, big), drop1()). AIC estimates how much information each model loses. Cross-validation measures how well a model predicts data it has not seen. Stepwise search (step()) finds the best model among those it happened to try, not the true one.',
 read=['First ask: best for what? Explaining, testing and predicting can favour different models.', 'Nested models (one is the other plus extra terms): anova(m_small, m_big) is a partial F-test.', 'Keep both main effects whenever their interaction stays in the model.', 'Report the starting model, the criterion and every candidate, not only the winner.'],
 ex='Forest birds, 56 patches: candidate models for area, grazing, isolation, area + grazing and area × grazing. Adding grazing to area was clearly supported (F = 8.21); the interaction was not (p = 0.11). Repeating the whole stepwise search on bootstrap samples kept log area 100% of the time and grazing 90%, but distance to the nearest patch only 56%.',
 watch='"Selection begins before any model is fitted." Measuring everything and letting selection pick is, in your lecturer\'s words, a recipe for disaster.',
 code='m_area <- lm(abundance ~ log_area, data = birds)\nm_add  <- lm(abundance ~ log_area + grazing, data = birds)\nanova(m_area, m_add)      # nested F-test\ndrop1(m_add, test = "F")   # whole-term tests\nstep(m_global, trace = 0)  # report that you searched',
 cards=['lm', 'mlr', 'penal'], src=['T15'])

LEARN['aic'] = L(n='Comparing models with AIC', lvl=3,
 w='A score for fit with a penalty for complexity; lower is better.',
 plain='AIC = −2 log L + 2K: a reward for fit (the likelihood L) and a penalty for the number of estimated parameters K. Only differences between models fitted to the same response and data mean anything. AICc adds a correction for small samples. Akaike weights, from exp(−ΔAICc / 2), show the relative support for each model within your set. A rough rule: differences under about 2 are ties; over about 10, the worse model has little support.',
 read=['Compare only models with the same response and the same rows.', 'Look at ΔAIC (the difference from the best model), not the raw value.', 'A high weight means the best of your set, which could still be a useless model.', 'When AICs tie, choose by shape, assumptions, diagnostics and biology.', 'For mixed models, compare fixed effects using ML fits, then refit the final model with REML.'],
 ex='Forest birds (Class 15): the additive area + grazing model had AICc weight 0.80, the interaction model 0.20. With plain AIC the interaction would have won (364.2 vs 365.0): AICc charges more for its 4 extra parameters when there are only 56 patches. Deer distance sampling: three detection functions were within 0.6 AIC, so the choice rests on other checks.',
 watch='"A smaller AIC is not, by itself, an ecological conclusion." AIC does not test a hypothesis and does not check that the winning model is any good. It can also rank models differently from adjusted R².',
 code='AIC(m1, m2, m3)\nlibrary(MuMIn); AICc(m1, m2, m3)\nsummary(gam_fit)$dev.expl',
 cards=['distance', 'dsm', 'gam', 'lmm'], src=['T15', 'T16', 'T19', 'T08'], gk=['The "under 2 / over 10" rule of thumb', 'MuMIn for AICc'])

LEARN['smooth'] = L(n='Reading GAM output', lvl=3,
 w='edf, smooth plots and what a wiggle does and doesn\'t mean.',
 plain="A GAM summary has two parts: parametric terms (read them like a GLM) and smooth terms. Each smooth has an edf (effective degrees of freedom): near 1 means roughly a straight line, bigger means more bendy. plot(fit) shows each smooth's effect on the link scale, centred on zero, with a confidence band.",
 read=['edf ≈ 1: basically linear. Higher: curved.', 'The smooth plot is centred on 0 and on the link scale. It is not the predicted abundance.', "Wide bands at the edges mean little data there, so don't over-read the ends.", 'gam.check(): is k (the maximum wiggliness allowed) large enough?'],
 ex='Peat mite NCOR: the smooth of water content used about 3 edf and peaked at intermediate-to-high water, with wide uncertainty in the wettest cores: "a warning against turning the final bend into a precise threshold".',
 watch='A small p-value for a smooth says nothing about the ecological shape of the curve.',
 code='summary(gam_fit)\nplot(gam_fit, shade = TRUE)\ngam.check(gam_fit)',
 cards=['gam', 'gamm', 'dsm'], src=['T16'])

LEARN['mixed'] = L(n='Reading mixed-model output', lvl=3,
 w='Variance components, ICC, and the two kinds of prediction.',
 plain='A mixed-model summary has fixed effects (read them like an lm or GLM) and a Random effects table. That table gives a variance and standard deviation for each grouping factor, plus the leftover (residual) variance. The intraclass correlation, ICC = group variance ÷ (group + residual variance), is the share of variation that comes from differences between groups.',
 read=['Random effects SD: how much groups differ from each other, on the link scale.', 'ICC: how alike two observations from the same group are (0 = not at all, 1 = identical).', 'In a GLMM, the fixed effects and predict(..., re.form = NA) describe a typical group (random effect at zero), not the population average. In an LMM the two are the same.'],
 ex='Forest growth LMM: plot intercept variance 3.06 and residual variance 1.39, so ICC = 3.06 / 4.45 ≈ 0.69. About two thirds of the unexplained variation is differences between plots.',
 watch='A random-effect SD of 0.63 on the logit scale is not an odds ratio. A singular fit means a variance was estimated as (nearly) zero.',
 code='summary(lmm)\nVarCorr(lmm)\nisSingular(lmm)',
 cards=['lmm', 'gamm', 'gee'], src=['T18'])

LEARN['acf'] = L(n='Reading an ACF plot', lvl=3,
 w='Checking whether observations close in time are still alike.',
 plain='The autocorrelation function (ACF) shows how strongly each residual is correlated with the residual 1, 2, 3... time steps earlier (these steps are called lags). Bars inside the dashed lines fit with no correlation. Bars that start high and shrink slowly mean the model left time dependence behind.',
 read=['Lag 0 is always 1: ignore it.', 'Most bars inside the dashed bounds: fine.', 'Slow decay: add an AR(1) structure (each value linked to the one before) or similar.', 'After adding a correlation structure, check the normalized residuals, not the raw data.'],
 ex='River dissolved oxygen: the residuals of a simple linear model were strongly autocorrelated. An AR(1) structure estimated that each day\'s error is correlated 0.72 with the day before (φ = 0.72). After adding it, the ACF of the normalized residuals showed no pattern.',
 watch='Ignoring autocorrelation makes you too confident, and can make one long-lasting event look like many independent results.',
 code='acf(residuals(naive_lm))\nacf(residuals(gls_fit, type = "normalized"))',
 fig='acf', cards=['gls', 'arima', 'gamm'], src=['T19'])

LEARN['valid'] = L(n='Validation, prediction and extrapolation', lvl=3,
 w='Does the model work on data it has not seen?',
 plain='A model can fit its own data well and still predict badly. Cross-validation leaves some data out, fits the model to the rest, and checks the predictions on the part left out. The split must match what you want to predict: new sites, new years or new groups. Predictions outside the range of your data (extrapolation) are guesses about a part of the curve you never saw.',
 read=['Error on your own data always shrinks as you add terms. Only error on held-out data tells you if they really help.', 'Predict new groups? Leave out whole groups.', 'Predict the future? Test on later years, never random rows.', 'Predict new areas? Leave out spatial blocks.', 'Check every predictor\'s range, and unusual combinations, before predicting.'],
 ex="Forest birds (Class 15): RMSE on the model's own data fell from 7.16 (area) to 5.56 (area + grazing) to 5.14 (interaction), as it always does when you add terms. Leave-one-out RMSE was 7.46, 6.19 and 5.98: grazing helps prediction, the interaction barely does. A beaked whale density model used beyond its surveys gave wildly wrong numbers (Bouchet et al. 2019).",
 watch='"Extrapolation: avoid if possible, proceed with extreme care if necessary."',
 code='# leave-one-out RMSE\nerr <- sapply(seq_len(nrow(d)), function(i) {\n  f <- update(fit, data = d[-i, ])\n  d$y[i] - predict(f, newdata = d[i, ])\n})\nsqrt(mean(err^2))\n# predicting new sites? leave whole sites out instead',
 cards=['dsm', 'gam', 'penal', 'ml'], src=['T15', 'T16', 'T18', 'T19', 'T08'])

LEARN['reality'] = L(n='Models are not reality', lvl=3,
 w='The final lesson: every model is a set of assumptions.',
 plain='"Linear regression is always wrong, but is often useful." Models approximate a reality we only see imperfectly. Different analysts with the same data and question can reach different answers, so state your choices, explain them, and show how much your conclusions depend on them. Start from how the data were produced and observed. Add complexity only when the data, design or question need it.',
 read=['Write down the observational unit, the design, and where zeros or limits come from.', 'Give a reason for every part of the model.', 'Report diagnostics, uncertainty and what you would not extrapolate to.'],
 ex='29 teams with one soccer dataset: 69% found an effect, 31% did not (Silberzahn et al. 2018). 24 ecologists modelling acorn counts: no two chose the same predictors. Your class repeated this with the forest-birds group task.',
 watch='"Models should be as complex as necessary, never more than that."',
 code='# the software call is one line;\n# the decisions behind it are the real work',
 cards=['lm'], src=['T05', 'T12', 'T13', 'T19'])

SRC['T12'] = ['Class 12', 'Class 12 (10 Nov): hands-on linear regression']
SRC['T15'] = ['Class 15', 'Class 15 (18 Nov): model selection and validation']
SRC['T13'] = ['Class 13', 'Class 13 (11 Nov): the forest-birds group task (many analysts, one dataset)']

# lessons each model card points to
LEARN_FOR = {
 'lm': ['summary', 'resid', 'qq', 'select'], 'gls': ['acf', 'resid'], 'gamma': ['link', 'resid', 'glmres'], 'tweedie': ['link', 'hist'],
 'qreg': ['se', 'effect'], 'gamlss': ['qq', 'dharma'], 'cens': ['hist'], 'gam': ['smooth', 'aic', 'valid'],
 'lmm': ['mixed', 'dharma', 'factors'], 'gamm': ['mixed', 'smooth', 'acf'], 'gee': ['mixed', 'link'], 'sglmm': ['resid', 'valid'],
 'pois': ['link', 'glmres'], 'nb': ['glmres', 'dharma'], 'zi': ['dharma', 'hist'], 'hurdle': ['dharma', 'hist'], 'ztrunc': ['hist'],
 'nmix': ['aic'], 'distance': ['aic'], 'dsm': ['smooth', 'aic', 'valid'], 'logit': ['link', 'dharma'], 'occ': ['link'],
 'dynocc': ['link'], 'binprop': ['link', 'glmres'], 'beta': ['link'], 'multinom': ['link', 'factors'], 'csr': ['h0'], 'ipp': ['link'],
 'lgcp': ['valid'], 'arima': ['acf', 'valid'], 'its': ['acf', 'effect'], 'ss': ['acf'], 'lp': ['se'], 'cjs': ['aic'], 'scr': ['aic'],
 'hmm': ['valid'], 'ssmove': ['valid'], 'ssf': ['link'], 'sdm': ['valid'], 'penal': ['valid'], 'ml': ['valid'],
}
LEARN_FOR.update({'ttest1': ['h0', 'pval'], 'ttest2': ['pval', 'effect'], 'paired': ['h0'], 'anova1': ['factors', 'resid'],
 'anova2': ['factors', 'resid'], 'ancova': ['factors'], 'rmanova': ['mixed'], 'slr': ['summary', 'resid'], 'mlr': ['summary', 'factors', 'select'],
 'cor': ['effect'], 'chisq': ['h0'], 'ranks': ['pval']})
LEARN_FOR.update({'pcareg': ['vars', 'factors'], 'ordinal': ['link', 'factors'], 'surv': ['hist', 'effect'], 'mvglm': ['glmres', 'dharma']})

# ---- 2026-12-09: lessons from the course study notes (course website) ----
SRC['SN'] = ['Study notes', 'Ecological Modelling 101 study notes on the course website: a student-made, plain-language summary of the classes']
LEARN['tidy'] = L(n='Tidy data', lvl=1,
 w='Rules for a spreadsheet a computer (and a stranger) can read without guessing.',
 plain='A data file is "tidy" when someone who has never seen your project could understand every column. Each row is one thing you measured (one fish, one plot visit) and each column is one variable. Messy data cause more mistakes than fancy maths do.',
 read=['One table with one header row.', 'One thing per cell: write 12 in a column called length_cm, not "12 cm".', 'No empty cells: a blank could mean zero, not measured or forgot. Use one clear code, like NA.', 'Dates as YYYY-MM-DD, which sorts correctly.', 'Colour is not data: if a cell is yellow because the fish was sick, add a column sick = yes/no.', 'Keep the raw file untouched, do calculations in R, and write a data dictionary (what each column means, its units, allowed values).'],
 ex='The rules come from Broman & Woo (2018). In R, dplyr\'s filter(), select(), mutate() and group_by() do most of the cleaning. After joining two tables by an ID, always check: did you lose rows or get duplicates?',
 watch='A Quarto report that re-runs your code makes the work reproducible. Reproducible does not mean correct: it only means others can check it.',
 code='library(dplyr)\nd <- read.csv("fish.csv")\nd |> filter(!is.na(length_cm)) |> group_by(museum) |>\n  summarise(n = n(), mean_w = mean(weight_g))\nnrow(merged) == nrow(d)   # did the join add or lose rows?',
 cards=['lm'], src=['SN', 'T04'])
LEARN['df'] = L(n='Degrees of freedom', lvl=1,
 w='How many independent pieces of information are left to judge the noise.',
 plain='Degrees of freedom (df) are the pieces of information left over to estimate the variability, after some were used up estimating other things. A one-sample t-test has n − 1 df: you first spend one piece of information estimating the mean. A regression with p coefficients has n − p residual df.',
 read=['Few df (small sample): the t distribution has fatter tails, so you need a more extreme result to reject H0.', 'Many df: the t distribution is almost the normal (bell) curve.', 'Every extra coefficient uses up one df. A factor with 5 levels uses 4.', 'In a GAM, edf (effective df) says how much flexibility a smooth used.'],
 ex='BioCON (Class 14): treating every plot as a replicate gives 292 error df for the CO₂ test. But CO₂ was applied to 6 rings, 3 per level, so the honest error df is about 4. Same data, far less information about CO₂.',
 watch='Fix α (your threshold, usually 0.05) before you see the data. Choosing it afterwards lets you get any answer you want.',
 code='t.test(x, mu = 10)          # df = n - 1\nfit <- lm(y ~ x, data = d)\ndf.residual(fit)            # n - number of coefficients',
 cards=['ttest1', 'lm'], src=['T05', 'T14', 'SN'])
LEARN['sim'] = L(n='Simulate to learn', lvl=2,
 w='Make fake data where you know the truth, and see if the model finds it.',
 plain='Choose the true values yourself (an intercept, a slope, the noise σ), generate fake data from them, fit the model and compare. Because you know the truth, you can see things real data never show you. Every worked example on these cards is built this way.',
 read=['With few data points, a real effect can be invisible.', 'With more data, smaller effects become detectable.', 'More noise (a bigger σ) hides patterns.', 'Every new sample gives a slightly different line, even from the same truth.', 'Repeat the whole thing many times to see how often a method is fooled.'],
 ex='In Class 6 you simulated regressions. In Classes 16-17 you simulated bird counts (negative binomial with an effort offset), hatching success (binomial with denominators), seagrass cover (beta) and whale behaviour (multinomial) to check that each model gets the truth back.',
 watch='A method that cannot recover the truth from simulated data will not do better on real data.',
 code='set.seed(1)\nn <- 30; x <- runif(n, 0, 10)\ny <- 2 + 0.5 * x + rnorm(n, sd = 2)   # truth: intercept 2, slope 0.5\ncoef(lm(y ~ x))',
 cards=['lm', 'nb', 'binprop'], src=['T06', 'T16', 'SN'])
LEARN['glmparts'] = L(n='The three parts of a GLM', lvl=2,
 w='Family, linear predictor and link: the recipe behind every glm() call.',
 plain='Every GLM has three parts. (1) The family: what kind of random variation there is around the mean (Gaussian, Poisson, binomial, Gamma...). (2) The linear predictor, η = β₀ + β₁x₁ + ...: the familiar straight-line formula, which can take any value. (3) The link function g, which connects the mean to η: g(mean) = η. A linear model is just a GLM with a Gaussian family and the identity link (no transformation).',
 read=['Choose the family from what the response is and how it was produced, not from the raw histogram.', 'Choose the link to respect the response\'s limits: log keeps counts positive, logit keeps probabilities between 0 and 1.', 'Deviance is the GLM\'s version of the residual sum of squares. Deviance explained = 1 − residual deviance ÷ null deviance, a bit like R².'],
 ex='Forest birds: family Gamma, linear predictor log area + grazing, link log. The Gamma GLM explained 61% of the deviance; the GAM version 65%.',
 watch='glm() with no family gives exactly the same coefficients as lm(). The extra power comes from choosing the family and link.',
 code='fit <- glm(abundance ~ log_area + grazing,  # linear predictor\n    family = Gamma(link = "log"),          # family + link\n    data = birds)\n1 - fit$deviance / fit$null.deviance       # deviance explained',
 cards=['gamma', 'pois', 'logit'], src=['T16', 'SN'])
LEARN['offset'] = L(n='Offsets: fair counts when effort differs', lvl=2,
 w='How to compare counts from a 1 km and a 2 km transect.',
 plain='If one transect is twice as long, you expect about twice as many birds even in identical habitat. An offset tells the model the effort: + offset(log(effort)) in a log-link model. Its coefficient is fixed at 1, so the model becomes a model of the rate (birds per km), and habitat effects are compared fairly.',
 read=['Use log(effort) as the offset when the link is log.', 'The offset gets no estimate in summary(): its slope is fixed at 1.', 'To predict a rate, set effort to 1 in newdata.', 'If you think the count does not grow in proportion to effort, use log(effort) as an ordinary predictor instead.'],
 ex='A density surface model (Class 8) is a GAM with an offset of segment area × detection probability: a segment with more effort, or where animals are easier to see, is expected to have more sightings.',
 watch='Dividing counts by effort and fitting a Poisson to the result breaks the model: the rate is no longer a whole-number count. Keep the counts and use an offset.',
 code='glm(count ~ habitat + offset(log(km)), family = poisson, data = d)\npredict(fit, data.frame(habitat = "forest", km = 1), type = "response")  # birds per km',
 cards=['pois', 'nb', 'dsm'], src=['T16', 'T08', 'SN'], gk=['Using log(effort) as an ordinary predictor', 'The warning about dividing counts by effort'])
LEARN['basis'] = L(n='How a smooth is built', lvl=3,
 w='Basis functions, k and the wiggliness penalty, without the maths.',
 plain='Picture a row of small bumps spread along the x-axis. Each bump gets a weight. Stretch each bump by its weight and add them up: the sum is a smooth curve. k is the maximum number of bumps you allow. A penalty on wiggliness stops the curve from going through every point; its strength is estimated from the data (method = "REML").',
 read=['k is an upper limit, not the final complexity. The edf after the penalty is what was used.', 'A bigger k does not force more wiggles if the penalty works, but too small a k cannot show the real shape.', 'Match the smooth to the predictor: s(x) for a gradient, s(x, bs = "cc") when the ends must join (day of year, direction), s(x, y) for map coordinates, te(x, z) when the two have different units (depth × temperature).', 's(site, bs = "re") is a random effect written as a smooth.'],
 ex='Forest birds: s(log_area, k = 6) used 2.33 edf: a gentle rise that flattens out (diminishing returns). Mites: about 3 edf found a peak at intermediate-to-high water.',
 watch='Fitting a GAM is one line of code. The decisions before that line are the real work.',
 code='gam(abundance ~ s(log_area, k = 6) + grazing,\n    family = Gamma(link = "log"), method = "REML", data = birds)\ngam.check(fit)   # is k big enough?',
 cards=['gam', 'gamm', 'dsm'], src=['T16', 'SN'])
LEARN['pooling'] = L(n='Partial pooling and shrinkage', lvl=3,
 w='Why random effects pull small groups towards the average.',
 plain='There are two extremes. No pooling: fit each group separately (noisy for groups with little data). Complete pooling: ignore the groups (wrong, because groups differ). A random effect sits in between: each group\'s estimate is a compromise between its own data and the overall average. Groups with little or noisy data are pulled more towards the average. This is called shrinkage, and it usually improves predictions.',
 read=['Big, precise groups keep most of their own value.', 'Small or noisy groups are pulled towards the average.', 'The ICC tells you how much groups differ, and so how much pooling there is.', 'A GAM penalty shrinks wiggles in the same spirit.'],
 ex='Forest growth: 36 plots measured for 6 years. A plot with a strange first year is not taken at face value; its intercept is pulled towards the average of all plots.',
 watch='Shrinkage is not a bug. If you need each named group\'s own estimate as your research question, that group should be a fixed effect.',
 code='fit <- lmer(height_gain ~ year * treatment + (1 | plot), data = d)\nranef(fit)$plot     # shrunken plot nudges\ncoef(fit)$plot      # each plot\'s intercept and slopes',
 cards=['lmm', 'gamm'], src=['T18', 'SN'])
LEARN['nested'] = L(n='Nested, crossed and within-group effects', lvl=3,
 w='Writing the random-effect structure your design really has.',
 plain='Nested: each small unit belongs to only one big unit (quadrats inside sites): (1 | site/quadrat). Crossed: units mix (the same observer visits many sites): (1 | site) + (1 | observer). The structure describes how the data were collected; you do not choose it to improve the fit.',
 read=['Draw the design: which unit sits inside which?', '(1 | site/quadrat) is short for (1 | site) + (1 | site:quadrat).', 'A nested level needs repeated measurements inside each unit. With one measurement per quadrat, the quadrat level is the same as the residual, and lmer() will refuse it.', 'If a predictor varies both between and within groups, split it into the group average and the deviation from it. The two parts can mean different things ecologically.', 'Random effects do not remove all dependence: time or space correlation may still remain.'],
 ex='Wetland amphibians: water depth differs between wetlands (some are deeper) and between visits to the same wetland. Splitting depth into a wetland average and a within-wetland part separates "deep wetlands" from "a deeper visit".',
 watch='Keep the random effects the design needs, even if AIC prefers dropping them.',
 code='lmer(y ~ x + (1 | site/quadrat), data = d)          # nested\nlmer(y ~ x + (1 | site) + (1 | observer), data = d) # crossed',
 cards=['lmm', 'gee', 'rmanova'], src=['T18', 'SN'], gk=['The note on needing repeated measurements per nested unit'])

# extra details on existing lessons
LEARN['aic']['read'] = LEARN['aic']['read'] + ['If several models have support, you can average their predictions, weighted by their Akaike weights (model averaging). It reflects doubt about the best model, but it does not fix a biased sample.']
LEARN['valid']['read'] = LEARN['valid']['read'] + ['RMSE punishes big misses heavily; MAE (mean absolute error) is less affected by a few big misses. Both are in the units of the response.']
LEARN['se']['ex'] = LEARN['se']['ex'] + ' Gamma GLM for birds: on the log scale, 2.99 ± 1.96 × 0.15 gives 2.70 to 3.28; back on the bird scale that is 19.8 birds (14.8 to 26.5). The interval is lopsided and can never go below zero.'
for k in ['aic', 'valid', 'se']:
    LEARN[k]['src'] = LEARN[k]['src'] + ['SN']

# lesson order: put new lessons next to their neighbours
_order = ['vars', 'tidy', 'eda', 'hist', 'h0', 'df', 'pval', 'errors', 'effect', 'se', 'summary', 'sim', 'factors',
          'glmparts', 'link', 'offset', 'resid', 'qq', 'glmres', 'dharma', 'select', 'aic', 'basis', 'smooth', 'mixed',
          'pooling', 'nested', 'acf', 'valid', 'reality']
assert sorted(_order) == sorted(LEARN), set(LEARN) ^ set(_order)
LEARN = {k: LEARN[k] for k in _order}
for k, extra in {'pois': ['offset'], 'nb': ['offset'], 'dsm': ['offset', 'basis'], 'gam': ['basis'], 'gamma': ['glmparts'],
                 'logit': ['glmparts'], 'lmm': ['pooling', 'nested'], 'gamm': ['pooling', 'basis'], 'slr': ['sim'],
                 'ttest1': ['df'], 'rmanova': ['nested']}.items():
    LEARN_FOR[k] = LEARN_FOR[k] + extra
LEARN_FOR.update({'nmixopen': ['aic', 'sim'], 'car': ['acf', 'mixed']})
