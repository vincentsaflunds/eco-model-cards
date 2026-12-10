options(warn = 1); set.seed(1)
cat("\n=== lm\n"); local({ set.seed(2); res <- tryCatch({ lagartos <- data.frame(comp = runif(40, 5, 15)); lagartos$peso <- 11.72 + 1.2*lagartos$comp + rnorm(40, 0, 2)
bio <- data.frame(nitrogen = factor(rep(c("ambient","enriched"), 20))); bio$biomass <- 200 + 40*(bio$nitrogen=="enriched") + rnorm(40,0,30)
fit <- lm(peso ~ comp, data = lagartos)
summary(fit)   # peso = 11.72 + 1.2 * comp, R² = 0.84
plot(fit)
# a two-sample t-test is the same model:
lm(biomass ~ nitrogen, data = bio)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT lm:", res, "\n") })
cat("\n=== gls\n"); local({ set.seed(2); res <- tryCatch({ library(nlme); river <- data.frame(date = as.Date("2020-01-01") + 0:299, temp = rnorm(300, 15, 3), flow = rlnorm(300, 2, .3))
river$oxygen <- 9 - 0.1*river$temp + as.numeric(arima.sim(list(ar = .7), 300))
fit <- gls(oxygen ~ temp + log(flow) + date,
           correlation = corAR1(form = ~ as.numeric(date)),
           data = river)
acf(residuals(fit, type = "normalized"))
# irregular times: corCAR1(form = ~ time)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT gls:", res, "\n") })
cat("\n=== gamma\n"); local({ set.seed(2); res <- tryCatch({ birds <- data.frame(log_area = rnorm(56, 2, 1.5), grazing = factor(sample(1:5, 56, TRUE)))
birds$abundance <- rgamma(56, shape = 5, rate = 5/exp(2 + .2*birds$log_area))
fit <- glm(abundance ~ log_area + grazing,
           family = Gamma(link = "log"), data = birds)
exp(coef(fit))   # ratios of expected abundance
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT gamma:", res, "\n") })
cat("\n=== tweedie\n"); local({ set.seed(2); res <- tryCatch({ library(mgcv); d <- data.frame(depth = runif(200, 0, 100)); d$biomass <- rTweedie(exp(1 + d$depth/50), p = 1.5, phi = 2)
gam(biomass ~ s(depth), family = tw(), method = "REML", data = d)
# two-part: binomial for (biomass > 0), then Gamma for the positives
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT tweedie:", res, "\n") })
cat("\n=== qreg\n"); local({ set.seed(2); res <- tryCatch({ library(quantreg); birds <- data.frame(food_index = runif(200), drought = factor(sample(c("no","yes"), 200, TRUE))); birds$mass_g <- 20 + 10*birds$food_index + rnorm(200, 0, 1 + 3*birds$food_index)
fit <- rq(mass_g ~ food_index * drought,
          tau = c(0.1, 0.5, 0.9), data = birds)
summary(fit, se = "boot")
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT qreg:", res, "\n") })
cat("\n=== cens\n"); local({ set.seed(2); res <- tryCatch({ water <- data.frame(site = factor(rep(c("A","B","C"), each = 30))); true <- rlnorm(90, log(0.3) + (water$site=="B"), 0.8)
water$detected <- as.numeric(true > 0.2); water$conc <- ifelse(water$detected == 1, true, 0.2)
d <- data.frame(habitat = factor(rep(c("open","forest"), 50))); t0 <- rexp(100, ifelse(d$habitat=="open", 1/20, 1/40)); d$died <- as.numeric(t0 < 60); d$days <- pmin(t0, 60)
library(survival)
# below a detection limit: detected = 0 means "below conc"
survreg(Surv(conc, detected, type = "left") ~ site,
        dist = "lognormal", data = water)
# survival beyond the end of the study (right-censored):
survreg(Surv(days, died) ~ habitat, data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT cens:", res, "\n") })
cat("\n=== gam\n"); local({ set.seed(2); res <- tryCatch({ library(mgcv); birds <- data.frame(log_area = rnorm(80, 2, 1.5), grazing = factor(sample(1:5, 80, TRUE)))
birds$abundance <- rgamma(80, shape = 5, rate = 5/exp(2 + .3*sin(birds$log_area)))
gam(abundance ~ s(log_area, k = 6) + grazing,
    family = Gamma(link = "log"), method = "REML", data = birds)
# cyclic smooth, end of year joins the start:
s(day_of_year, bs = "cc")
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT gam:", res, "\n") })
cat("\n=== lmm\n"); local({ set.seed(2); res <- tryCatch({ library(lme4); d <- expand.grid(year = 1:6, plot = factor(1:36)); d$treatment <- factor(ifelse(as.numeric(d$plot) <= 18, "control", "thinned"))
d$height_gain <- 5 + .5*d$year + rnorm(36)[d$plot] + rnorm(nrow(d))
d$wetland <- factor(rep(1:36, each = 6)); d$restored <- rep(rbinom(36,1,.5), each = 6); d$water_depth <- rnorm(nrow(d))
d$present <- rbinom(nrow(d), 1, plogis(-0.5 + d$restored + 0.3*d$water_depth + rnorm(36)[d$wetland]))
lmer(height_gain ~ year * treatment + (1 | plot), data = d)
glmer(present ~ restored + water_depth + (1 | wetland),
      family = binomial, data = d)
# nested:  (1 | site/quadrat)
# crossed: (1 | site) + (1 | observer)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT lmm:", res, "\n") })
cat("\n=== gamm\n"); local({ set.seed(2); res <- tryCatch({ library(mgcv); ponds <- expand.grid(week = 1:20, pond = factor(1:18)); ponds$nutrient <- rnorm(18)[ponds$pond]
ponds$chlorophyll <- 3 + sin(ponds$week/3) + ponds$nutrient + rnorm(18)[ponds$pond] + rnorm(nrow(ponds), 0, .3); ponds$site <- ponds$pond; ponds$y <- ponds$chlorophyll
d <- data.frame(time = 1:730); d$day_of_year <- (d$time - 1) %% 365 + 1; d$y <- sin(2*pi*d$day_of_year/365) + as.numeric(arima.sim(list(ar=.6), 730))
gam(chlorophyll ~ nutrient + s(week, k = 8) + s(pond, bs = "re"),
    method = "REML", data = ponds)
# a random curve per site:
s(week, site, bs = "fs")
# a seasonal curve that wraps around, plus AR1 errors:
gamm(y ~ s(day_of_year, bs = "cc", k = 20),
     correlation = corAR1(form = ~ time), data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT gamm:", res, "\n") })
cat("\n=== gee\n"); local({ set.seed(2); res <- tryCatch({ library(lme4); d <- expand.grid(year = 1:6, plot = factor(1:36)); d$treatment <- factor(ifelse(as.numeric(d$plot) <= 18, "control", "thinned"))
d$height_gain <- 5 + .5*d$year + rnorm(36)[d$plot] + rnorm(nrow(d))
d$wetland <- factor(rep(1:36, each = 6)); d$restored <- rep(rbinom(36,1,.5), each = 6); d$water_depth <- rnorm(nrow(d))
d$present <- rbinom(nrow(d), 1, plogis(-0.5 + d$restored + 0.3*d$water_depth + rnorm(36)[d$wetland]))
d <- d[order(d$wetland), ]   # geeglm needs each wetland's rows together
geepack::geeglm(present ~ restored + water_depth, id = wetland,
                family = binomial, corstr = "exchangeable",
                data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT gee:", res, "\n") })
cat("\n=== sglmm\n"); local({ set.seed(2); res <- tryCatch({ library(mgcv); d <- data.frame(x = runif(200, 0, 100), y = runif(200, 0, 100), depth = runif(200)); d$count <- rnbinom(200, mu = exp(1 + d$depth + sin(d$x/20)), size = 2)
gam(count ~ s(depth) + s(x, y), family = nb(), data = d)   # simple
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT sglmm:", res, "\n") })
cat("\n=== pois\n"); local({ set.seed(2); res <- tryCatch({ crabs <- data.frame(width = runif(173, 21, 34)); crabs$satell <- rpois(173, exp(-3.3 + .16*crabs$width))
fit <- glm(satell ~ width, family = poisson, data = crabs)
sum(residuals(fit, type = "pearson")^2) / df.residual(fit)
# unequal effort: + offset(log(trap_nights))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT pois:", res, "\n") })
cat("\n=== nb\n"); local({ set.seed(2); res <- tryCatch({ library(glmmTMB); moth <- data.frame(site = factor(rep(1:20, each = 10)), habitat = factor(sample(c("a","b"), 200, TRUE)), temperature = rnorm(200, 15, 3))
moth$moths <- rnbinom(200, mu = exp(1 + .5*(moth$habitat=="b") + .05*(moth$temperature-15) + rnorm(20, 0, .3)[moth$site]), size = 1.5)
surveys <- data.frame(site = moth$site, habitat = moth$habitat, trap_nights = sample(1:10, 200, TRUE)); surveys$count <- rnbinom(200, mu = surveys$trap_nights*exp(0.2), size = 2)
glmmTMB(moths ~ habitat + temperature + (1 | site),
        family = nbinom2, data = moth)
# unequal effort: the offset has a fixed slope of 1
glmmTMB(count ~ habitat + offset(log(trap_nights)) + (1 | site),
        family = nbinom2, data = surveys)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT nb:", res, "\n") })
cat("\n=== zi\n"); local({ set.seed(2); res <- tryCatch({ library(glmmTMB); moth <- data.frame(site = factor(rep(1:20, each = 10)), habitat = factor(sample(c("a","b"), 200, TRUE)), temperature = rnorm(200, 15, 3))
moth$moths <- rnbinom(200, mu = exp(1 + .5*(moth$habitat=="b") + .05*(moth$temperature-15) + rnorm(20, 0, .3)[moth$site]), size = 1.5)
surveys <- data.frame(site = moth$site, habitat = moth$habitat, trap_nights = sample(1:10, 200, TRUE)); surveys$count <- rnbinom(200, mu = surveys$trap_nights*exp(0.2), size = 2)
moth$moths[rbinom(200, 1, .3) == 1] <- 0
zinb <- glmmTMB(moths ~ habitat + temperature + (1 | site),
                ziformula = ~ habitat + temperature,
                family = nbinom2, data = moth)
predict(zinb, type = "zprob")   # extra-zero probability
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT zi:", res, "\n") })
cat("\n=== hurdle\n"); local({ set.seed(2); res <- tryCatch({ library(glmmTMB); moth <- data.frame(site = factor(rep(1:20, each = 10)), habitat = factor(sample(c("a","b"), 200, TRUE)), temperature = rnorm(200, 15, 3))
moth$moths <- rnbinom(200, mu = exp(1 + .5*(moth$habitat=="b") + .05*(moth$temperature-15) + rnorm(20, 0, .3)[moth$site]), size = 1.5)
surveys <- data.frame(site = moth$site, habitat = moth$habitat, trap_nights = sample(1:10, 200, TRUE)); surveys$count <- rnbinom(200, mu = surveys$trap_nights*exp(0.2), size = 2)
moth$moths[rbinom(200, 1, .3) == 1] <- 0
glmmTMB(moths ~ habitat + temperature + (1 | site),
        ziformula = ~ habitat + temperature,
        family = truncated_nbinom2, data = moth)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT hurdle:", res, "\n") })
cat("\n=== ztrunc\n"); local({ set.seed(2); res <- tryCatch({ library(glmmTMB); fish <- data.frame(length_cm = runif(150, 10, 40), habitat = factor(sample(c("lake","river"), 150, TRUE)))
p <- rnbinom(150, mu = exp(.5 + .05*fish$length_cm), size = 2); fish$parasites <- p; fish <- fish[fish$parasites > 0, ]
glmmTMB(parasites ~ length_cm + habitat,
        family = truncated_nbinom2, data = fish)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ztrunc:", res, "\n") })
cat("\n=== logit\n"); local({ set.seed(2); res <- tryCatch({ mites <- data.frame(water_content = runif(70, 100, 800)); mites$present <- rbinom(70, 1, plogis(-2 + .006*mites$water_content))
fit <- glm(present ~ water_content, family = binomial, data = mites)
exp(coef(fit))   # odds ratios
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT logit:", res, "\n") })
cat("\n=== binprop\n"); local({ set.seed(2); res <- tryCatch({ boxes <- data.frame(habitat = factor(sample(c("oak","pine"), 40, TRUE)), inspected = sample(5:20, 40, TRUE)); boxes$occupied <- rbinom(40, boxes$inspected, .4)
glm(cbind(occupied, inspected - occupied) ~ habitat,
    family = binomial, data = boxes)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT binprop:", res, "\n") })
cat("\n=== multinom\n"); local({ set.seed(2); res <- tryCatch({ birds <- data.frame(temperature = rnorm(300, 15, 4), altitude = runif(300, 0, 1500)); birds$parasite_type <- factor(sample(c("none","A","B","C"), 300, TRUE))
nnet::multinom(parasite_type ~ temperature + altitude, data = birds)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT multinom:", res, "\n") })
cat("\n=== csr\n"); local({ set.seed(2); res <- tryCatch({ library(spatstat); trees <- rpoispp(0.05, win = owin(c(0,100), c(0,100)))
plot(envelope(trees, Lest, nsim = 99))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT csr:", res, "\n") })
cat("\n=== ipp\n"); local({ set.seed(2); res <- tryCatch({ library(spatstat); elev_im <- as.im(function(x,y) x/100, W = owin(c(0,100), c(0,100))); canopy_im <- as.im(function(x,y) y/100, W = owin(c(0,100), c(0,100)))
pp <- rpoispp(function(x,y) 0.02*exp(1.5*x/100 + y/100), win = owin(c(0,100), c(0,100))); trees <- data.frame(x_m = pp$x, y_m = pp$y)
tree_ppp <- ppp(trees$x_m, trees$y_m, window = owin(c(0, 100), c(0, 100)))
fit <- ppm(tree_ppp ~ elevation + canopy_openness,
           covariates = list(elevation = elev_im, canopy_openness = canopy_im))
exp(coef(fit))   # intensity ratios
# presence-only records: add an effort layer (e.g. distance to road)
# as a covariate, then predict with effort held fixed
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ipp:", res, "\n") })
cat("\n=== lgcp\n"); local({ set.seed(2); res <- tryCatch({ library(spatstat); elev_im <- as.im(function(x,y) x/100, W = owin(c(0,100), c(0,100))); canopy_im <- as.im(function(x,y) y/100, W = owin(c(0,100), c(0,100)))
pp <- rpoispp(function(x,y) 0.02*exp(1.5*x/100 + y/100), win = owin(c(0,100), c(0,100))); trees <- data.frame(x_m = pp$x, y_m = pp$y)
tree_ppp <- ppp(trees$x_m, trees$y_m, window = owin(c(0, 100), c(0, 100)))
fit <- kppm(tree_ppp ~ elevation, clusters = "LGCP",
            data = list(elevation = elev_im))
plot(envelope(fit, Lest, nsim = 39))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT lgcp:", res, "\n") })
cat("\n=== arima\n"); local({ set.seed(2); res <- tryCatch({ log_counts <- 5 + arima.sim(list(ar = .6), 40)
fit <- arima(log_counts, order = c(1, 0, 0))   # AR(1)
predict(fit, n.ahead = 10)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT arima:", res, "\n") })
cat("\n=== its\n"); local({ set.seed(2); res <- tryCatch({ library(nlme); d <- data.frame(time = 1:60); d$after <- as.numeric(d$time > 30); d$time_since_event <- pmax(0, d$time - 30); d$y <- 10 + .1*d$time - 3*d$after + as.numeric(arima.sim(list(ar=.5), 60))
gls(y ~ time + after + time_since_event,
    correlation = corAR1(form = ~ time), data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT its:", res, "\n") })
cat("\n=== penal\n"); local({ set.seed(2); res <- tryCatch({ library(glmnet); habitat <- as.data.frame(matrix(rnorm(200*10), 200)); habitat$occurrence <- rbinom(200, 1, plogis(habitat$V1 - habitat$V2)); habitat$spatial_block <- rep(1:10, each = 20)
x <- model.matrix(occurrence ~ ., data = habitat)[, -1]
cv <- cv.glmnet(x, habitat$occurrence, family = "binomial",
                alpha = 0.5, foldid = habitat$spatial_block)
coef(cv, s = "lambda.1se")
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT penal:", res, "\n") })
cat("\n=== pcareg\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(alt = runif(120, 0, 2000)); d$tmax <- 30 - d$alt/150 + rnorm(120); d$tmin <- 15 - d$alt/160 + rnorm(120); d$rain <- 500 + d$alt/3 + rnorm(120, 0, 50); d$frost_days <- rpois(120, d$alt/40)
d$forest <- runif(120); d$present <- rbinom(120, 1, plogis(-1 + d$alt/1000))
pc <- prcomp(d[, c("tmax", "tmin", "rain", "frost_days")], scale. = TRUE)
summary(pc)          # variance explained by each axis
pc$rotation[, 1:2]   # loadings: what each axis means
d$warm_dry <- pc$x[, 1]
fit <- glm(present ~ warm_dry + forest, family = binomial, data = d)
performance::check_collinearity(fit)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT pcareg:", res, "\n") })
cat("\n=== ordinal\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(grazing = factor(sample(c("no","yes"), 200, TRUE)), moisture = rnorm(200), site = factor(sample(1:20, 200, TRUE)))
d$cover <- cut(rnorm(200, -0.8*(d$grazing=="yes") + .5*d$moisture), c(-Inf, -1.5, -1, -.5, 0, .5, 1, Inf), labels = c("r", "+", "1", "2", "3", "4", "5"))
d$cover <- as.character(d$cover)
library(ordinal)
d$cover <- factor(d$cover, ordered = TRUE,
                  levels = c("r", "+", "1", "2", "3", "4", "5"))
fit <- clm(cover ~ grazing + moisture, data = d)
nominal_test(fit)   # proportional odds check
# plots grouped in sites:
clmm(cover ~ grazing + (1 | site), data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ordinal:", res, "\n") })
cat("\n=== surv\n"); local({ set.seed(2); res <- tryCatch({ nests <- data.frame(habitat = factor(rep(c("open","forest"), 60)), height = runif(120, 0, 5)); t0 <- rexp(120, ifelse(nests$habitat=="open", 1/15, 1/30)); nests$failed <- as.numeric(t0 < 28); nests$days <- pmin(t0, 28)
library(survival)
km <- survfit(Surv(days, failed) ~ habitat, data = nests)
plot(km)          # Kaplan-Meier curves
cox <- coxph(Surv(days, failed) ~ habitat + height, data = nests)
exp(coef(cox))    # hazard ratios
cox.zph(cox)      # proportional hazards check
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT surv:", res, "\n") })
cat("\n=== ml\n"); local({ set.seed(2); res <- tryCatch({ train <- data.frame(present = rbinom(200, 1, .4), a = rnorm(200), b = rnorm(200))
randomForest::randomForest(factor(present) ~ ., data = train)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ml:", res, "\n") })
cat("\n=== ttest1\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(biomass = rnorm(30, 200, 60))
t.test(d$biomass, mu = 250)
# the same model:
summary(lm(I(biomass - 250) ~ 1, data = d))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ttest1:", res, "\n") })
cat("\n=== ttest2\n"); local({ set.seed(2); res <- tryCatch({ lagartos <- data.frame(comp = runif(40, 5, 15)); lagartos$peso <- 11.72 + 1.2*lagartos$comp + rnorm(40, 0, 2)
bio <- data.frame(nitrogen = factor(rep(c("ambient","enriched"), 20))); bio$biomass <- 200 + 40*(bio$nitrogen=="enriched") + rnorm(40,0,30)
d <- bio
t.test(biomass ~ nitrogen, data = d, var.equal = TRUE)
# the same model:
summary(lm(biomass ~ nitrogen, data = d))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ttest2:", res, "\n") })
cat("\n=== paired\n"); local({ set.seed(2); res <- tryCatch({ library(lme4); d <- data.frame(before = rnorm(20, 10)); d$after <- d$before + rnorm(20, 1, .5)
long <- data.frame(unit = factor(rep(1:20, 2)), time = factor(rep(c("before","after"), each = 20)), y = c(d$before, d$after))
t.test(d$after, d$before, paired = TRUE)
# the same idea:
lm(I(after - before) ~ 1, data = d)
# long format, one row per measurement:
lmer(y ~ time + (1 | unit), data = long)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT paired:", res, "\n") })
cat("\n=== anova1\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(richness_f = factor(rep(c(1,4,9,16), each = 12))); d$biomass <- rnorm(48, 200 + 5*as.numeric(as.character(d$richness_f)), 30)
anova(lm(biomass ~ richness_f, data = d))
# classic call:
summary(aov(biomass ~ richness_f, data = d))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT anova1:", res, "\n") })
cat("\n=== anova2\n"); local({ set.seed(2); res <- tryCatch({ d <- expand.grid(rep = 1:10, CO2 = c("ambient","enriched"), nitrogen = c("ambient","enriched")); d$biomass <- rnorm(40, 200, 30)
fit <- lm(biomass ~ CO2 * nitrogen, data = d)
anova(fit)   # rows: CO2, nitrogen, CO2:nitrogen
interaction.plot(d$CO2, d$nitrogen, d$biomass)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT anova2:", res, "\n") })
cat("\n=== ancova\n"); local({ set.seed(2); res <- tryCatch({ d <- expand.grid(rep = 1:10, CO2 = c("ambient","enriched"), nitrogen = c("ambient","enriched")); d$biomass <- rnorm(40, 200, 30)
d$log2_richness <- sample(0:4, 40, TRUE)
fit <- lm(biomass ~ log2_richness + CO2 + nitrogen, data = d)
anova(fit)
# do slopes differ by group?
lm(biomass ~ log2_richness * nitrogen, data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ancova:", res, "\n") })
cat("\n=== rmanova\n"); local({ set.seed(2); res <- tryCatch({ library(lme4); bio <- expand.grid(year = 1:5, plot = 1:12, ring = factor(1:6)); bio$plot <- factor(paste(bio$ring, bio$plot)); bio$CO2 <- factor(ifelse(as.numeric(bio$ring) <= 3, "amb", "elev"))
bio$nitrogen <- factor(sample(c("amb","enr"), nrow(bio), TRUE)); bio$biomass <- rlnorm(nrow(bio), 5, .3)
lmer(log(biomass) ~ CO2 * nitrogen * year + (1 | ring/plot), data = bio)
# add AR(1) between harvests with nlme::lme(..., correlation = corAR1())
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT rmanova:", res, "\n") })
cat("\n=== slr\n"); local({ set.seed(2); res <- tryCatch({ lagartos <- data.frame(comp = runif(40, 5, 15)); lagartos$peso <- 11.72 + 1.2*lagartos$comp + rnorm(40, 0, 2)
bio <- data.frame(nitrogen = factor(rep(c("ambient","enriched"), 20))); bio$biomass <- 200 + 40*(bio$nitrogen=="enriched") + rnorm(40,0,30)
fit <- lm(peso ~ comp, data = lagartos)
summary(fit)
abline(fit)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT slr:", res, "\n") })
cat("\n=== mlr\n"); local({ set.seed(2); res <- tryCatch({ rodents <- data.frame(hindfoot_length = rnorm(300, 30, 5), species_id = factor(sample(c("DM","DO","DS","PP"), 300, TRUE)), sex = factor(sample(c("F","M"), 300, TRUE)), plot_type = factor(sample(c("Control","Exclosure"), 300, TRUE)), year_centered = sample(-10:10, 300, TRUE))
rodents$weight <- exp(2 + .05*rodents$hindfoot_length + rnorm(300, 0, .2))
fit <- lm(log(weight) ~ hindfoot_length + species_id + sex +
            plot_type + year_centered, data = rodents)
performance::check_collinearity(fit)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT mlr:", res, "\n") })
cat("\n=== cor\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(width = runif(100, 21, 34)); d$weight_kg <- 0.1*d$width + rnorm(100, 0, .3)
cor.test(d$width, d$weight_kg)
# the same p-value as the slope of
lm(scale(weight_kg) ~ scale(width), data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT cor:", res, "\n") })
cat("\n=== chisq\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(outcome = sample(c("success","fail"), 150, TRUE), habitat = sample(c("edge","core","scrub"), 150, TRUE))
tab <- table(outcome = d$outcome, habitat = d$habitat)
chisq.test(tab)
# as a Poisson GLM: does the interaction matter?
fit <- glm(Freq ~ outcome * habitat, family = poisson,
           data = as.data.frame(tab))
anova(fit, test = "Chisq")   # last row: the interaction
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT chisq:", res, "\n") })
cat("\n=== ranks\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(group = factor(rep(c("a","b"), 20)), y = rexp(40))
wilcox.test(y ~ group, data = d)
kruskal.test(y ~ group, data = d)
# approximately: lm(rank(y) ~ group, data = d)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT ranks:", res, "\n") })
cat("\n=== L-factors\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(year = rep(1:6, 10), treatment = rep(c("thinned","control"), each = 30)); d$height_gain <- rnorm(60)
d$treatment <- factor(d$treatment)   # relevel() needs a factor
levels(d$treatment)
d$treatment <- relevel(d$treatment, ref = "control")
fit <- lm(height_gain ~ year * treatment, data = d)
drop1(fit, test = "F")   # tests whole terms, not single contrasts
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-factors:", res, "\n") })
cat("\n=== L-se\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(x = runif(50)); d$y <- rpois(50, exp(1 + d$x)); fit <- glm(y ~ x, family = poisson, data = d); nd <- data.frame(x = c(.1, .5, .9))
confint(fit)
lp <- predict(fit, newdata = nd, type = "link", se.fit = TRUE)
exp(cbind(lwr = lp$fit - 1.96 * lp$se.fit,
          upr = lp$fit + 1.96 * lp$se.fit))
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-se:", res, "\n") })
cat("\n=== L-select\n"); local({ set.seed(2); res <- tryCatch({ birds <- data.frame(log_area = rnorm(56, 2, 1.5), grazing = factor(sample(1:5, 56, TRUE)), x3 = rnorm(56)); birds$abundance <- 15 + 3*birds$log_area + rnorm(56, 0, 6); m_global <- lm(abundance ~ log_area + grazing + x3, data = birds)
m_area <- lm(abundance ~ log_area, data = birds)
m_add  <- lm(abundance ~ log_area + grazing, data = birds)
anova(m_area, m_add)      # nested F-test
drop1(m_add, test = "F")   # whole-term tests
step(m_global, trace = 0)  # report that you searched
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-select:", res, "\n") })
cat("\n=== L-resid\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(x = runif(50)); d$y <- 1 + 2*d$x + rnorm(50); fit <- lm(y ~ x, data = d)
par(mfrow = c(2, 2))
plot(fit)
inf <- which.max(cooks.distance(fit))
coef(update(fit, data = d[-inf, ]))   # sensitivity check
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-resid:", res, "\n") })
cat("\n=== L-valid\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(x = runif(50)); d$y <- 1 + 2*d$x + rnorm(50); fit <- lm(y ~ x, data = d)
# leave-one-out RMSE
err <- sapply(seq_len(nrow(d)), function(i) {
  f <- update(fit, data = d[-i, ])
  d$y[i] - predict(f, newdata = d[i, ])
})
sqrt(mean(err^2))
# predicting new sites? leave whole sites out instead
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-valid:", res, "\n") })
cat("\n=== L-link\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(x = runif(50)); d$y <- rpois(50, exp(1 + d$x)); fit <- glm(y ~ x, family = poisson, data = d); nd <- data.frame(x = .5)
exp(coef(fit))
predict(fit, newdata = nd, type = "response")
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-link:", res, "\n") })
cat("\n=== L-glmres\n"); local({ set.seed(2); res <- tryCatch({ d <- data.frame(x = runif(50)); d$y <- rpois(50, exp(1 + d$x)); fit <- glm(y ~ x, family = poisson, data = d)
residuals(fit, type = "pearson")
sum(residuals(fit, type = "pearson")^2) / df.residual(fit)
; "OK" }, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT L-glmres:", res, "\n") })
local({ d <- data.frame(outcome = sample(c("s","f"), 50, TRUE), habitat = sample(c("a","b"), 50, TRUE)); tab <- table(d$outcome, d$habitat); r <- tryCatch({glm(n ~ outcome * habitat, family = poisson, data = as.data.frame(tab)); "OK"}, error=function(e) conditionMessage(e)); cat("OLD chisq:", r, "\n")})
local({ d <- data.frame(treatment = c("a","control")); r <- tryCatch({relevel(d$treatment, ref = "control"); "OK"}, error=function(e) conditionMessage(e)); cat("OLD relevel:", r, "\n")})
local({ lp <- list(fit = c(1,2,3), se.fit = c(.1,.1,.1)); cat("OLD se:", exp(lp$fit + c(-1.96, 1.96) * lp$se.fit), "\n")})