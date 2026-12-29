# Fresh portfolio demonstrations of statistical techniques; no original assessment solutions.
# Run: Rscript statistical_workflows.R [optional public VIX CSV with Date and VIX_Close columns]
set.seed(19)
# Probability and sampling distributions
flips <- rbinom(15000, size = 10, prob = .5)
print(prop.table(table(flips)))
data(airquality)
temp <- na.omit(airquality$Temp)
boot_means <- replicate(3000, mean(sample(temp, size = length(temp), replace = TRUE)))
print(quantile(boot_means, c(.025, .975)))
# Group comparison and correlation (public example data)
data(iris)
print(t.test(Sepal.Length ~ Species, subset(iris, Species != "virginica")))
print(summary(aov(Sepal.Length ~ Species, iris)))
print(cor.test(iris$Sepal.Length, iris$Petal.Length))
data(UCBAdmissions)
print(chisq.test(apply(UCBAdmissions, c(1, 2), sum)))
# Multiple and logistic regression, with regression diagnostics
data(mtcars)
fit <- lm(mpg ~ wt + hp, mtcars)
print(summary(fit))
binary_fit <- glm(am ~ wt + mpg, mtcars, family = binomial())
print(summary(binary_fit))
print(exp(coef(binary_fit)))
# Bayesian model comparison, if BayesFactor is installed.
if (requireNamespace("BayesFactor", quietly = TRUE)) {
  print(BayesFactor::anovaBF(Sepal.Length ~ Species, data = iris))
}
# Repeated observations from the public R ToothGrowth dataset are not paired;
# use synthetic repeated measures to demonstrate a within-subject model.
subjects <- factor(rep(seq_len(25), each = 3))
condition <- factor(rep(c("A", "B", "C"), 25))
subject_effect <- rep(rnorm(25, 0, 3), each = 3)
response <- 10 + as.numeric(condition) + subject_effect + rnorm(75)
repeated <- data.frame(subjects, condition, response)
print(summary(aov(response ~ condition + Error(subjects/condition), repeated)))
# Optional PELT change points, descriptive rather than a trading model.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) == 1 && requireNamespace("changepoint", quietly = TRUE)) {
  vix <- read.csv(args[1])
  vix <- vix[order(as.Date(vix$Date)), ]
  z <- diff(log(vix$VIX_Close))
  z <- z[is.finite(z)]
  seg <- changepoint::cpt.meanvar(z, method = "PELT", penalty = "MBIC")
  print(changepoint::cpts(seg))
}
