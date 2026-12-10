suppressPackageStartupMessages({library(jsonlite); library(mgcv); library(lme4); library(glmmTMB); library(geepack); library(MASS); library(nnet)}); options(warn = -1)
EX <- list()
r3 <- function(x) round(x, 3)
seqx <- function(x, n = 60) seq(min(x), max(x), length.out = n)
xy <- function(x, y) unname(lapply(seq_along(x), function(i) r3(c(x[i], y[i]))))
ci <- function(est, se) r3(c(est, est - 1.96*se, est + 1.96*se))
row <- function(lab, v, k) list(lab = lab, est = v[1], lo = v[2], hi = v[3], k = k)
rowx <- function(lab, v, k) list(lab = lab, est = r3(exp(v[1])), lo = r3(exp(v[2])), hi = r3(exp(v[3])), k = k)

## gee vs glmm: two different questions
set.seed(21)
nw <- 60; wet <- factor(rep(1:nw, each = 8)); restored <- rep(rbinom(nw, 1, .5), each = 8); u <- rnorm(nw, 0, 2)[wet]
pres <- rbinom(length(wet), 1, plogis(-0.5 + 1.5*restored + u)); d <- data.frame(wet, restored, pres)
g <- glmer(pres ~ restored + (1 | wet), family = binomial, data = d)
e <- geeglm(pres ~ restored, id = wet, family = binomial, corstr = "exchangeable", data = d)
cg <- summary(g)$coef[2, 1:2]; ce <- summary(e)$coefficients[2, 1:2]
# true marginal OR by integration
pm <- function(eta) mean(plogis(eta + rnorm(1e5, 0, 2))); m1 <- pm(1); m0 <- pm(-0.5); trueOR <- (m1/(1-m1))/(m0/(1-m0))
EX$gee <- list(plot = list(type = "est", xlab = "Odds ratio, restored vs not (log scale)", log = TRUE, truth = NULL,
  rows = list(rowx("GLMM: inside a typical wetland", ci(cg[1], cg[2]), "right"), rowx("GEE: averaged over all wetlands", ci(ce[[1]], ce[[2]]), "right2"))),
  nums = list(cond = r3(exp(cg[1])), marg = r3(exp(ce[[1]])), tc = r3(exp(1.5)), tm = r3(trueOR)))

## sglmm: spatially clustered counts, covariate smooth in space
set.seed(22)
n <- 250; x <- runif(n, 0, 100); y <- runif(n, 0, 100); field <- 1.2*sin(x/15) * cos(y/15)
depth <- 0.6*sin(x/15) * cos(y/15) + rnorm(n, 0, .5)  # covariate correlated with the field
cnt <- rnbinom(n, mu = exp(1 + 0*depth + field), size = 3)
w <- gam(cnt ~ depth, family = nb()); r <- gam(cnt ~ depth + s(x, y, k = 40), family = nb(), method = "REML")
cw <- summary(w)$p.table[2, 1:2]; cr <- summary(r)$p.table[2, 1:2]
EX$sglmm <- list(plot = list(type = "est", xlab = "Effect of depth on log count", truth = 0,
  rows = list(row("NB GLM, space ignored", ci(cw[1], cw[2]), "wrong"), row("NB GAM + s(x, y) spatial field", ci(cr[1], cr[2]), "right"))),
  nums = list(wp = signif(summary(w)$p.table[2, 4], 2), rp = r3(summary(r)$p.table[2, 4])))
fp <- rowMeans(replicate(100, { field <- 1.2*sin(x/15) * cos(y/15) * sample(c(-1, 1), 1); depth <- 0.6*field/1.2 + rnorm(n, 0, .5); cnt <- rnbinom(n, mu = exp(1 + field), size = 3)
  c(summary(gam(cnt ~ depth, family = nb()))$p.table[2, 4] < .05, summary(gam(cnt ~ depth + s(x, y, k = 40), family = nb(), method = "REML"))$p.table[2, 4] < .05) }))
EX$sglmm$nums$fpw <- round(100*fp[1]); EX$sglmm$nums$fpr <- round(100*fp[2])

## pois vs lm: satellites vs width
set.seed(23)
n <- 173; width <- runif(n, 21, 34); sat <- rpois(n, exp(-3.3 + 0.16*width))
w <- lm(sat ~ width); r <- glm(sat ~ width, family = poisson); xs <- seqx(width)
EX$pois <- list(plot = list(type = "curve", xlab = "carapace width (cm)", ylab = "satellite males", hline = 0, pts = xy(width, sat),
  lines = list(list(k = "wrong", lab = "lm", xy = xy(xs, predict(w, data.frame(width = xs)))),
               list(k = "right", lab = "Poisson GLM", xy = xy(xs, predict(r, data.frame(width = xs), type = "response"))))),
  nums = list(wmin = r3(min(predict(w, data.frame(width = xs)))), rr = r3(exp(coef(r)[2]))))

## nb vs poisson: overdispersed moths, no habitat effect
set.seed(24)
hab <- factor(rep(c("meadow", "forest"), each = 40)); m <- rnbinom(80, mu = 6, size = 0.8)
w <- glm(m ~ hab, family = poisson); r <- glm.nb(m ~ hab)
cw <- summary(w)$coef[2, ]; cr <- summary(r)$coef[2, ]
fp <- rowMeans(replicate(300, { mm <- rnbinom(80, mu = 6, size = .8); c(summary(glm(mm ~ hab, family = poisson))$coef[2, 4] < .05, summary(glm.nb(mm ~ hab))$coef[2, 4] < .05) }))
EX$nb <- list(plot = list(type = "est", xlab = "Ratio of moths, forest vs meadow (log scale)", log = TRUE, truth = 1,
  rows = list(rowx("Poisson GLM", ci(cw[1], cw[2]), "wrong"), rowx("Negative binomial GLM", ci(cr[1], cr[2]), "right"))),
  nums = list(disp = r3(sum(residuals(w, type = "pearson")^2)/df.residual(w)), fpw = round(100*fp[1]), fpr = round(100*fp[2])))

## zi: zero-inflated moth counts, bars of frequencies
set.seed(25)
n <- 300; off <- rbinom(n, 1, .35); m <- ifelse(off == 1, 0, rnbinom(n, mu = 5, size = 3))
w <- glmmTMB(m ~ 1, family = nbinom2); r <- glmmTMB(m ~ 1, ziformula = ~1, family = nbinom2)
k <- 0:12; obs <- sapply(k, function(i) mean(m == i))
mu_w <- exp(fixef(w)$cond[1]); th_w <- sigma(w); pw <- dnbinom(k, mu = mu_w, size = th_w)
mu_r <- exp(fixef(r)$cond[1]); th_r <- sigma(r); pz <- plogis(fixef(r)$zi[1]); pr <- (1-pz)*dnbinom(k, mu = mu_r, size = th_r) + pz*(k == 0)
EX$zi <- list(plot = list(type = "bars", xlab = "moths per trap-night", ylab = "share of trap-nights", cats = as.character(k),
  series = list(list(k = "obs", lab = "observed", v = r3(obs)), list(k = "wrong", lab = "NB predicts", v = r3(pw)), list(k = "right", lab = "zero-inflated NB predicts", v = r3(pr)))),
  nums = list(z = round(100*obs[1]), zw = round(100*pw[1]), zr = round(100*pr[1]), pi = round(100*pz), daic = round(AIC(w) - AIC(r), 1)))

## hurdle: seabirds, any at all? then how many
set.seed(26)
n <- 300; use <- rbinom(n, 1, .45); m <- ifelse(use == 1, { z <- rpois(n, 7); while (any(z == 0)) z[z == 0] <- rpois(sum(z == 0), 7); z }, 0)
w <- glm(m ~ 1, family = poisson); r <- glmmTMB(m ~ 1, ziformula = ~1, family = truncated_poisson)
k <- 0:16; obs <- sapply(k, function(i) mean(m == i)); pw <- dpois(k, exp(coef(w)))
lam <- exp(fixef(r)$cond[1]); p0 <- plogis(fixef(r)$zi[1]); pr <- ifelse(k == 0, p0, (1 - p0)*dpois(k, lam)/(1 - exp(-lam)))
EX$hurdle <- list(plot = list(type = "bars", xlab = "birds counted per cliff section", ylab = "share of sections", cats = as.character(k),
  series = list(list(k = "obs", lab = "observed", v = r3(obs)), list(k = "wrong", lab = "Poisson predicts", v = r3(pw)), list(k = "right", lab = "hurdle predicts", v = r3(pr)))),
  nums = list(z = round(100*obs[1]), zw = round(100*pw[1]), p0 = round(100*p0)))

## ztrunc: parasites only in infected fish
set.seed(27)
n <- 400; len <- runif(n, 10, 40); p <- rpois(n, exp(-1 + 0.06*len)); keep <- p > 0; L <- len[keep]; P <- p[keep]
w <- glm(P ~ L, family = poisson); r <- glmmTMB(P ~ L, family = truncated_poisson)
cw <- summary(w)$coef[2, 1:2]; cr <- summary(r)$coefficients$cond[2, 1:2]
EX$ztrunc <- list(plot = list(type = "est", xlab = "Parasite increase per cm of fish (log scale slope)", truth = 0.06,
  rows = list(row("Poisson GLM on infected fish", ci(cw[1], cw[2]), "wrong"), row("Zero-truncated Poisson", ci(cr[1], cr[2]), "right"))),
  nums = list(nfish = sum(keep), w = r3(cw[1]), r = r3(cr[1])))

## nmix by hand: 3 counts at 50 sites, p = 0.4
set.seed(28)
S <- 50; J <- 3; N <- rpois(S, 6); Y <- matrix(rbinom(S*J, rep(N, J), 0.4), S)
nll <- function(par) { lam <- exp(par[1]); p <- plogis(par[2]); -sum(sapply(1:S, function(i) { Ns <- max(Y[i, ]):80; log(sum(dpois(Ns, lam) * sapply(Ns, function(n) prod(dbinom(Y[i, ], n, p))))) })) }
o <- optim(c(log(5), 0), nll, hessian = TRUE); se <- sqrt(diag(solve(o$hessian)))
EX$nmix <- list(plot = list(type = "est", xlab = "Mean frogs per pond", truth = 6,
  rows = list(list(lab = "Mean of the highest count", est = r3(mean(apply(Y, 1, max))), k = "wrong"),
              rowx("N-mixture model", ci(o$par[1], se[1]), "right"))),
  nums = list(naive = r3(mean(apply(Y, 1, max))), est = r3(exp(o$par[1])), p = r3(plogis(o$par[2]))))

## distance: half-normal line transect by hand
set.seed(29)
L <- 20; W <- 0.2; D <- 100; Nt <- rpois(1, D*2*W*L); xd <- runif(Nt, 0, W); sig <- 0.07; det <- rbinom(Nt, 1, exp(-xd^2/(2*sig^2))) == 1; dd <- xd[det]
nll <- function(ls) { s <- exp(ls); mu <- s*sqrt(2*pi)*(pnorm(W/s) - .5); -sum(-dd^2/(2*s^2) - log(mu)) }
o <- optimize(nll, c(log(.01), log(1))); s <- exp(o$minimum); mu <- s*sqrt(2*pi)*(pnorm(W/s) - .5)
Dhat <- length(dd)/(2*mu*L); Dnaive <- length(dd)/(2*W*L)
EX$distance <- list(plot = list(type = "est", xlab = "Deer per km²", truth = 100,
  rows = list(list(lab = "Count ÷ strip area", est = r3(Dnaive), k = "wrong"), list(lab = "Distance sampling (half-normal)", est = r3(Dhat), k = "right"))),
  nums = list(n = length(dd), pa = round(100*mu/W), naive = round(Dnaive), est = round(Dhat)))

## dsm: counts per segment along depth, raw GAM vs GAM with offset area*p
set.seed(30)
nseg <- 300; depth <- runif(nseg, 0, 3000); dens <- exp(-1 + 1.5*exp(-((depth - 1200)/600)^2)); area <- 2; pdet <- 0.45
cnt <- rpois(nseg, dens*area*pdet)
dd <- data.frame(cnt, depth, offw = log(area), offr = log(area*pdet))
w <- gam(cnt ~ s(depth) + offset(offw), family = tw(), method = "REML", data = dd)
r <- gam(cnt ~ s(depth) + offset(offr), family = tw(), method = "REML", data = dd)
xs <- seq(0, 3000, length.out = 60); nd <- data.frame(depth = xs, offw = 0, offr = 0)
EX$dsm <- list(plot = list(type = "curve", xlab = "depth (m)", ylab = "dolphins per km²",
  lines = list(list(k = "wrong", lab = "GAM on raw counts", xy = xy(xs, predict(w, nd, type = "response"))), list(k = "right", lab = "DSM: offset = area × detection probability", xy = xy(xs, predict(r, nd, type = "response"))),
               list(k = "truth", lab = "true density", xy = xy(xs, exp(-1 + 1.5*exp(-((xs - 1200)/600)^2)))))),
  nums = list(p = pdet, peak_w = r3(max(predict(w, nd, type = "response"))), peak_r = r3(max(predict(r, nd, type = "response"))), peak_t = r3(max(exp(-1 + 1.5*exp(-((xs - 1200)/600)^2))))))

## logit vs lm on 0/1
set.seed(31)
n <- 150; wc <- runif(n, 100, 800); y <- rbinom(n, 1, plogis(-6 + 0.015*wc))
w <- lm(y ~ wc); r <- glm(y ~ wc, family = binomial); xs <- seqx(wc)
EX$logit <- list(plot = list(type = "curve", xlab = "water content (g/L)", ylab = "probability of presence", pts = xy(wc, y*0.96 + 0.02), hline = c(0, 1),
  lines = list(list(k = "wrong", lab = "lm on 0/1", xy = xy(xs, predict(w, data.frame(wc = xs)))), list(k = "right", lab = "logistic GLM", xy = xy(xs, predict(r, data.frame(wc = xs), type = "response"))))),
  nums = list(wmin = r3(min(predict(w, data.frame(wc = xs)))), wmax = r3(max(predict(w, data.frame(wc = xs))))))

## occ by hand: newts, 40 ponds, 3 visits
for (sd in 32:80) { set.seed(sd); S <- 100; J <- 3; z <- rbinom(S, 1, .6); Y <- matrix(rbinom(S*J, 1, rep(z, J)*0.35), S)
  nll0 <- function(par) { psi <- plogis(par[1]); p <- plogis(par[2]); d <- rowSums(Y); -sum(log(psi*p^d*(1-p)^(J-d) + (1-psi)*(d == 0))) }
  o0 <- optim(c(0, 0), nll0, hessian = TRUE); s0 <- sqrt(diag(solve(o0$hessian)))[1]; if (abs(plogis(o0$par[1]) - mean(z)) < 0.06) break }
set.seed(sd)
S <- 100; J <- 3; z <- rbinom(S, 1, .6); Y <- matrix(rbinom(S*J, 1, rep(z, J)*0.35), S)
nll <- function(par) { psi <- plogis(par[1]); p <- plogis(par[2]); d <- rowSums(Y); -sum(log(psi*p^d*(1-p)^(J-d) + (1-psi)*(d == 0))) }
o <- optim(c(0, 0), nll, hessian = TRUE); se <- sqrt(diag(solve(o$hessian))); naive <- mean(rowSums(Y) > 0)
pl <- function(v) r3(plogis(v))
EX$occ <- list(plot = list(type = "est", xlab = "Share of ponds with newts", truth = mean(z), xlim = c(0, 1),
  rows = list(list(lab = "Seen at least once (naive)", est = r3(naive), k = "wrong"), list(lab = "Occupancy model", est = pl(o$par[1]), lo = pl(o$par[1] - 1.96*se[1]), hi = pl(o$par[1] + 1.96*se[1]), k = "right"))),
  nums = list(naive = round(100*naive), est = round(100*plogis(o$par[1])), p = round(100*plogis(o$par[2])), truez = round(100*mean(z))))

## dynocc by hand: 2 seasons, apparent extinction inflated by missed detections
set.seed(33)
S <- 400; J <- 3; z1 <- rbinom(S, 1, .6); z2 <- ifelse(z1 == 1, rbinom(S, 1, 1 - .1), rbinom(S, 1, .2)); p <- .4
Y1 <- matrix(rbinom(S*J, 1, rep(z1, J)*p), S); Y2 <- matrix(rbinom(S*J, 1, rep(z2, J)*p), S)
nll <- function(par) { psi <- plogis(par[1]); gam <- plogis(par[2]); eps <- plogis(par[3]); pp <- plogis(par[4])
  d1 <- rowSums(Y1); d2 <- rowSums(Y2); l1 <- cbind(pp^d1*(1-pp)^(J-d1), d1 == 0); l2 <- cbind(pp^d2*(1-pp)^(J-d2), d2 == 0)
  # states: 1 occupied, 2 empty
  a1 <- cbind(psi*l1[, 1], (1-psi)*l1[, 2]); T <- matrix(c(1-eps, eps, gam, 1-gam), 2, byrow = TRUE)
  a2 <- (a1 %*% T) * l2; -sum(log(rowSums(a2))) }
o <- optim(c(0, -1, -1, 0), nll, hessian = TRUE); se <- sqrt(diag(solve(o$hessian)))
s1 <- rowSums(Y1) > 0; s2 <- rowSums(Y2) > 0; naive_eps <- mean(!s2[s1])
EX$dynocc <- list(plot = list(type = "est", xlab = "Local extinction rate between seasons", truth = 0.1, xlim = c(0, 1),
  rows = list(list(lab = "Seen in year 1, not in year 2 (naive)", est = r3(naive_eps), k = "wrong"),
              list(lab = "Dynamic occupancy model", est = pl(o$par[3]), lo = pl(o$par[3] - 1.96*se[3]), hi = pl(o$par[3] + 1.96*se[3]), k = "right"))),
  nums = list(naive = round(100*naive_eps), est = round(100*plogis(o$par[3]))))

## binprop: proportions with different n; lm leaves [0,1]
set.seed(34)
n <- 40; age <- runif(n, 0, 35); ins <- sample(c(3:8, 40:60), n, TRUE); occd <- rbinom(n, ins, plogis(-4.5 + 0.35*age))
w <- lm(I(occd/ins) ~ age); r <- glm(cbind(occd, ins - occd) ~ age, family = binomial); xs <- seqx(age)
EX$binprop <- list(plot = list(type = "curve", xlab = "forest age (years)", ylab = "share of nest boxes occupied", pts = xy(age, occd/ins), size = as.numeric(ins), hline = c(0, 1),
  lines = list(list(k = "wrong", lab = "lm on the raw shares", xy = xy(xs, predict(w, data.frame(age = xs)))), list(k = "right", lab = "binomial GLM, cbind(occupied, empty)", xy = xy(xs, predict(r, data.frame(age = xs), type = "response"))))),
  nums = list(wmin = r3(min(predict(w, data.frame(age = xs)))), wmax = r3(max(predict(w, data.frame(age = xs))))))

## beta: % cover vs grazing; lm goes negative
set.seed(35)
n <- 80; gz <- runif(n, 0, 10); mu <- plogis(1.5 - 0.6*gz); phi <- 15; cov <- rbeta(n, mu*phi, (1-mu)*phi)
w <- lm(cov ~ gz); r <- glmmTMB(cov ~ gz, family = beta_family()); xs <- seqx(gz)
EX$beta <- list(plot = list(type = "curve", xlab = "grazing (sheep per ha)", ylab = "plant cover (share)", pts = xy(gz, cov), hline = c(0, 1),
  lines = list(list(k = "wrong", lab = "lm", xy = xy(xs, predict(w, data.frame(gz = xs)))), list(k = "right", lab = "beta regression", xy = xy(xs, predict(r, data.frame(gz = xs), type = "response"))))),
  nums = list(wmin = r3(min(predict(w, data.frame(gz = xs))))))

## multinom: separate logits don't sum to 1
set.seed(36)
n <- 400; tmp <- runif(n, 0, 30); eta <- cbind(0, -2 + 0.15*tmp, 3 - 0.2*tmp); pr <- exp(eta)/rowSums(exp(eta))
hab <- factor(apply(pr, 1, function(p) sample(c("meadow", "forest", "wetland"), 1, prob = p)), levels = c("meadow", "forest", "wetland"))
r <- multinom(hab ~ tmp, trace = FALSE); xs <- seqx(tmp)
sep <- sapply(levels(hab), function(l) predict(glm(I(hab == l) ~ tmp + I(tmp^2), family = binomial), data.frame(tmp = xs), type = "response"))
sep2 <- sapply(levels(hab), function(l) predict(glm(I(hab == l) ~ tmp, family = binomial), data.frame(tmp = xs), type = "response"))
pm <- predict(r, data.frame(tmp = xs), type = "probs")
EX$multinom <- list(plot = list(type = "curve", xlab = "temperature (°C)", ylab = "probability", ylim = c(0, 1.3), hline = 1,
  lines = list(list(k = "wrong", lab = "three separate logistic GLMs, summed", xy = xy(xs, rowSums(sep2))),
               list(k = "right", lab = "multinomial: P(meadow)", xy = xy(xs, pm[, 1])), list(k = "right2", lab = "P(forest)", xy = xy(xs, pm[, 2])), list(k = "right3", lab = "P(wetland)", xy = xy(xs, pm[, 3])))),
  nums = list(maxsum = r3(max(rowSums(sep2))), minsum = r3(min(rowSums(sep2)))))

write_json(EX, "/tmp/ex/ex2.json", auto_unbox = TRUE, digits = NA)
for (k in names(EX)) cat(k, toJSON(EX[[k]]$nums, auto_unbox = TRUE), "\n")
