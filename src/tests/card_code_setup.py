# setup R code per card id; card code is appended from data.py
S = {}
S['lm'] = '''lagartos <- data.frame(comp = runif(40, 5, 15)); lagartos$peso <- 11.72 + 1.2*lagartos$comp + rnorm(40, 0, 2)
bio <- data.frame(nitrogen = factor(rep(c("ambient","enriched"), 20))); bio$biomass <- 200 + 40*(bio$nitrogen=="enriched") + rnorm(40,0,30)'''
S['gls'] = '''library(nlme); river <- data.frame(date = as.Date("2020-01-01") + 0:299, temp = rnorm(300, 15, 3), flow = rlnorm(300, 2, .3))
river$oxygen <- 9 - 0.1*river$temp + as.numeric(arima.sim(list(ar = .7), 300))'''
S['gamma'] = '''birds <- data.frame(log_area = rnorm(56, 2, 1.5), grazing = factor(sample(1:5, 56, TRUE)))
birds$abundance <- rgamma(56, shape = 5, rate = 5/exp(2 + .2*birds$log_area))'''
S['tweedie'] = '''library(mgcv); d <- data.frame(depth = runif(200, 0, 100)); d$biomass <- rTweedie(exp(1 + d$depth/50), p = 1.5, phi = 2)'''
S['qreg'] = '''library(quantreg); birds <- data.frame(food_index = runif(200), drought = factor(sample(c("no","yes"), 200, TRUE))); birds$mass_g <- 20 + 10*birds$food_index + rnorm(200, 0, 1 + 3*birds$food_index)'''
S['cens'] = '''water <- data.frame(site = factor(rep(c("A","B","C"), each = 30))); true <- rlnorm(90, log(0.3) + (water$site=="B"), 0.8)
water$detected <- as.numeric(true > 0.2); water$conc <- ifelse(water$detected == 1, true, 0.2)
d <- data.frame(habitat = factor(rep(c("open","forest"), 50))); t0 <- rexp(100, ifelse(d$habitat=="open", 1/20, 1/40)); d$died <- as.numeric(t0 < 60); d$days <- pmin(t0, 60)'''
S['gam'] = '''library(mgcv); birds <- data.frame(log_area = rnorm(80, 2, 1.5), grazing = factor(sample(1:5, 80, TRUE)))
birds$abundance <- rgamma(80, shape = 5, rate = 5/exp(2 + .3*sin(birds$log_area)))'''
S['lmm'] = '''library(lme4); d <- expand.grid(year = 1:6, plot = factor(1:36)); d$treatment <- factor(ifelse(as.numeric(d$plot) <= 18, "control", "thinned"))
d$height_gain <- 5 + .5*d$year + rnorm(36)[d$plot] + rnorm(nrow(d))
d$wetland <- factor(rep(1:36, each = 6)); d$restored <- rep(rbinom(36,1,.5), each = 6); d$water_depth <- rnorm(nrow(d))
d$present <- rbinom(nrow(d), 1, plogis(-0.5 + d$restored + 0.3*d$water_depth + rnorm(36)[d$wetland]))'''
S['gamm'] = '''library(mgcv); ponds <- expand.grid(week = 1:20, pond = factor(1:18)); ponds$nutrient <- rnorm(18)[ponds$pond]
ponds$chlorophyll <- 3 + sin(ponds$week/3) + ponds$nutrient + rnorm(18)[ponds$pond] + rnorm(nrow(ponds), 0, .3); ponds$site <- ponds$pond; ponds$y <- ponds$chlorophyll
d <- data.frame(time = 1:730); d$day_of_year <- (d$time - 1) %% 365 + 1; d$y <- sin(2*pi*d$day_of_year/365) + as.numeric(arima.sim(list(ar=.6), 730))'''
S['gee'] = S['lmm']
S['sglmm'] = '''library(mgcv); d <- data.frame(x = runif(200, 0, 100), y = runif(200, 0, 100), depth = runif(200)); d$count <- rnbinom(200, mu = exp(1 + d$depth + sin(d$x/20)), size = 2)'''
S['pois'] = '''crabs <- data.frame(width = runif(173, 21, 34)); crabs$satell <- rpois(173, exp(-3.3 + .16*crabs$width))'''
S['nb'] = '''library(glmmTMB); moth <- data.frame(site = factor(rep(1:20, each = 10)), habitat = factor(sample(c("a","b"), 200, TRUE)), temperature = rnorm(200, 15, 3))
moth$moths <- rnbinom(200, mu = exp(1 + .5*(moth$habitat=="b") + .05*(moth$temperature-15) + rnorm(20, 0, .3)[moth$site]), size = 1.5)
surveys <- data.frame(site = moth$site, habitat = moth$habitat, trap_nights = sample(1:10, 200, TRUE)); surveys$count <- rnbinom(200, mu = surveys$trap_nights*exp(0.2), size = 2)'''
S['zi'] = S['nb'] + '''\nmoth$moths[rbinom(200, 1, .3) == 1] <- 0'''
S['hurdle'] = S['zi']
S['ztrunc'] = '''library(glmmTMB); fish <- data.frame(length_cm = runif(150, 10, 40), habitat = factor(sample(c("lake","river"), 150, TRUE)))
p <- rnbinom(150, mu = exp(.5 + .05*fish$length_cm), size = 2); fish$parasites <- p; fish <- fish[fish$parasites > 0, ]'''
S['logit'] = '''mites <- data.frame(water_content = runif(70, 100, 800)); mites$present <- rbinom(70, 1, plogis(-2 + .006*mites$water_content))'''
S['binprop'] = '''boxes <- data.frame(habitat = factor(sample(c("oak","pine"), 40, TRUE)), inspected = sample(5:20, 40, TRUE)); boxes$occupied <- rbinom(40, boxes$inspected, .4)'''
S['multinom'] = '''birds <- data.frame(temperature = rnorm(300, 15, 4), altitude = runif(300, 0, 1500)); birds$parasite_type <- factor(sample(c("none","A","B","C"), 300, TRUE))'''
S['csr'] = '''library(spatstat); trees <- rpoispp(0.05, win = owin(c(0,100), c(0,100)))'''
S['ipp'] = '''library(spatstat); elev_im <- as.im(function(x,y) x/100, W = owin(c(0,100), c(0,100))); canopy_im <- as.im(function(x,y) y/100, W = owin(c(0,100), c(0,100)))
pp <- rpoispp(function(x,y) 0.02*exp(1.5*x/100 + y/100), win = owin(c(0,100), c(0,100))); trees <- data.frame(x_m = pp$x, y_m = pp$y)'''
S['lgcp'] = S['ipp'] + '''\ntree_ppp <- ppp(trees$x_m, trees$y_m, window = owin(c(0, 100), c(0, 100)))'''
S['arima'] = '''log_counts <- 5 + arima.sim(list(ar = .6), 40)'''
S['its'] = '''library(nlme); d <- data.frame(time = 1:60); d$after <- as.numeric(d$time > 30); d$time_since_event <- pmax(0, d$time - 30); d$y <- 10 + .1*d$time - 3*d$after + as.numeric(arima.sim(list(ar=.5), 60))'''
S['penal'] = '''library(glmnet); habitat <- as.data.frame(matrix(rnorm(200*10), 200)); habitat$occurrence <- rbinom(200, 1, plogis(habitat$V1 - habitat$V2)); habitat$spatial_block <- rep(1:10, each = 20)'''
S['pcareg'] = '''d <- data.frame(alt = runif(120, 0, 2000)); d$tmax <- 30 - d$alt/150 + rnorm(120); d$tmin <- 15 - d$alt/160 + rnorm(120); d$rain <- 500 + d$alt/3 + rnorm(120, 0, 50); d$frost_days <- rpois(120, d$alt/40)
d$forest <- runif(120); d$present <- rbinom(120, 1, plogis(-1 + d$alt/1000))'''
S['ordinal'] = '''d <- data.frame(grazing = factor(sample(c("no","yes"), 200, TRUE)), moisture = rnorm(200), site = factor(sample(1:20, 200, TRUE)))
d$cover <- cut(rnorm(200, -0.8*(d$grazing=="yes") + .5*d$moisture), c(-Inf, -1.5, -1, -.5, 0, .5, 1, Inf), labels = c("r", "+", "1", "2", "3", "4", "5"))
d$cover <- as.character(d$cover)'''
S['surv'] = '''nests <- data.frame(habitat = factor(rep(c("open","forest"), 60)), height = runif(120, 0, 5)); t0 <- rexp(120, ifelse(nests$habitat=="open", 1/15, 1/30)); nests$failed <- as.numeric(t0 < 28); nests$days <- pmin(t0, 28)'''
S['ml'] = '''train <- data.frame(present = rbinom(200, 1, .4), a = rnorm(200), b = rnorm(200))'''
S['ttest1'] = '''d <- data.frame(biomass = rnorm(30, 200, 60))'''
S['ttest2'] = S['lm'] + '''\nd <- bio'''
S['paired'] = '''library(lme4); d <- data.frame(before = rnorm(20, 10)); d$after <- d$before + rnorm(20, 1, .5)
long <- data.frame(unit = factor(rep(1:20, 2)), time = factor(rep(c("before","after"), each = 20)), y = c(d$before, d$after))'''
S['anova1'] = '''d <- data.frame(richness_f = factor(rep(c(1,4,9,16), each = 12))); d$biomass <- rnorm(48, 200 + 5*as.numeric(as.character(d$richness_f)), 30)'''
S['anova2'] = '''d <- expand.grid(rep = 1:10, CO2 = c("ambient","enriched"), nitrogen = c("ambient","enriched")); d$biomass <- rnorm(40, 200, 30)'''
S['ancova'] = S['anova2'] + '''\nd$log2_richness <- sample(0:4, 40, TRUE)'''
S['rmanova'] = '''library(lme4); bio <- expand.grid(year = 1:5, plot = 1:12, ring = factor(1:6)); bio$plot <- factor(paste(bio$ring, bio$plot)); bio$CO2 <- factor(ifelse(as.numeric(bio$ring) <= 3, "amb", "elev"))
bio$nitrogen <- factor(sample(c("amb","enr"), nrow(bio), TRUE)); bio$biomass <- rlnorm(nrow(bio), 5, .3)'''
S['slr'] = S['lm']
S['mlr'] = '''rodents <- data.frame(hindfoot_length = rnorm(300, 30, 5), species_id = factor(sample(c("DM","DO","DS","PP"), 300, TRUE)), sex = factor(sample(c("F","M"), 300, TRUE)), plot_type = factor(sample(c("Control","Exclosure"), 300, TRUE)), year_centered = sample(-10:10, 300, TRUE))
rodents$weight <- exp(2 + .05*rodents$hindfoot_length + rnorm(300, 0, .2))'''
S['cor'] = '''d <- data.frame(width = runif(100, 21, 34)); d$weight_kg <- 0.1*d$width + rnorm(100, 0, .3)'''
S['chisq'] = '''d <- data.frame(outcome = sample(c("success","fail"), 150, TRUE), habitat = sample(c("edge","core","scrub"), 150, TRUE))'''
S['ranks'] = '''d <- data.frame(group = factor(rep(c("a","b"), 20)), y = rexp(40))'''
# cards needing only part of the code (packages missing)
PART = {'sglmm': 1, 'ml': 1, 'sdm': 2}
