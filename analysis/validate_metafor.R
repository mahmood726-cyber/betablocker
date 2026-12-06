# Independent package check. Run after python analysis/reanalyse.py.
library(metafor)
d <- read.csv('data/trials.csv')
y <- log(d$hr)
v <- ((log(d$ci_high)-log(d$ci_low))/(2*qnorm(.975)))^2
expected <- read.csv('results/HR_models.csv')
checks <- list(common=rma.uni(y,v,method='EE'),
               'REML-z'=rma.uni(y,v,method='REML',test='z'),
               'REML-HKSJ'=rma.uni(y,v,method='REML',test='knha'),
               'REML-mKH'=rma.uni(y,v,method='REML',test='adhoc'))
for (name in names(checks)) {
  r <- checks[[name]]; row <- expected[expected$model==name,]
  stopifnot(abs(as.numeric(r$b)-log(row$estimate))<1e-5,
            abs(r$ci.lb-log(row$low))<1e-5,
            abs(r$ci.ub-log(row$high))<1e-5,
            abs(r$tau2-row$tau2)<1e-5)
  cat(name,'PASS\n')
}
cat('metafor',as.character(packageVersion('metafor')),'\n')
