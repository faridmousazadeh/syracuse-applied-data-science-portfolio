# Portfolio example: simple evaluation with the public UCI Statlog German Credit dataset.
# Download german.data from https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data
# Usage: Rscript credit_risk.R /path/to/german.data
# Requires rpart; no private credit records are included.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1) stop("Supply the public german.data file")
dat <- read.table(args[1], header = FALSE, stringsAsFactors = TRUE)
if (ncol(dat) != 21) stop("Expected 20 features and 1 outcome")
names(dat)[21] <- "risk"
dat$risk <- factor(dat$risk, levels = c(1, 2), labels = c("good", "bad"))
set.seed(19)
idx <- unlist(lapply(split(seq_len(nrow(dat)), dat$risk),
  function(i) sample(i, floor(.8 * length(i)))))
train <- dat[idx, ]; test <- dat[-idx, ]
mod <- rpart::rpart(risk ~ ., data = train, method = "class")
prediction <- predict(mod, test, type = "class")
print(table(actual = test$risk, predicted = prediction))
print(mean(prediction == test$risk))
# Educational model only: not suitable for real lending decisions.
