# Cross-package validation with bayesmeta, independent from custom quadrature.
library(bayesmeta)
d <- read.csv('data/trials.csv'); expected <- read.csv('results/Bayesian_validation.csv')
y <- log(d$hr); sigma <- (log(d$ci_high)-log(d$ci_low))/(2*qnorm(.975))
for (i in seq_len(nrow(expected))) {
  e <- expected[i,]; scale <- e$tau_prior_scale
  fit <- bayesmeta(y=y,sigma=sigma,mu.prior.mean=0,mu.prior.sd=e$mu_prior_sd,
                   tau.prior=function(t) ifelse(t>=0,2*dnorm(t,sd=scale),0),delta=.0001,epsilon=1e-10)
  got <- exp(fit$qposterior(mu.p=c(.5,.025,.975)))
  wanted <- c(e$median,e$low,e$high)
  stopifnot(max(abs(log(got)-log(wanted)))<1e-4)
  stopifnot(abs(fit$pposterior(mu=0)-e$p_any_benefit)<1e-4)
  within <- fit$pposterior(mu=log(1.1))-fit$pposterior(mu=log(.9))
  stopifnot(abs(within-e$p_within_10pct)<1e-4)
  margin <- uniroot(function(d) fit$pposterior(mu=log1p(d))-fit$pposterior(mu=log1p(-d))-.95,c(1e-8,.99999),tol=1e-8)$root
  stopifnot(abs(margin-e$minimum_95pct_symmetric_margin)<1e-4)
  prediction <- exp(fit$qposterior(theta.p=c(.025,.975),predict=TRUE))
  stopifnot(max(abs(log(prediction)-log(c(e$predictive_low,e$predictive_high))))<1e-4)
  cat('HN scale',scale,'mean-prior SD',e$mu_prior_sd,'PASS\n')
}
cat('bayesmeta',as.character(packageVersion('bayesmeta')),'\n')
