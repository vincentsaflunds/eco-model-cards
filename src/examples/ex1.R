suppressPackageStartupMessages({library(jsonlite); library(mgcv); library(nlme); library(lme4); library(glmmTMB); library(survival); library(MASS); library(quantreg)})
EX <- list()
r3 <- function(x) round(x, 3)
seqx <- function(x, n = 60) seq(min(x), max(x), length.out = n)
xy <- function(x, y) unname(lapply(seq_along(x), function(i) r3(c(x[i], y[i]))))
ci <- function(est, se) r3(c(est, est - 1.96*se, est + 1.96*se))
row <- function(lab, v, k) list(lab = lab, est = v[1], lo = v[2], hi = v[3], k = k)

## lm: ANCOVA vs comparing raw means (confounding by body length)
set.seed(11)
n <- 30; isl <- factor(rep(c("North","South"), each = n)); comp <- c(rnorm(n, 9, 1.5), rnorm(n, 12, 1.5))
peso <- 11.72 + 1.2*comp + rnorm(2*n, 0, 1.2)   # no island effect at all
w <- lm(peso ~ isl); r <- lm(peso ~ comp + isl)
cw <- summary(w)$coef[2,]; cr <- summary(r)$coef[3,]
EX$lm <- list(plot = list(type = "est", xlab = "South minus North, weight (g)", truth = 0,
  rows = list(row("t-test on weight only", ci(cw[1], cw[2]), "wrong"), row("lm with length + island", ci(cr[1], cr[2]), "right"))),
  nums = list(w = r3(cw[1]), wp = signif(cw[4], 2), r = r3(cr[1]), rp = r3(cr[4])))

## gls: AR1 errors, no real temperature effect
set.seed(12)
n <- 200; temp <- 15 + 5*sin(2*pi*(1:n)/200) + as.numeric(arima.sim(list(ar = .8), n)); e <- as.numeric(arima.sim(list(ar = .8), n, sd = .6))
river <- data.frame(t = 1:n, temp = temp, oxygen = 9 + 0*temp + e)
w <- lm(oxygen ~ temp, river); r <- gls(oxygen ~ temp, river, correlation = corAR1(form = ~ t))
cw <- summary(w)$coef[2,]; cr <- summary(r)$tTable[2,]
EX$gls <- list(plot = list(type = "est", xlab = "Oxygen change per °C (mg/L)", truth = 0,
  rows = list(row("lm: days independent", ci(cw[1], cw[2]), "wrong"), row("GLS with AR(1) errors", ci(cr[1], cr[2]), "right"))),
  nums = list(wp = signif(cw[4], 2), rp = r3(cr[4]), phi = r3(coef(r$modelStruct$corStruct, unconstrained = FALSE))))

fp_gls <- rowMeans(replicate(200, { temp <- as.numeric(arima.sim(list(ar = .8), n)); e <- as.numeric(arima.sim(list(ar = .8), n, sd = .6)); dd <- data.frame(t = 1:n, temp = temp, oxygen = 9 + e)
  c(summary(lm(oxygen ~ temp, dd))$coef[2, 4] < .05, tryCatch(summary(gls(oxygen ~ temp, dd, correlation = corAR1(form = ~ t)))$tTable[2, 4] < .05, error = function(e) NA)) }), na.rm = TRUE)
EX$gls$nums$fpw <- round(100*fp_gls[1]); EX$gls$nums$fpr <- round(100*fp_gls[2])

## gamma: positive skewed abundance vs log area
set.seed(13)
n <- 56; la <- runif(n, -3, 7); mu <- exp(0.3 + 0.38*la); ab <- rgamma(n, shape = 3, rate = 3/mu)
w <- lm(ab ~ la); r <- glm(ab ~ la, family = Gamma(link = "log")); xs <- seqx(la)
EX$gamma <- list(plot = list(type = "curve", xlab = "log patch area", ylab = "bird abundance", hline = 0, pts = xy(la, ab),
  lines = list(list(k = "wrong", lab = "lm", xy = xy(xs, predict(w, data.frame(la = xs)))),
               list(k = "right", lab = "Gamma GLM (log link)", xy = xy(xs, predict(r, data.frame(la = xs), type = "response"))),
               list(k = "truth", lab = "truth", xy = xy(xs, exp(0.3 + 0.38*xs))))),
  nums = list(wmin = r3(min(predict(w, data.frame(la = xs)))), ratio = r3(2^coef(r)[2]/1), b = r3(coef(r)[2])))

## tweedie: biomass with exact zeros, positives only Gamma overestimates
set.seed(14)
n <- 300; depth <- runif(n, 0, 100); mu <- exp(2 - depth/40)
bio <- rTweedie(mu, p = 1.4, phi = 1.5)
pos <- bio > 0; w <- glm(bio[pos] ~ depth[pos], family = Gamma(link = "log")); r <- gam(bio ~ depth, family = tw())
xs <- seq(0, 100, length.out = 60)
EX$tweedie <- list(plot = list(type = "curve", xlab = "depth (m)", ylab = "biomass caught (kg)", pts = xy(depth, bio),
  lines = list(list(k = "wrong", lab = "Gamma on the non-zero catches only", xy = xy(xs, exp(coef(w)[1] + coef(w)[2]*xs))),
               list(k = "right", lab = "Tweedie (zeros included)", xy = xy(xs, predict(r, data.frame(depth = xs), type = "response"))),
               list(k = "truth", lab = "true mean", xy = xy(xs, exp(2 - xs/40))))),
  nums = list(zeros = round(100*mean(!pos)), at80w = r3(exp(coef(w)[1] + coef(w)[2]*80)), at80r = r3(predict(r, data.frame(depth = 80), type = "response")), at80t = r3(exp(2 - 80/40))))

## qreg: mean barely moves, upper limit rises
set.seed(15)
n <- 250; food <- runif(n); mass <- 20 + 2*food + rexp(n, 1/(1 + 8*food))
w <- lm(mass ~ food); r <- rq(mass ~ food, tau = .9); xs <- seqx(food)
EX$qreg <- list(plot = list(type = "curve", xlab = "food index", ylab = "fledgling mass (g)", pts = xy(food, mass),
  lines = list(list(k = "wrong", lab = "lm: the mean", xy = xy(xs, predict(w, data.frame(food = xs)))),
               list(k = "right", lab = "90th percentile (rq, tau = 0.9)", xy = xy(xs, predict(r, data.frame(food = xs)))))),
  nums = list(bm = r3(coef(w)[2]), b90 = r3(coef(r)[2])))

## gamlss-like: spread grows with food; constant-variance prediction interval fails
set.seed(16)
n <- 250; food <- runif(n); mass <- 20 + 5*food + rnorm(n, 0, exp(-0.5 + 2*food))
w <- lm(mass ~ food); s <- summary(w)$sigma
nll <- function(p) -sum(dnorm(mass, p[1] + p[2]*food, exp(p[3] + p[4]*food), log = TRUE))
o <- optim(c(coef(w), 0, 0), nll, method = "BFGS"); p <- o$par; xs <- seqx(food)
mw <- predict(w, data.frame(food = xs)); mr <- p[1] + p[2]*xs; sr <- exp(p[3] + p[4]*xs)
out_w <- mean(abs(mass - fitted(w)) > 1.96*s & food > .75) / mean(food > .75)
out_r <- mean(abs(mass - (p[1] + p[2]*food)) > 1.96*exp(p[3] + p[4]*food) & food > .75) / mean(food > .75)
EX$gamlss <- list(plot = list(type = "curve", xlab = "food index", ylab = "fledgling mass (g)", pts = xy(food, mass),
  lines = list(list(k = "wrong", lab = "lm 95% range (constant spread)", xy = xy(xs, mw + 1.96*s)), list(k = "wrong", lab = "", xy = xy(xs, mw - 1.96*s)),
               list(k = "right", lab = "95% range with sigma ~ food", xy = xy(xs, mr + 1.96*sr)), list(k = "right", lab = "", xy = xy(xs, mr - 1.96*sr)))),
  nums = list(ow = round(100*out_w), or = round(100*out_r)))

## cens: detection limit
set.seed(17)
n <- 80; true <- rlnorm(n, log(0.15), 1); dl <- 0.2; det <- true > dl
conc0 <- ifelse(det, true, 0); conchalf <- ifelse(det, true, dl/2)
r <- survreg(Surv(ifelse(det, true, dl), as.numeric(det), type = "left") ~ 1, dist = "lognormal")
gm <- function(x) exp(mean(log(x)))
EX$cens <- list(plot = list(type = "est", xlab = "Typical concentration (mg/L, geometric mean)", truth = 0.15,
  rows = list(list(lab = "Non-detects set to half the limit", est = r3(gm(conchalf)), k = "wrong"),
              list(lab = "Non-detects dropped", est = r3(gm(true[det])), k = "wrong"),
              row("Censored model (survreg)", r3(exp(c(coef(r), coef(r) - 1.96*sqrt(vcov(r)[1,1]), coef(r) + 1.96*sqrt(vcov(r)[1,1])))), "right"))),
  nums = list(nd = round(100*mean(!det)), half = r3(gm(conchalf)), drop = r3(gm(true[det])), cm = r3(exp(coef(r)))))

## gam: mite occurrence peaks at intermediate water content
set.seed(18)
n <- 120; wc <- runif(n, 100, 800); p <- plogis(-3 + 8*dnorm(wc, 450, 120)/dnorm(0, 0, 120)*0.9); y <- rbinom(n, 1, p)
w <- glm(y ~ wc, family = binomial); r <- gam(y ~ s(wc, k = 6), family = binomial, method = "REML"); xs <- seqx(wc)
EX$gam <- list(plot = list(type = "curve", xlab = "water content (g/L)", ylab = "probability of occurrence", pts = xy(wc, y*0.96 + 0.02), ylim = c(0, 1),
  lines = list(list(k = "wrong", lab = "logistic GLM (straight on logit scale)", xy = xy(xs, predict(w, data.frame(wc = xs), type = "response"))),
               list(k = "right", lab = "GAM with s(water content)", xy = xy(xs, predict(r, data.frame(wc = xs), type = "response"))),
               list(k = "truth", lab = "truth", xy = xy(xs, plogis(-3 + 8*dnorm(xs, 450, 120)/dnorm(0, 0, 120)*0.9))))),
  nums = list(edf = r3(sum(r$edf) - 1), daic = round(AIC(w) - AIC(r), 1)))

## lmm: 6 ponds, treatment applied per pond, 20 samples each, no real effect
set.seed(19)
pond <- factor(rep(1:6, each = 20)); trt <- factor(ifelse(as.numeric(pond) <= 3, "control", "restored"))
y <- 10 + rnorm(6, 0, 2)[pond] + rnorm(120, 0, 1)
w <- lm(y ~ trt); r <- lmer(y ~ trt + (1 | pond))
cw <- summary(w)$coef[2,]; cr <- summary(r)$coef[2,]
EX$lmm <- list(plot = list(type = "est", xlab = "Restored minus control", truth = 0,
  rows = list(row("lm: 120 rows as replicates", ci(cw[1], cw[2]), "wrong"), row("LMM with (1 | pond)", ci(cr[1], cr[2]), "right"))),
  nums = list(wp = signif(cw[4], 2), se_w = r3(cw[2]), se_r = r3(cr[2])))

fp_lmm <- rowMeans(replicate(200, { yy <- 10 + rnorm(6, 0, 2)[pond] + rnorm(120, 0, 1)
  c(summary(lm(yy ~ trt))$coef[2, 4] < .05, { m <- lmer(yy ~ trt + (1 | pond)); t <- summary(m)$coef[2, 3]; abs(t) > qt(.975, 4) }) }))
EX$lmm$nums$fpw <- round(100*fp_lmm[1]); EX$lmm$nums$fpr <- round(100*fp_lmm[2])

## gamm: seasonal curve in ponds + pond-level nutrient
set.seed(20)
d <- expand.grid(week = 1:20, pond = factor(1:12)); nut <- rnorm(12); d$nut <- nut[d$pond]
d$chl <- 3 + sin(d$week/3) + 0*d$nut + rnorm(12, 0, 1)[d$pond] + rnorm(nrow(d), 0, .3)
w <- gam(chl ~ nut + s(week), data = d, method = "REML"); r <- gam(chl ~ nut + s(week) + s(pond, bs = "re"), data = d, method = "REML")
cw <- summary(w)$p.table[2,]; cr <- summary(r)$p.table[2,]
EX$gamm <- list(plot = list(type = "est", xlab = "Chlorophyll change per unit nutrient", truth = 0,
  rows = list(row("GAM, ponds ignored", ci(cw[1], cw[2]), "wrong"), row("GAMM with s(pond, bs = \"re\")", ci(cr[1], cr[2]), "right"))),
  nums = list(wp = signif(cw[4], 2), rp = r3(cr[4])))

write_json(EX, "/tmp/ex/ex1.json", auto_unbox = TRUE, digits = NA)
for (k in names(EX)) cat(k, toJSON(EX[[k]]$nums, auto_unbox = TRUE), "\n")
