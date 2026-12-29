# Portfolio demonstration of interactive WHO-style aggregate data exploration.
# Start with shiny::runApp("tb_dashboard"), then upload your own public aggregate CSV.
# A demo dataset is provided synthetically when no file is uploaded.
library(shiny)
library(ggplot2)
set.seed(19)
demo <- expand.grid(year = 2010:2023, region = c("A", "B", "C"))
demo$reported_cases <- round(runif(nrow(demo), 120, 350))
demo$estimated_population <- round(runif(nrow(demo), 10000, 40000))
demo$rate_per_100k <- 1e5 * demo$reported_cases / demo$estimated_population

ui <- fluidPage(
  titlePanel("Aggregate health indicators explorer"),
  sidebarLayout(
    sidebarPanel(fileInput("csv", "Public aggregate CSV", accept = ".csv"),
                 uiOutput("x_picker"), uiOutput("y_picker"), uiOutput("group_picker")),
    mainPanel(plotOutput("chart"), tableOutput("summary"),
              helpText("Synthetic demo data by default. No individual patient data."))
  )
)
server <- function(input, output, session) {
  dat <- reactive({
    if (is.null(input$csv)) return(demo)
    read.csv(input$csv$datapath, check.names = TRUE)
  })
  numeric_cols <- reactive(names(dat())[vapply(dat(), is.numeric, logical(1))])
  output$x_picker <- renderUI(selectInput("x", "Horizontal axis", numeric_cols()))
  output$y_picker <- renderUI(selectInput("y", "Vertical axis", numeric_cols(),
    selected = numeric_cols()[min(2, length(numeric_cols()))]))
  output$group_picker <- renderUI(selectInput("group", "Group (optional)",
    c("None", names(dat())[vapply(dat(), function(x) is.factor(x) || is.character(x), logical(1))])))
  output$chart <- renderPlot({
    req(input$x, input$y, input$group)
    validate(need(length(numeric_cols()) >= 2, "Upload at least two numeric columns."))
    p <- ggplot(dat(), aes(x = .data[[input$x]], y = .data[[input$y]]))
    if (input$group != "None") p <- p + aes(colour = .data[[input$group]])
    p + geom_point(alpha = .75) + theme_minimal() + labs(x = input$x, y = input$y)
  })
  output$summary <- renderTable({
    data.frame(variable = numeric_cols(),
      nonmissing = vapply(dat()[numeric_cols()], function(x) sum(!is.na(x)), integer(1)))
  })
}
shinyApp(ui, server)
