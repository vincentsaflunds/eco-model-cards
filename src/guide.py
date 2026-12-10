# Guided "Not sure? Start here": one first question, then 0 to 4 short follow-ups picked by the first answer.
# Answers are option indexes: for yes/no questions 0 = Yes, 1 = No. 'when' shows a question only if earlier answers match.
# 'ns' (optional) is the answer used for "Not sure" (default 1 = No). Detection questions use 0: when unsure, assume animals can be missed.
# Rules are checked in order; the first whose 'if' matches gives the pick. 'alt' adds an "also consider" card for each Yes
# that the pick doesn't already cover. 'tag' maps an option to a filter chip so the result can filter the deck.
# The routing follows the course decision cards (DEC); the card texts carry their own sources.

YN = lambda y, n: ['Yes::' + y, 'No::' + n]

def Q(k, q, a, why='', tag=None, when=None):
    return dict(k=k, q=q, a=a, why=why, tag=tag or {}, when=when or {})

def R(cond, pick, why, also=()):
    return {'if': cond, 'pick': pick, 'why': why, 'also': [list(x) for x in also]}

GROUP = lambda ex: Q('re', 'Do several values come from the same site, plot or animal?',
                     YN(ex, 'every value comes from its own independent unit'),
                     'Values from the same unit are more alike than values from different units, so they are not independent.',
                     tag={0: 're'})
CURVE = lambda: Q('nl', 'Do you expect a curved effect, like a peak at middle temperatures?',
                  YN('more birds at medium altitude than low or high', 'a straight line (on the link scale) is fine'),
                  tag={0: 'nl'})

B = {}

B['cont'] = dict(resp='cont', qs=[
    GROUP('5 plots measured in each of 10 forests'),
    Q('dep', 'Are values close in time or space likely to be alike?',
      YN('weekly water temperature, or plots 10 m apart', 'samples were far apart or taken at random'),
      tag={0: 'tm'}),
    CURVE(),
    Q('spread', 'Is your question about the extremes, or does the spread change?',
      YN('the heaviest 10% of fish, or variation growing with size', 'the average is what matters'),
      tag={0: 'spread'}),
    Q('many', 'Do you have many predictors that are strongly correlated?',
      YN('20 climate variables that move together', 'a few predictors that measure different things'),
      tag={0: 'many'}),
  ],
  rules=[
    R({'re': 0, 'nl': 0}, 'gamm', 'Grouped values and a curved effect: a GAM with random effects handles both.', [['gam', 'if the groups turn out not to matter'], ['lmm', 'if a straight line is enough']]),
    R({'re': 0, 'dep': 0}, 'lmm', 'Start with a mixed model for the groups, then add a correlation structure for values close in time or space (nlme::lme takes both).', [['gls', 'the correlation part on its own'], ['sglmm', 'if the leftover similarity is spatial']]),
    R({'re': 0}, 'lmm', 'Values from the same unit share a random effect, so you do not pretend they are independent.', [['gee', 'if you only want average effects, not group-level ones'], ['rmanova', 'the classic test version for repeated measures']]),
    R({'dep': 0, 'nl': 0}, 'gamm', 'A GAM can take a correlation structure for leftover similarity in time (mgcv::gamm).', [['gls', 'if a straight line is enough'], ['gam', 'try it first and check the residuals for leftover similarity']]),
    R({'dep': 0}, 'gls', 'A linear model whose errors may be similar for nearby times or places.', [['arima', 'if it is one long series and you want to forecast'], ['sglmm', 'for spatial similarity with grouped data']]),
    R({'nl': 0}, 'gam', 'Smooth curves instead of straight lines, chosen by the data.', [['lm', 'a polynomial term is a simpler option for one gentle bend']]),
    R({'spread': 0}, 'qreg', 'Models the edges of the data, not only the average.', [['gamlss', 'models the mean and the spread together']]),
    R({'many': 0}, 'penal', 'Shrinks coefficients so correlated predictors do not fit noise.', [['pcareg', 'combine the predictors into a few axes first'], ['ml', 'if prediction matters more than explanation']]),
    R({}, 'lm', 'Independent values, a straight-line effect: the linear model is your starting point. Check the residuals afterwards.', [['ttest2', 'the same model as a named test, for two groups'], ['anova1', 'the same model as a named test, for 3+ groups'], ['gam', 'if the residuals show a bend']]),
  ],
  alt={'re': ['lmm', 'for the grouped values'], 'dep': ['gls', 'for values close in time or space'], 'nl': ['gam', 'for the curved effect'],
       'spread': ['qreg', 'for the extremes or changing spread'], 'many': ['penal', 'for the many correlated predictors']})

B['pos'] = dict(resp='pos', qs=[
    Q('zero', 'Are any values exactly zero?', YN('empty hauls, days with no rain', 'every value is above zero'), tag={0: 'zero'}),
    GROUP('several trees weighed in each plot'),
    CURVE(),
    Q('spread', 'Is your question about the extremes, not the average?', YN('the heaviest 10% of fish', 'the average is what matters'), tag={0: 'spread'}),
  ],
  rules=[
    R({'zero': 0}, 'tweedie', 'Exact zeros plus positive amounts: Tweedie, or a two-part model if "is there any?" and "how much?" have different drivers.', [['hurdle', 'the two-part idea, for counts']]),
    R({'spread': 0}, 'qreg', 'Models the edges of the data, not only the average.', [['gamlss', 'models the mean and the spread together']]),
    R({'re': 0, 'nl': 0}, 'gamm', 'A GAM with a Gamma family and random effects for the groups.', [['gamma', 'the simpler model without groups or curves']]),
    R({'re': 0}, 'lmm', 'A Gamma GLMM (glmmTMB, family = Gamma(link = "log")) keeps the skew and the groups.', [['gamma', 'the same model without the groups']]),
    R({'nl': 0}, 'gam', 'A GAM with family = Gamma(link = "log").', [['gamma', 'if a straight line on the log scale is enough']]),
    R({}, 'gamma', 'Positive, right-skewed values whose spread grows with the mean: a Gamma GLM with a log link.', [['lm', 'on log-transformed values, the quick alternative']]),
  ],
  alt={'re': ['lmm', 'for the grouped values'], 'nl': ['gam', 'for the curved effect'], 'spread': ['gamlss', 'for the changing spread']})

B['count'] = dict(resp='count', qs=[
    Q('det', 'Could you have missed animals that were there?', YN('shy birds in dense forest', 'you counted everything, e.g. nests in a fenced plot'),
      'Counting 0 does not mean none were there: they may just be hiding.', tag={0: 'det'}) | {'ns': 0},
    Q('rv', 'Did you count the same sites several times in a short period?', YN('3 visits per site in one breeding season', 'one visit per site'),
      tag={0: 'rv'}, when={'det': 0}),
    Q('yrs', 'Did you repeat this over several seasons or years, and care about the trend?', YN('3 counts every spring for 8 years', 'one season'),
      tag={0: 'tm'}, when={'det': 0, 'rv': 0}),
    Q('dist', 'Did you record how far away each animal was?', YN('distance from the transect line', 'no distances'), when={'det': 0}),
    Q('map', 'Do you want a density map for the whole study area?', YN('a map of whale density over the survey region', 'totals or effects are enough'),
      tag={0: 'sp'}, when={'det': 0, 'dist': 0}),
    Q('zeros', 'How common are zeros?', ['Zeros cannot happen::e.g. group size, only infected fish sampled', 'A normal amount', 'Lots of zeros::e.g. most traps empty'],
      tag={0: 'trunc', 2: 'zero'}, when={'det': 1}),
    Q('od', 'Do a few counts come out much bigger than the rest?', YN('most quadrats 0 to 5, a few over 50', 'counts stay fairly close to their average'),
      'This extra spread (overdispersion) shows as a dispersion ratio well above 1 once you fit a Poisson GLM.', tag={0: 'od'}, when={'det': 1, 'zeros': [1, 2]}),
    GROUP('several transects per forest') | {'when': {'det': 1}},
    Q('sp', 'Are counts at nearby sites likely to be alike?', YN('neighbouring ponds share frogs', 'sites are far apart'), tag={0: 'sp'}, when={'det': 1}),
    Q('area', 'Is each count for a whole area with borders?', YN('hares per municipality, birds per atlas square', 'counts at points or plots with coordinates'), when={'det': 1, 'sp': 0}),
  ],
  rules=[
    R({'det': 0, 'dist': 0, 'map': 0}, 'dsm', 'Distances give the detection curve; a GAM over space turns the corrected counts into a map.', [['distance', 'for a single density estimate without a map']]),
    R({'det': 0, 'dist': 0}, 'distance', 'Distances show how detection drops further from the observer, so you can correct for the animals you missed.', [['dsm', 'if you later want a density map'], ['nmix', 'if you also have repeat visits']]),
    R({'det': 0, 'rv': 0, 'yrs': 0}, 'nmixopen', 'Repeat counts in each season, over several seasons: the model follows abundance, survival and new arrivals, and keeps "fewer animals" apart from "harder to see".', [['nmix', 'one season at a time'], ['dynocc', 'if presence/absence is enough']]),
    R({'det': 0, 'rv': 0}, 'nmix', 'Repeated counts at the same sites let the model separate how many are there from how many you saw.', [['occ', 'if presence/absence is enough'], ['distance', 'if you can add distances next time']]),
    R({'det': 0}, 'pois', 'Missed animals need repeat visits, distances or marks to estimate detection. With one visit and no distances you can only model an index: "animals counted", not "animals present". It is fair only if detection is similar everywhere, so say that, and plan repeat visits or distances next time.', [['nmix', 'add repeat visits next time'], ['distance', 'record distances next time'], ['lp', 'mark animals and count recaptures']]),
    R({'zeros': 0}, 'ztrunc', 'Zeros never enter the data, so the model must not expect them.', [['nb', 'if the counts are also very spread out']]),
    R({'zeros': 2}, 'nb', 'Lots of zeros is not yet zero inflation: a negative binomial often produces them on its own. Fit it, simulate from it and compare the zeros, overall and within each group. Only if it still predicts too few, move to a zero-inflated or hurdle model.', [['zi', 'if the negative binomial still predicts too few zeros'], ['hurdle', 'if "any at all?" and "how many?" have different drivers']]),
    R({'re': 0}, 'lmm', 'A Poisson or negative binomial GLMM. Grouping is often what causes extra spread, so model it first.', [['nb', 'the family to use if spread is still too big'], ['gee', 'if you only want average effects']]),
    R({'sp': 0, 'area': 0}, 'car', 'Areas that share a border share a random effect (CAR), so neighbours are allowed to be alike.', [['sglmm', 'if your data are points with coordinates'], ['gam', 'mgcv fits the same idea as a Markov random field smooth']]),
    R({'sp': 0}, 'sglmm', 'A smooth random surface over the map soaks up the similarity between nearby sites.', [['gam', 'a smooth of x and y, the simpler way'], ['dsm', 'if detection also matters']]),
    R({'od': 0}, 'nb', 'Allows more spread than a Poisson. First check for a missing predictor or grouping.', [['lmm', 'an observation-level random effect also absorbs extra spread'], ['gamlss', 'if the spread itself depends on predictors']]),
    R({}, 'pois', 'The starting model for counts. Add an offset if effort differs, and check the dispersion ratio.', [['nb', 'if the dispersion ratio is well above 1'], ['gam', 'if effects bend']]),
  ],
  alt={'od': ['nb', 'for the extra spread'], 're': ['lmm', 'for the grouped counts'], 'sp': ['sglmm', 'for nearby sites being alike'], 'zeros': ['zi', 'for the many zeros', 2]})

B['bin'] = dict(resp='bin', qs=[
    Q('det', 'Could the species be there but missed?', YN('a frog that only calls on warm nights', 'you would always notice it, e.g. a tree'),
      'A 0 can mean "absent" or "present but not seen".', tag={0: 'det'}) | {'ns': 0},
    Q('rv', 'Did you survey each site more than once?', YN('3 visits per pond in one season', 'one visit per site'), tag={0: 'rv'}, when={'det': 0}),
    Q('yrs', 'Did you survey over several seasons or years, and care about sites gained or lost?', YN('ponds surveyed every spring for 8 years', 'one season'), tag={0: 'tm'}, when={'det': 0, 'rv': 0}),
    Q('po', 'Do you only have records of where it was found, with no surveyed absences?', YN('museum and citizen-science records', 'you have real 1s and 0s'), tag={0: 'po'}, when={'det': 1}),
    GROUP('10 plots in each of 6 forests') | {'when': {'det': 1, 'po': 1}},
    Q('sp', 'Are nearby sites likely to be alike?', YN('neighbouring ponds', 'sites are far apart'), tag={0: 'sp'}, when={'det': 1, 'po': 1}),
    Q('area', 'Is each value for a whole area with borders?', YN('present/absent per atlas square', 'points or plots with coordinates'), when={'det': 1, 'po': 1, 'sp': 0}),
  ],
  rules=[
    R({'det': 0, 'rv': 0, 'yrs': 0}, 'dynocc', 'Occupancy across seasons: sites gained (colonisation) and lost (local extinction), corrected for missed detections.', [['occ', 'one season at a time']]),
    R({'det': 0, 'rv': 0}, 'occ', 'Repeat visits let the model separate "is it there?" from "did I see it?".', [['logit', 'only if detection is close to perfect']]),
    R({'det': 0}, 'logit', 'With one visit per site you cannot separate "absent" from "missed". A logistic GLM still works if you call the result "detected", not "present". To estimate detection, plan repeat visits (or several observers or methods in one visit) next time.', [['occ', 'the model to use once you have repeat visits']]),
    R({'po': 0}, 'sdm', 'Presence-only records: compare them with background points across the area (Maxent or a point process).', [['ipp', 'the point-process view of the same model']]),
    R({'re': 0}, 'lmm', 'A binomial GLMM for 0/1 values that share a site or animal.', [['logit', 'the model without groups'], ['gee', 'if you only want average effects']]),
    R({'sp': 0, 'area': 0}, 'car', 'Squares or regions that share a border share a random effect (CAR), so neighbours are allowed to be alike.', [['sglmm', 'if your data are points with coordinates'], ['sdm', 'if the goal is a prediction map']]),
    R({'sp': 0}, 'sglmm', 'A smooth random surface for nearby sites being alike.', [['gam', 'a smooth of x and y, the simpler way'], ['sdm', 'if the goal is a prediction map']]),
    R({}, 'logit', 'Models the chance of a 1. Check the fit with binned residuals.', [['gam', 'if the effects bend']]),
  ],
  alt={'re': ['lmm', 'for the grouped values'], 'sp': ['sglmm', 'for nearby sites being alike']})

B['prop'] = dict(resp='prop', qs=[
    GROUP('several nests per colony'),
    Q('od', 'Do the shares vary more than chance would give?', YN('some nests all hatch, others none', 'shares are fairly even around the average'), tag={0: 'od'}),
    CURVE(),
  ],
  rules=[
    R({'re': 0}, 'lmm', 'A binomial GLMM with cbind(successes, failures) and a random effect for the shared unit.', [['binprop', 'the model without groups']]),
    R({'od': 0}, 'binprop', 'Keep cbind(successes, failures), but use quasibinomial or a beta-binomial (glmmTMB) for the extra spread.', [['lmm', 'an observation-level random effect also handles extra spread']]),
    R({'nl': 0}, 'gam', 'A binomial GAM with cbind(successes, failures).', [['binprop', 'if a straight line is enough']]),
    R({}, 'binprop', 'Binomial GLM with cbind(successes, failures). Keep the totals; do not turn them into bare percentages.', [['beta', 'only if no totals exist behind the shares']]),
  ],
  alt={'nl': ['gam', 'for the curved effect']})

B['share'] = dict(resp='prop', qs=[
    Q('cls', 'Is it read off as classes rather than an exact percentage?', YN('cover class 0-5%, 5-25%, 25-50%...', 'an exact share, like 37.5%'), tag={}),
    Q('ends', 'Are there exact 0% or 100% values?', YN('bare plots with 0% cover', 'all values are between 0 and 100%'), when={'cls': 1}),
    GROUP('several quadrats per meadow') | {'when': {'cls': 1}},
    CURVE() | {'when': {'cls': 1}},
  ],
  rules=[
    R({'cls': 0}, 'ordinal', 'Cover classes are ordered categories of unequal width, so treat them as ordinal.', [['beta', 'if you can record exact shares']]),
    R({'ends': 0}, 'beta', 'Beta regression cannot take exact 0 or 1: squeeze them slightly inside (0, 1), or use a zero-one inflated beta.', [['binprop', 'if you can recover the counts behind the share']]),
    R({'re': 0}, 'beta', 'Beta regression with random effects: glmmTMB(family = beta_family()).', [['lmm', 'the mixed-model card explains random effects']]),
    R({'nl': 0}, 'gam', 'A GAM with family = betar() for shares between 0 and 1.', [['beta', 'if a straight line is enough']]),
    R({}, 'beta', 'For continuous shares between 0 and 1.', [['binprop', 'if you can recover the counts behind the share']]),
  ],
  alt={'re': ['lmm', 'for the grouped values']})

B['cat'] = dict(resp='cat', qs=[
    Q('ord', 'Do the types have a natural order?', YN('small < medium < large', 'meadow, forest, wetland'), tag={}),
    Q('tab', 'Do you only want to know if two factors are linked, with no other predictors?', YN('habitat × species in a table of counts', 'you want effects of several predictors'), when={'ord': 1}),
  ],
  rules=[
    R({'ord': 0}, 'ordinal', 'Ordered types are ordinal data: keep the order.', [['multinom', 'if the order turns out not to matter']]),
    R({'tab': 0}, 'chisq', 'A test of association in a table. The same question as a Poisson GLM on the cell counts.', [['multinom', 'once you want predictors']]),
    R({}, 'multinom', 'For three or more unordered types.', [['logit', 'if you can merge the types into two']]),
  ], alt={})

B['ord'] = dict(resp='ord', qs=[
    Q('cmp', 'Do you only want to compare groups, with no other predictors?', YN('cover class in grazed vs ungrazed plots', 'several predictors'), tag={}),
    GROUP('several plots per site') | {'when': {'cmp': 1}},
  ],
  rules=[
    R({'cmp': 0}, 'ranks', 'A rank test compares groups without assuming equal steps between classes.', [['ordinal', 'when you want effect sizes or more predictors']]),
    R({'re': 0}, 'ordinal', 'Ordinal regression with random effects (ordinal::clmm).', [['lmm', 'the mixed-model card explains random effects']]),
    R({}, 'ordinal', 'Keeps the order without pretending the steps are the same size.', [['ranks', 'for a quick group comparison']]),
  ], alt={})

B['event'] = dict(resp='event', qs=[
    Q('cens', 'Did some units still have no event when the study ended?', YN('nests still active on the last visit', 'every unit had its event'),
      'Those are "censored": you know they lasted at least that long, so keep them.', tag={0: 'cens'}),
    GROUP('several chicks per nest'),
  ],
  rules=[
    R({'re': 0}, 'surv', 'Survival analysis with a shared random effect (a "frailty", e.g. coxme) for units from the same group.', [['lmm', 'the mixed-model card explains random effects'], ['cens', 'more on censoring']]),
    R({}, 'surv', 'Time-to-event models. Keep the censored units: dropping them makes times look shorter.', [['cens', 'for values cut off at a limit more generally']]),
  ], alt={})

B['pts'] = dict(resp='pts', qs=[
    Q('po', 'Are these opportunistic records (museums, citizen science), not a planned survey?', YN('GBIF records', 'you mapped every tree in a plot'), tag={0: 'po'}),
    Q('cov', 'Do you have maps (habitat, altitude) that could explain where points are denser?', YN('a soil map and an elevation map', 'no covariates'), tag={}, when={'po': 1}),
    Q('clu', 'Are points clumped beyond what those maps explain?', YN('seedlings around parent trees', 'points look independent'), tag={0: 'sp'}, when={'po': 1}),
  ],
  rules=[
    R({'po': 0}, 'sdm', 'Opportunistic records: model them against background points, and think about where people looked.', [['ipp', 'the point-process view of the same model']]),
    R({'clu': 0}, 'lgcp', 'A hidden random surface makes points cluster beyond the covariates.', [['ipp', 'the same model without clustering']]),
    R({'cov': 0}, 'ipp', 'Point density follows your habitat maps.', [['lgcp', 'if points also cluster'], ['csr', 'the baseline to compare against']]),
    R({}, 'csr', 'Test against complete spatial randomness first: it is the baseline for any pattern.', [['ipp', 'once you have maps to explain density']]),
  ], alt={})

B['time'] = dict(resp='time', qs=[
    Q('step', 'Did something happen at a known time that you want to test?', YN('a dam built in 2010, a hunting ban', 'no single event'), tag={0: 'step'}),
    Q('obs', 'Is each value a noisy estimate of the true number?', YN('a yearly survey count with sampling error', 'values are measured precisely'), tag={0: 'obs'}),
    Q('gaps', 'Are there missing years or uneven time steps?', YN('no survey in 2015 and 2016', 'one value every step'), tag={0: 'gaps'}),
    Q('fc', 'Is forecasting the next values the main goal?', YN('next year\'s river flow', 'explaining a trend'), tag={}, when={'step': 1, 'obs': 1}),
  ],
  rules=[
    R({'step': 0}, 'its', 'Tests whether the level or slope changed after the event, allowing for similarity between nearby times.', [['ss', 'if values are noisy estimates']]),
    R({'obs': 0}, 'ss', 'Separates the true population from the noise in your counts. It also copes with missing years.', [['gls', 'a simpler trend model']]),
    R({'fc': 0, 'gaps': 1}, 'arima', 'Each value depends on recent values: the classic forecasting model for evenly spaced series.', [['ss', 'if you later add observation error']]),
    R({'gaps': 0}, 'gls', 'A trend model with correlated errors; corCAR1 handles uneven time steps.', [['ss', 'also copes with missing years']]),
    R({}, 'gls', 'A regression for the trend, with errors that may be similar for nearby times (corAR1).', [['arima', 'if forecasting matters'], ['ss', 'if the values are noisy estimates']]),
  ], alt={'gaps': ['ss', 'copes with missing years']})

B['mark'] = dict(resp='mark', qs=[
    Q('loc', 'Did you record where each animal was caught (trap or camera locations)?', YN('a grid of 40 camera traps', 'only whether it was caught'), tag={}),
    Q('closed', 'Was the population closed during the study (no births, deaths or moves)?', YN('5 trapping nights in one week', 'several years of resighting'), tag={}),
  ],
  rules=[
    R({'loc': 0}, 'scr', 'Where each animal was caught tells you about density, not just abundance. Standard SCR assumes a closed population during the study.', [['lp', 'the non-spatial version'], ['cjs', 'if animals are born, die or move away between sessions']]),
    R({'closed': 0}, 'lp', 'Closed population: estimate its size from how many marked animals you catch again.', [['scr', 'if you add trap locations']]),
    R({}, 'cjs', 'Open population: estimate survival from recaptures, corrected for animals you missed.', [['lp', 'for short, closed sessions']]),
  ], alt={})

B['move'] = dict(resp='move', qs=[
    Q('hab', 'Do you want to know which habitats the animal chooses?', YN('does it prefer forest edges?', 'habitat is not the question'), tag={}),
    Q('noise', 'Are the locations noisy or irregular in time?', YN('Argos fixes with large errors', 'clean GPS fixes every 30 min'), tag={0: 'obs'}, when={'hab': 1}),
  ],
  rules=[
    R({'hab': 0}, 'ssf', 'Compares where the animal went with where it could have gone.', [['hmm', 'if behaviour also changes habitat choice']]),
    R({'noise': 0}, 'ssmove', 'Separates the true path from noisy or irregular locations.', [['hmm', 'once the track is regular']]),
    R({}, 'hmm', 'Finds hidden behaviours, such as travelling and resting, from step lengths and turning angles.', [['ssf', 'for habitat choice']]),
  ], alt={})

B['comm'] = dict(resp='comm', qs=[
    Q('det', 'Could species be missed when they are there?', YN('quiet or rare species', 'every species present is recorded'), tag={0: 'det'}) | {'ns': 0},
  ],
  rules=[
    R({'det': 0}, 'occ', 'Multi-species occupancy: model each species\' presence and detection together.', [['mvglm', 'if detection is close to perfect']]),
    R({}, 'mvglm', 'Model the whole sites × species table at once.', [['occ', 'if species can be missed']]),
  ], alt={})

# order matches the 14 options of DEC['start'] node 'a'
FIRST = ['cont', 'pos', 'count', 'bin', 'prop', 'share', 'cat', 'ord', 'event', 'pts', 'time', 'mark', 'move', 'comm']

# deeper step-by-step decision cards worth offering after each branch
MORE = {'cont': ['smoothlin', 'fixrand', 'spreadq', 'collin'], 'pos': ['spreadq', 'smoothlin'], 'count': ['countfam', 'zihurdle', 'detect', 'fixrand'],
        'bin': ['detect', 'fixrand'], 'prop': ['fixrand', 'condmarg'], 'share': ['smoothlin'], 'event': ['truncens'], 'time': [], 'pts': [], 'mark': [],
        'move': [], 'comm': ['detect'], 'cat': [], 'ord': []}
for k, b in B.items():
    b['more'] = MORE.get(k, [])
