suppressPackageStartupMessages({library(jsonlite); library(MASS)}); options(warn = -1)
EX <- list()
r3 <- function(x) round(x, 3)

## scr: spatial capture-recapture by hand (half-normal, proximity traps, Poisson N)
set.seed(51)
tr <- expand.grid(x = seq(0, 3, by = 0.5), y = seq(0, 3, by = 0.5))       # 7 x 7 traps, 3 x 3 km grid
buf <- 2; D <- 4; g0 <- 0.2; sig <- 0.4; K <- 5
A <- (3 + 2*buf)^2; N <- rpois(1, D*A)
s <- cbind(runif(N, -buf, 3 + buf), runif(N, -buf, 3 + buf))
d2 <- function(a, b) outer(a[,1], b[,1], "-")^2 + outer(a[,2], b[,2], "-")^2
P <- g0 * exp(-d2(s, as.matrix(tr)) / (2*sig^2))
Y <- matrix(rbinom(length(P), K, P), nrow(P)); Y <- Y[rowSums(Y) > 0, , drop = FALSE]; n <- nrow(Y)
mk <- expand.grid(x = seq(-buf + 0.05, 3 + buf, by = 0.1), y = seq(-buf + 0.05, 3 + buf, by = 0.1)); a <- 0.01
DM <- d2(as.matrix(mk), as.matrix(tr))
nll <- function(th) {
  Dh <- exp(th[1]); gh <- plogis(th[2]); sh <- exp(th[3])
  p <- gh * exp(-DM / (2*sh^2))
  pdot <- 1 - exp(K * rowSums(log(1 - p)))
  lp <- Y %*% t(log(p)) + (K - Y) %*% t(log(1 - p))   # n x mask
  li <- log(rowSums(exp(lp)) * a)
  -(n*log(Dh) - Dh*a*sum(pdot) + sum(li))
}
o <- optim(c(log(2), qlogis(0.1), log(0.5)), nll, hessian = TRUE)
se <- sqrt(diag(solve(o$hessian)))[1]
Dh <- exp(o$par[1]); lo <- exp(o$par[1] - 1.96*se); hi <- exp(o$par[1] + 1.96*se)
# naive: animals caught / trap-grid area; ad hoc: grid + half mean max distance moved buffer
loc <- function(i) { j <- which(Y[i, ] > 0); as.matrix(tr[j, , drop = FALSE]) }
mmdm <- mean(sapply(1:n, function(i) { m <- loc(i); if (nrow(m) < 2) NA else max(sqrt(d2(m, m))) }), na.rm = TRUE)
Dgrid <- n / 9; Dmm <- n / (3 + mmdm)^2
EX$scr <- list(plot = list(type = "est", xlab = "Martens per km²", truth = D,
  rows = list(list(lab = "Animals caught ÷ trap-grid area", est = r3(Dgrid), k = "wrong"),
              list(lab = "Ad hoc: grid + ½ max distance moved", est = r3(Dmm), k = "wrong"),
              list(lab = "Spatial capture-recapture", est = r3(Dh), lo = r3(lo), hi = r3(hi), k = "right"))),
  nums = list(N = N, n = n, grid = round(Dgrid, 1), adhoc = round(Dmm, 1), est = round(Dh, 1), lo = round(lo, 1), hi = round(hi, 1),
              sig = round(exp(o$par[3]), 2), g0 = round(plogis(o$par[2]), 2)))

## mvglm: 30 species, grazed vs ungrazed; separate tests vs one community permutation test
set.seed(52)
S <- 30; np <- 40; grp <- rep(0:1, each = np/2)
base <- exp(rnorm(S, 1, 1))
simY <- function(eff) {
  u <- rnorm(np, 0, 0.4)                                  # plot effect shared by all species
  mu <- outer(exp(u), base) * exp(outer(grp, eff))
  matrix(rnbinom(np*S, mu = mu, size = 1.5), np)
}
lrsum <- function(Y, g) {   # sum over species of squared t statistics on log(y + 1): every species gets equal weight
  Z <- log(Y + 1); a <- Z[g == 0, , drop = FALSE]; b <- Z[g == 1, , drop = FALSE]
  t <- (colMeans(b) - colMeans(a)) / sqrt(apply(a, 2, var)/nrow(a) + apply(b, 2, var)/nrow(b) + 1e-9)
  sum(t^2)
}
one <- function(eff) {
  Y <- simY(eff)
  ps <- apply(Y, 2, function(y) { f <- try(glm.nb(y ~ factor(grp)), silent = TRUE); if (inherits(f, "try-error")) 1 else summary(f)$coefficients[2, 4] })
  obs <- lrsum(Y, grp); perm <- replicate(199, lrsum(Y, sample(grp)))
  pc <- (1 + sum(perm >= obs)) / 200
  c(sep = any(ps < 0.05), com = pc < 0.05, holm = any(p.adjust(ps, "holm") < 0.05))
}
nsim <- 100
r0 <- rowMeans(replicate(nsim, one(rep(0, S))))
eff <- rep(0, S); eff[1:3] <- log(3)
r1 <- rowMeans(replicate(nsim, one(eff)))
EX$mvglm <- list(plot = list(type = "bars", xlab = "", ylab = "% of studies claiming an effect",
  cats = list("no real effect", "3 species respond"),
  series = list(list(k = "wrong", lab = "30 separate tests (any p < 0.05)", v = round(100*c(r0["sep"], r1["sep"]))),
                list(k = "right", lab = "one community test", v = round(100*c(r0["com"], r1["com"]))))),
  nums = list(fpw = round(100*r0["sep"]), fpr = round(100*r0["com"]), pww = round(100*r1["sep"]), pwr = round(100*r1["com"]), holm = round(100*r1["holm"]), holm0 = round(100*r0["holm"])))

write_json(EX, "/tmp/ex/ex4.json", auto_unbox = TRUE, digits = NA)
for (k in names(EX)) cat(k, toJSON(EX[[k]]$nums, auto_unbox = TRUE), "\n")
