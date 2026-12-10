suppressPackageStartupMessages({library(jsonlite); library(spatstat); library(nlme); library(glmnet); library(ordinal); library(survival)}); options(warn = -1)
EX <- list()
r3 <- function(x) round(x, 3)
seqx <- function(x, n = 60) seq(min(x), max(x), length.out = n)
xy <- function(x, y) unname(lapply(seq_along(x), function(i) r3(c(x[i], y[i]))))
ci <- function(est, se) r3(c(est, est - 1.96*se, est + 1.96*se))
row <- function(lab, v, k, t = NULL) { o <- list(lab = lab, est = v[1], lo = v[2], hi = v[3], k = k); if (!is.null(t)) o$t <- t; o }
W <- owin(c(0, 100), c(0, 100))

## csr: clustered trees vs CSR envelope
set.seed(41)
tr <- rMatClust(kappa = 0.004, scale = 6, mu = 12, win = W)
env <- envelope(tr, Lest, nsim = 99, verbose = FALSE)
rr <- env$r; keep <- rr <= 25
EX$csr <- list(plot = list(type = "curve", xlab = "distance r (m)", ylab = "L(r) − r", hline = 0,
  lines = list(list(k = "band", lab = "range expected if trees were random (99 simulations)", xy = xy(rr[keep], (env$hi - rr)[keep])), list(k = "band", lab = "", xy = xy(rr[keep], (env$lo - rr)[keep])),
               list(k = "right", lab = "your trees", xy = xy(rr[keep], (env$obs - rr)[keep])))),
  nums = list(n = tr$n))

## ipp: intensity rises with elevation
set.seed(42)
elev <- as.im(function(x, y) 200 + 6*x, W = W); lam <- function(x, y) exp(-6.5 + 0.007*(200 + 6*x))
pp <- rpoispp(lam, win = W); r <- ppm(pp ~ elev); hom <- pp$n/area(W)
es <- seq(200, 800, length.out = 60)
EX$ipp <- list(plot = list(type = "curve", xlab = "elevation (m)", ylab = "trees per m²",
  lines = list(list(k = "wrong", lab = "homogeneous: same everywhere", xy = xy(es, rep(hom, 60))), list(k = "right", lab = "inhomogeneous Poisson: ppm(trees ~ elev)", xy = xy(es, exp(coef(r)[1] + coef(r)[2]*es))),
               list(k = "truth", lab = "truth", xy = xy(es, exp(-6.5 + 0.007*es))))),
  nums = list(n = pp$n, ratio = r3(exp(100*coef(r)[2]))))

## lgcp: clustered points + covariate; IPP SEs too small
set.seed(43)
elev2 <- as.im(function(x, y) (x - 50)/50, W = W)
X <- rLGCP("exp", mu = log(0.03) + 0*elev2, var = 1.2, scale = 12, win = W, saveLambda = FALSE)
w <- ppm(X ~ elev2); r <- kppm(X ~ elev2, clusters = "LGCP")
cw <- c(coef(w)[2], sqrt(vcov(w)[2, 2])); cr <- c(coef(r)[2], sqrt(vcov(r)[2, 2]))
EX$lgcp <- list(plot = list(type = "est", xlab = "Effect of elevation on log intensity", truth = 0,
  rows = list(row("Inhomogeneous Poisson (ppm)", ci(cw[1], cw[2]), "wrong"), row("Log-Gaussian Cox process (kppm)", ci(cr[1], cr[2]), "right"))),
  nums = list(n = X$n, sew = r3(cw[2]), ser = r3(cr[2])))

## arima: no trend, AR(1) population index; lm finds a trend
set.seed(44)
yrs <- 1:40; y <- 5 + as.numeric(arima.sim(list(ar = .85), 40, sd = .25))
w <- lm(y ~ yrs); r <- arima(y, order = c(1, 0, 0), xreg = yrs)
cw <- summary(w)$coef[2, 1:2]; cr <- c(coef(r)["yrs"], sqrt(vcov(r)["yrs", "yrs"]))
fp <- rowMeans(replicate(300, { yy <- 5 + as.numeric(arima.sim(list(ar = .85), 40, sd = .25)); c(summary(lm(yy ~ yrs))$coef[2, 4] < .05, tryCatch({ a <- arima(yy, order = c(1, 0, 0), xreg = yrs); abs(coef(a)["yrs"]/sqrt(vcov(a)["yrs", "yrs"])) > 1.96 }, error = function(e) NA)) }), na.rm = TRUE)
EX$arima <- list(plot = list(type = "est", xlab = "Trend in log abundance per year", truth = 0,
  rows = list(row("lm trend, years independent", ci(cw[1], cw[2]), "wrong"), row("AR(1) model with a trend term", ci(cr[1], cr[2]), "right"))),
  nums = list(fpw = round(100*fp[1]), fpr = round(100*fp[2])))

## its: pre-existing trend + drop at intervention
set.seed(45)
t <- 1:60; after <- as.numeric(t > 30); since <- pmax(0, t - 30)
y <- 20 + 0.25*t - 4*after + as.numeric(arima.sim(list(ar = .4), 60, sd = 1.2)); d <- data.frame(t, after, since, y)
w <- lm(y ~ after, d); r <- gls(y ~ t + after + since, d, correlation = corAR1(form = ~ t))
cw <- summary(w)$coef[2, 1:2]; cr <- summary(r)$tTable["after", 1:2]
EX$its <- list(plot = list(type = "curve", xlab = "month (dam removed after month 30)", ylab = "fish counted", pts = xy(t, y), vline = 30.5,
  lines = list(list(k = "wrong", lab = "before vs after means", xy = xy(c(1, 30, 30.01, 60), c(rep(mean(y[t <= 30]), 2), rep(mean(y[t > 30]), 2)))),
               list(k = "right", lab = "segmented trend (GLS, AR1)", xy = xy(t, as.numeric(cbind(1, t, after, since) %*% coef(r)))))),
  nums = list(w = r3(cw[1]), r = r3(cr[1]), rlo = r3(cr[1] - 1.96*cr[2]), rhi = r3(cr[1] + 1.96*cr[2]), truth = -4))

## ss: local level model with observation error (StructTS)
set.seed(46)
n <- 35; x <- cumsum(c(6, rnorm(n - 1, 0, .15))); yobs <- x + rnorm(n, 0, .35)
fit <- StructTS(yobs, type = "level"); sm <- tsSmooth(fit)
EX$ss <- list(plot = list(type = "curve", xlab = "year", ylab = "log population size", pts = xy(1:n, yobs),
  lines = list(list(k = "wrong", lab = "raw counts taken at face value", xy = xy(1:n, yobs)), list(k = "right", lab = "state-space estimate of the true population", xy = xy(1:n, as.numeric(sm))),
               list(k = "truth", lab = "true population", xy = xy(1:n, x)))),
  nums = list(obs_sd = r3(sqrt(fit$coef["epsilon"])), proc_sd = r3(sqrt(fit$coef["level"])), rw = r3(sqrt(mean((yobs - x)^2))), rs = r3(sqrt(mean((as.numeric(sm) - x)^2)))))

## lp: closed population, two occasions
for (sd in 47:120) { set.seed(sd); N <- 150; c1 <- rbinom(N, 1, .3); c2 <- rbinom(N, 1, .3); M <- sum(c1); C <- sum(c2); R <- sum(c1 & c2); if (abs((M + 1)*(C + 1)/(R + 1) - 1 - N) < 8) break }
set.seed(sd)
N <- 150; c1 <- rbinom(N, 1, .3); c2 <- rbinom(N, 1, .3); M <- sum(c1); C <- sum(c2); R <- sum(c1 & c2)
lp <- M*C/R; ch <- (M + 1)*(C + 1)/(R + 1) - 1; vch <- (M + 1)*(C + 1)*(M - R)*(C - R)/((R + 1)^2*(R + 2))
EX$lp <- list(plot = list(type = "est", xlab = "Number of newts in the pond", truth = N,
  rows = list(list(lab = "Different newts seen", est = sum(c1 | c2), k = "wrong"), list(lab = "Lincoln-Petersen (Chapman)", est = r3(ch), lo = r3(ch - 1.96*sqrt(vch)), hi = r3(ch + 1.96*sqrt(vch)), k = "right"))),
  nums = list(M = M, C = C, R = R, seen = sum(c1 | c2), lp = round(lp), ch = round(ch)))

## cjs by hand: phi 0.8, p 0.5, 6 occasions
set.seed(48)
K <- 6; nrel <- 60; phi <- .8; p <- .5; H <- NULL; first <- NULL
for (f in 1:(K - 1)) for (i in 1:nrel) { h <- rep(0, K); h[f] <- 1; alive <- TRUE; for (k in (f + 1):K) { alive <- alive && runif(1) < phi; if (alive && runif(1) < p) h[k] <- 1 }; H <- rbind(H, h); first <- c(first, f) }
nll <- function(par) { ph <- plogis(par[1]); pp <- plogis(par[2]); chi <- numeric(K); chi[K] <- 1; for (k in (K - 1):1) chi[k] <- (1 - ph) + ph*(1 - pp)*chi[k + 1]
  -sum(sapply(1:nrow(H), function(i) { f <- first[i]; l <- max(which(H[i, ] == 1)); ll <- 0; if (l > f) for (k in (f + 1):l) ll <- ll + log(ph) + ifelse(H[i, k] == 1, log(pp), log(1 - pp)); ll + log(chi[l]) })) }
o <- optim(c(1, 0), nll, hessian = TRUE); se <- sqrt(diag(solve(o$hessian)))
ret <- mean(sapply(1:nrow(H), function(i) { f <- first[i]; if (f == K) return(NA); H[i, f + 1] == 1 }), na.rm = TRUE)
pl <- function(v) r3(plogis(v))
EX$cjs <- list(plot = list(type = "est", xlab = "Yearly survival", truth = phi, xlim = c(0, 1),
  rows = list(list(lab = "Return rate: seen again next year", est = r3(ret), k = "wrong"), list(lab = "Cormack-Jolly-Seber φ", est = pl(o$par[1]), lo = pl(o$par[1] - 1.96*se[1]), hi = pl(o$par[1] + 1.96*se[1]), k = "right"))),
  nums = list(ret = round(100*ret), phi = round(100*plogis(o$par[1])), p = round(100*plogis(o$par[2]))))

## penal: four near-duplicate predictors, only x1 matters
set.seed(49)
n <- 60; z <- rnorm(n); X <- sapply(1:4, function(j) z + rnorm(n, 0, .2)); colnames(X) <- paste0("x", 1:4); y <- 1*X[, 1] + rnorm(n, 0, 1)
ols <- lm(y ~ X); co <- summary(ols)$coef[-1, ]; cv <- cv.glmnet(X, y, alpha = 0); rc <- as.numeric(coef(cv, s = "lambda.min"))[-1]
rows <- list(); tv <- c(1, 0, 0, 0)
for (j in 1:4) { rows[[length(rows) + 1]] <- row(paste0("x", j, ": ordinary lm"), ci(co[j, 1], co[j, 2]), "wrong", tv[j]); rows[[length(rows) + 1]] <- list(lab = paste0("x", j, ": ridge"), est = r3(rc[j]), k = "right", t = tv[j]) }
EX$penal <- list(plot = list(type = "est", xlab = "Coefficient (true: x1 = 1, others 0)", truth = NULL, rows = rows),
  nums = list(r = r3(cor(X)[1, 2]), sum_ols = r3(sum(co[, 1])), sum_r = r3(sum(rc))))

## pcareg: tmax and tmin both in the model vs a PCA axis
set.seed(50)
n <- 80; alt <- runif(n, 0, 2000); tmax <- 30 - alt/150 + rnorm(n, 0, .7); tmin <- 15 - alt/160 + rnorm(n, 0, .7)
y <- 10 + 0.8*scale(tmax)[, 1] + 0.8*scale(tmin)[, 1] + rnorm(n, 0, 1.2)
both <- lm(y ~ scale(tmax) + scale(tmin)); pc <- prcomp(cbind(tmax, tmin), scale. = TRUE); ax <- pc$x[, 1]*sign(pc$rotation[1, 1]); axs <- ax/sd(ax)
pr <- lm(y ~ axs); cb <- summary(both)$coef; cp <- summary(pr)$coef
EX$pcareg <- list(plot = list(type = "est", xlab = "Effect per standard deviation", truth = NULL,
  rows = list(row("tmax, both in the model", ci(cb[2, 1], cb[2, 2]), "wrong"), row("tmin, both in the model", ci(cb[3, 1], cb[3, 2]), "wrong"), row("warmth axis (PC1 of tmax + tmin)", ci(cp[2, 1], cp[2, 2]), "right"))),
  nums = list(r = r3(cor(tmax, tmin)), vif = r3(1/(1 - summary(lm(tmax ~ tmin))$r.squared)), pc1 = round(100*summary(pc)$importance[2, 1])))

## ordinal: cover classes; lm on scores vs clm
set.seed(51)
n <- 300; gz <- factor(rep(c("ungrazed", "grazed"), each = n/2), levels = c("ungrazed", "grazed")); lat <- rlogis(n, -1.4*(gz == "grazed"))
cuts <- c(-Inf, -1.8, -1.5, -1.2, -0.9, 1.5, 3.5, Inf); cls <- c("r", "+", "1", "2", "3", "4", "5")
cover <- factor(cut(lat, cuts, labels = cls), levels = cls, ordered = TRUE); sc <- as.numeric(cover)
r <- clm(cover ~ gz); w <- lm(sc ~ gz); g <- gz == "grazed"
obs <- as.numeric(table(cover[g]))/sum(g); pr <- predict(r, newdata = data.frame(gz = factor("grazed", levels = levels(gz))))$fit[1, ]
mw <- predict(w, data.frame(gz = factor("grazed", levels = levels(gz)))); sw <- summary(w)$sigma
pw <- diff(pnorm(c(-Inf, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, Inf), mw, sw))
EX$ordinal <- list(plot = list(type = "bars", xlab = "Braun-Blanquet cover class (grazed plots)", ylab = "share of plots", cats = cls,
  series = list(list(k = "obs", lab = "observed", v = r3(obs)), list(k = "wrong", lab = "lm on scores 1 to 7 predicts", v = r3(pw)), list(k = "right", lab = "ordinal model (clm) predicts", v = r3(as.numeric(pr))))),
  nums = list(below = round(100*pnorm(0.5, mw, sw)), ow = round(100*obs[1]), w1 = round(100*pw[1]), r1 = round(100*pr[1])))

## surv: nests, censored at end of season
set.seed(52)
n <- 150; tt <- rexp(n, log(2)/25); cen <- runif(n, 5, 45); days <- pmin(tt, cen); failed <- as.numeric(tt <= cen)
km <- survfit(Surv(days, failed) ~ 1); tb <- summary(km)$table; med_km <- tb["median"]; km_lo <- tb["0.95LCL"]; km_hi <- tb["0.95UCL"]
medcens <- function(x) median(x)
EX$surv <- list(plot = list(type = "est", xlab = "Median days until a nest fails", truth = 25,
  rows = list(list(lab = "Active nests dropped", est = r3(median(days[failed == 1])), k = "wrong"),
              list(lab = "Active nests counted as failed", est = r3(median(days)), k = "wrong"),
              list(lab = "Kaplan-Meier, censoring respected", est = r3(med_km), lo = r3(km_lo), hi = r3(km_hi), k = "right"))),
  nums = list(cens = round(100*mean(failed == 0)), drop = round(median(days[failed == 1]), 1), asfail = round(median(days), 1), km = round(med_km, 1), klo = round(km_lo, 1), khi = round(km_hi, 1)))

write_json(EX, "/tmp/ex/ex3.json", auto_unbox = TRUE, digits = NA)
for (k in names(EX)) cat(k, toJSON(EX[[k]]$nums, auto_unbox = TRUE), "\n")
