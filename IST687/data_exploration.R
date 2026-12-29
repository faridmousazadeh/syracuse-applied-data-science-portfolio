# Fresh portfolio examples: R summaries, resampling, JSON and visualization.
# Rscript data_exploration.R; optional packages jsonlite, ggplot2, maps.
set.seed(19)
data(quakes)
print(summary(quakes))
print(aggregate(mag ~ stations, quakes, mean))
# Independent synthetic company funding sample (not original course data).
funding_rounds <- sample(1:12, 1000, replace = TRUE)
for (n in c(5, 25, 100)) {
  boot <- replicate(2000, mean(sample(funding_rounds, n, replace = TRUE)))
  print(c(n = n, sd = sd(boot), quantile(boot, c(.025,.975))))
}
if (requireNamespace("jsonlite", quietly = TRUE)) {
  sample_json <- '{"records":[{"region":"North","count":125},{"region":"South","count":172}]}'
  print(jsonlite::fromJSON(sample_json)$records)
}
if (requireNamespace("ggplot2", quietly = TRUE) && requireNamespace("maps", quietly = TRUE)) {
  states <- data.frame(region = tolower(state.name), population = state.x77[, "Population"])
  outlines <- ggplot2::map_data("state")
  plot_data <- merge(outlines, states, by = "region", all.x = TRUE, sort = FALSE)
  plot_data <- plot_data[order(plot_data$order),]
  p <- ggplot2::ggplot(plot_data, ggplot2::aes(long, lat, group = group, fill = population)) +
    ggplot2::geom_polygon(colour = "white", linewidth = .15) +
    ggplot2::coord_quickmap() + ggplot2::theme_void() +
    ggplot2::labs(title = "Historical US state population", fill = "Thousands")
  print(p)
}
