suppressPackageStartupMessages({library(jsonlite); library(MASS); library(mgcv)}); options(warn = -1)
EX <- list()
r3 <- function(x) round(x, 3)

## nmixopen: open-population (Dail-Madsen) N-mixture by hand. True population stable, detection falls over the years.
set.seed(61)
R <- 60; Tt <- 6; J <- 3; lam <- 5; om <- 0.8; gam <- 1; K <- 30
pt <- plogis(seq(qlogis(0.6), qlogis(0.3), length.out = Tt))
N <- matrix(0, R, Tt); N[, 1] <- rpois(R, lam)
for (t in 2:Tt) N[, t] <- rbinom(R, N[, t-1], om) + rpois(R, gam)
y <- array(NA, c(R, Tt, J)); for (t in 1:Tt) for (j in 1:J) y[, t, j] <- rbinom(R, N[, t], pt[t])
Ns <- 0:K
trans <- function(om, gam) {   # Tm[N_t + 1, N_t+1 + 1]: survivors + recruits
  Tm <- matrix(0, K + 1, K + 1)
  for (n in Ns) { s <- dbinom(0:n, n, om); for (m in Ns) { k <- 0:min(n, m); Tm[n + 1, m + 1] <- sum(s[k + 1] * dpois(m - k, gam)) } }
  Tm
}
nll <- function(th) {
  lam <- exp(th[1]); gam <- exp(th[2]); om <- plogis(th[3]); p <- plogis(th[4] + th[5]*(0:(Tt-1)))
  Tm <- trans(om, gam); ll <- 0
  for (i in 1:R) {
    ob <- sapply(1:Tt, function(t) apply(sapply(1:J, function(j) dbinom(y[i, t, j], Ns, p[t])), 1, prod))   # (K+1) x T
    a <- dpois(Ns, lam) * ob[, 1]; c <- sum(a); ll <- ll + log(c); a <- a / c
    for (t in 2:Tt) { a <- as.vector(a %*% Tm) * ob[, t]; c <- sum(a); ll <- ll + log(c); a <- a / c }
  }
  -ll
}
o <- optim(c(log(4), log(0.5), qlogis(0.7), 0, 0), nll, method = "BFGS", hessian = TRUE)
change <- function(th) { lam <- exp(th[1]); gam <- exp(th[2]); om <- plogis(th[3]); EN <- lam; for (t in 2:Tt) EN <- om*EN + gam; 100*(EN/lam - 1) }
draws <- mvrnorm(2000, o$par, solve(o$hessian)); ch <- apply(draws, 1, change)
d <- data.frame(count = as.vector(y), year = rep(rep(1:Tt, each = R), J))
g <- glm(count ~ year, family = poisson, data = d); gch <- 100*(exp(5*coef(g)[2]) - 1); gci <- 100*(exp(5*confint.default(g)[2, ]) - 1)
EX$nmixopen <- list(plot = list(type = "est", xlab = "Change in abundance, year 1 to 6 (%)", truth = 0,
  rows = list(list(lab = "Poisson GLM on raw counts", est = r3(gch), lo = r3(gci[1]), hi = r3(gci[2]), k = "wrong"),
              list(lab = "Multi-season N-mixture", est = r3(change(o$par)), lo = r3(quantile(ch, .025)), hi = r3(quantile(ch, .975)), k = "right"))),
  nums = list(glm = round(gch), glo = round(gci[1]), ghi = round(gci[2]), est = round(change(o$par)), lo = round(quantile(ch, .025)), hi = round(quantile(ch, .975)),
              p1 = round(plogis(o$par[4]), 2), p6 = round(plogis(o$par[4] + 5*o$par[5]), 2), om = round(plogis(o$par[3]), 2), gam = round(exp(o$par[2]), 1)))

## car: 100 municipalities on a grid, hare counts; forest cover has no effect, but both are patchy in space
set.seed(62)
side <- 10; n <- side^2; xy <- expand.grid(cx = 1:side, cy = 1:side); id <- factor(1:n)
nb <- lapply(1:n, function(i) which(abs(xy$cx - xy$cx[i]) + abs(xy$cy - xy$cy[i]) == 1)); names(nb) <- levels(id)
Dm <- as.matrix(dist(xy)); Cv <- exp(-Dm / 3); Lc <- t(chol(Cv))
one <- function() {
  phi <- 0.6 * as.vector(Lc %*% rnorm(n)); forest <- as.vector(Lc %*% rnorm(n))
  dd <- data.frame(id = id, forest = forest, hares = rpois(n, exp(1.5 + phi)))
  p1 <- summary(glm(hares ~ forest, family = poisson, data = dd))$coefficients[2, 4]
  p3 <- tryCatch(summary(glm.nb(hares ~ forest, data = dd))$coefficients[2, 4], error = function(e) 1)
  f2 <- gam(hares ~ forest + s(id, bs = "mrf", xt = list(nb = nb)), family = poisson, data = dd, method = "REML")
  p2 <- summary(f2)$p.table[2, 4]
  c(glm = p1 < 0.05, nb = p3 < 0.05, car = p2 < 0.05)
}
res <- rowMeans(replicate(200, one()))
EX$car <- list(plot = list(type = "bars", xlab = "", ylab = "% claiming an effect",
  cats = list("forest has no effect"),
  series = list(list(k = "wrong", lab = "Poisson GLM", v = list(round(100*res["glm"]))),
                list(k = "wrong", lab = "Negative binomial GLM", v = list(round(100*res["nb"]))),
                list(k = "right", lab = "CAR model (Markov random field)", v = list(round(100*res["car"]))))),
  nums = list(fpw = round(100*res["glm"]), fpnb = round(100*res["nb"]), fpr = round(100*res["car"])))

write_json(EX, "/tmp/ex/ex5.json", auto_unbox = TRUE, digits = NA)
for (k in names(EX)) cat(k, toJSON(EX[[k]]$nums, auto_unbox = TRUE), "\n")
