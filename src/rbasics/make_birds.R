# Makes the made-up practice dataset birds.csv used by the R Basics lessons.
# 30 survey sites: habitat, tree cover (%), birds counted, woodpecker seen (1) or not (0).
# Two tree-cover values are set to NA on purpose (lesson 3 is about missing values).
# Run from this folder: Rscript make_birds.R   (R 4.3.3 gives the file in this folder)
set.seed(1)
n <- 30
habitat <- sample(rep(c("forest", "farmland", "town"), each = 10))
trees <- round(ifelse(habitat == "forest", runif(n, 55, 95),
               ifelse(habitat == "farmland", runif(n, 5, 40), runif(n, 5, 35))))
mu <- exp(1.5 + 0.022 * trees + ifelse(habitat == "town", -0.3, 0))
birds <- rpois(n, mu)
woodpecker <- rbinom(n, 1, plogis(-3.5 + 0.06 * trees))
d <- data.frame(site = sprintf("S%02d", 1:n), habitat, trees, birds, woodpecker)
d$trees[c(8, 23)] <- NA
write.csv(d, "birds.csv", row.names = FALSE, quote = FALSE)
