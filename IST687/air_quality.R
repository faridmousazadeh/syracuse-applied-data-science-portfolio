# Portfolio example: compare simple and multiple regression on the public R airquality dataset.
# Run: Rscript air_quality.R
set.seed(19)
data(airquality)
complete <- na.omit(airquality[, c("Ozone", "Solar.R", "Wind", "Temp")])
train_index <- sample(seq_len(nrow(complete)), floor(.8 * nrow(complete)))
train <- complete[train_index, ]
test <- complete[-train_index, ]
simple <- lm(Ozone ~ Wind, data = train)
multiple <- lm(Ozone ~ Solar.R + Wind + Temp, data = train)
score <- function(model) {
  errors <- test$Ozone - predict(model, newdata = test)
  c(MAE = mean(abs(errors)), RMSE = sqrt(mean(errors^2)))
}
print(rbind(simple = score(simple), multiple = score(multiple)))
print(summary(multiple))
# Associations need not be causal; the small dataset is illustrative.
