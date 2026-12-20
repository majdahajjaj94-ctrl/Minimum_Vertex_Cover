# ============================================================
# 1. IMPORTATION DES PACKAGES
# ============================================================

if (Sys.info()[["sysname"]] == "Windows") {
  Sys.setenv(
    RETICULATE_PYTHON = "C:/Users/admin/AppData/Local/Programs/Python/PYTHON~1/python.exe"
  )
}
library(shiny)
library(ggplot2)
library(DT)
library(dplyr)
library(plotly)
library(reticulate)

# ============================================================
# 2. CHARGEMENT DES RESULTATS CSV
# ============================================================

results_d1 <- read.csv(
  "results/tables/evaluation_summary.csv",
  stringsAsFactors = FALSE
)

results_d2 <- read.csv(
  "results/tables/dataset2_evaluation_summary.csv",
  stringsAsFactors = FALSE
)

experiments_d1 <- read.csv(
  "results/tables/experiments_results.csv",
  stringsAsFactors = FALSE
)

experiments_d2 <- read.csv(
  "results/tables/dataset2_experiments_results.csv",
  stringsAsFactors = FALSE
)

# ============================================================
# 3. INTEGRATION PYTHON AVEC RETICULATE
# ============================================================

graph_loader <- import_from_path(
  "graph_loader",
  path = "src"
)

graph_analysis <- import_from_path(
  "graph_analysis",
  path = "src"
)

graph1 <- graph_loader$load_graph(
  "data/raw/dataset1.mis"
)

graph2 <- graph_loader$load_graph(
  "data/raw/dataset2.dim"
)

analysis1 <- graph_analysis$analyze_graph(graph1)
analysis2 <- graph_analysis$analyze_graph(graph2)

cat("Integration Python-R reussie !\n")

# ============================================================
# 4. INFORMATIONS DES DATASETS
# ============================================================

optimal_d1 <- 420
optimal_d2 <- 24

graph_info <- data.frame(
  Critere = c(
    "Nombre de sommets",
    "Nombre d'aretes",
    "Densite du graphe (%)",
    "Solution optimale"
  ),
  `Dataset 1` = c(
    450,
    17827,
    100 * 17827 / choose(450, 2),
    optimal_d1
  ),
  `Dataset 2` = c(
    47,
    236,
    100 * 236 / choose(47, 2),
    optimal_d2
  ),
  check.names = FALSE
)

# ============================================================
# 5. PREPARATION DES EXPERIENCES
# ============================================================

prepare_experiments <- function(df, dataset_name) {
  
  df <- as.data.frame(df)
  
  required_cols <- c(
    "Algorithm",
    "Solution_Size",
    "Execution_Time"
  )
  
  missing_cols <- setdiff(required_cols, names(df))
  
  if (length(missing_cols) > 0) {
    stop(
      paste(
        "Colonnes manquantes dans",
        dataset_name,
        ":",
        paste(missing_cols, collapse = ", ")
      )
    )
  }
  
  df$Solution_Size <- as.numeric(df$Solution_Size)
  df$Execution_Time <- as.numeric(df$Execution_Time)
  
  df$Dataset <- dataset_name
  
  if ("Is_Valid" %in% names(df)) {
    
    valid_values <- tolower(
      trimws(as.character(df$Is_Valid))
    )
    
    df <- df[
      valid_values %in% c("true", "t", "1", "yes", "oui"),
      ,
      drop = FALSE
    ]
  }
  
  df <- df[
    !is.na(df$Algorithm) &
      is.finite(df$Solution_Size) &
      is.finite(df$Execution_Time),
    ,
    drop = FALSE
  ]
  
  df
}

experiments_all <- bind_rows(
  prepare_experiments(experiments_d1, "Dataset 1"),
  prepare_experiments(experiments_d2, "Dataset 2")
)

# ============================================================
# 6. STATISTIQUES DE STABILITE
# ============================================================

stability_summary <- experiments_all %>%
  group_by(Dataset, Algorithm) %>%
  summarise(
    Nombre_executions = n(),
    Meilleure_solution = min(Solution_Size),
    Solution_moyenne = mean(Solution_Size),
    Pire_solution = max(Solution_Size),
    Ecart_type_solution = ifelse(
      n() > 1,
      sd(Solution_Size),
      0
    ),
    Temps_moyen = mean(Execution_Time),
    .groups = "drop"
  )

# ============================================================
# 7. CSS
# ============================================================

dashboard_css <- "

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --navy-900: #1a0b3b;
  --navy-800: #2a1262;
  --navy-700: #4c1d95;
  --navy-header: #2e1a5c;
  --blue: #7c3aed;
  --blue-soft: #f0e9ff;
  --green: #d946ef;
  --green-soft: #fbe8ff;
  --orange: #f59e0b;
  --orange-soft: #fff4de;
  --pink: #ec4899;
  --bg: #f5f2fb;
  --card: #ffffff;
  --text: #2a1f4d;
  --muted: #8f86ad;
  --border: #ebe5f7;
  --shadow: 0 2px 6px rgba(60,30,120,.05),
            0 8px 24px rgba(60,30,120,.08);
}

html, body {
  background: var(--bg) !important;
  font-family: 'Inter', 'Segoe UI', Arial, sans-serif !important;
  color: var(--text);
}

body {
  padding: 0 !important;
  margin: 0 !important;
}

.container-fluid {
  padding: 0 !important;
}

.mvc-sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: 250px;
  z-index: 100;
  background: linear-gradient(180deg,
    var(--navy-900),
    var(--navy-800) 60%,
    var(--navy-700));
  color: #ddd3f5;
  display: flex;
  flex-direction: column;
  padding: 22px 16px;
  box-shadow: 4px 0 24px rgba(26,11,59,.22);
}

.mvc-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 8px 22px;
  border-bottom: 1px solid rgba(255,255,255,.08);
}

.mvc-brand-logo {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg,#8b5cf6,#d946ef);
  color: white;
  font-weight: 800;
  font-size: 15px;
}

.mvc-brand-title {
  color: white;
  font-weight: 700;
  font-size: 15px;
}

.mvc-brand-sub {
  color: #a99bd0;
  font-size: 11px;
  margin-top: 2px;
}

.mvc-nav-label {
  font-size: 10.5px;
  letter-spacing: 1.2px;
  text-transform: uppercase;
  color: #8b7bbd;
  margin: 22px 10px 10px;
  font-weight: 600;
}

.mvc-nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 14px;
  margin-bottom: 4px;
  border-radius: 10px;
  color: #cdbff0;
  font-size: 13.5px;
  cursor: pointer;
  text-decoration: none !important;
}

.mvc-nav-item:hover {
  background: rgba(255,255,255,.07);
  color: white;
}

.mvc-nav-item.active {
  background: linear-gradient(90deg,#8b5cf6,#d946ef);
  color: white;
}

.mvc-side-card {
  margin-top: auto;
  border-radius: 14px;
  padding: 16px;
  color: white;
  background: linear-gradient(135deg,#f59e0b,#f97316);
}

.mvc-side-card b {
  display: block;
  font-size: 13.5px;
  margin-bottom: 4px;
}

.mvc-side-card span {
  font-size: 11.5px;
}

.mvc-main {
  margin-left: 250px;
  padding: 0 30px 40px;
  min-height: 100vh;
}

.mvc-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 0 18px;
}

.mvc-topbar h1 {
  margin: 0;
  font-size: 22px;
  font-weight: 800;
  color: var(--navy-header);
}

.mvc-topbar p {
  margin: 3px 0 0;
  font-size: 12.5px;
  color: var(--muted);
}

.mvc-badge {
  background: white;
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 8px 16px;
  font-size: 12px;
  font-weight: 600;
  color: var(--navy-700);
  box-shadow: var(--shadow);
}

#main_nav {
  display: none !important;
}

.tab-content {
  padding: 0 !important;
  border: 0 !important;
  background: transparent !important;
}

.mvc-section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 6px 0 14px;
  font-size: 13px;
  font-weight: 700;
  color: var(--navy-header);
  text-transform: uppercase;
  letter-spacing: .9px;
}

.mvc-section-title:before {
  content: '';
  width: 4px;
  height: 16px;
  border-radius: 4px;
  background: var(--blue);
}

.mvc-section-title.s2:before {
  background: var(--orange);
}

.mvc-intro {
  background: linear-gradient(120deg,#5b21b6,#7c3aed 55%,#a78bfa);
  color: white;
  border-radius: 16px;
  padding: 24px 28px;
  margin-bottom: 26px;
  box-shadow: 0 12px 28px rgba(109,40,217,.3);
}

.mvc-intro h3 {
  margin: 0 0 6px;
  font-weight: 800;
  font-size: 19px;
  color: white;
}

.mvc-intro p {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.55;
}

.mvc-kpi-grid {
  display: grid;
  grid-template-columns: repeat(3,minmax(0,1fr));
  gap: 18px;
  margin-bottom: 26px;
}

.mvc-kpi {
  background: white;
  border-radius: 14px;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  overflow: hidden;
}

.mvc-kpi-head {
  background: var(--navy-header);
  color: white;
  padding: 9px 16px;
  font-size: 10.5px;
  font-weight: 700;
  text-transform: uppercase;
}

.mvc-kpi-body {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px;
}

.mvc-kpi-value {
  font-size: 32px;
  font-weight: 800;
  color: var(--navy-header);
}

.mvc-kpi-icon {
  width: 50px;
  height: 50px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.ic-blue { background: #f0e9ff; color: #7c3aed; }
.ic-green { background: #fbe8ff; color: #d946ef; }
.ic-orange { background: #fff4de; color: #f59e0b; }

.mvc-kpi.k-blue { border-bottom: 3px solid #7c3aed; }
.mvc-kpi.k-green { border-bottom: 3px solid #d946ef; }
.mvc-kpi.k-orange { border-bottom: 3px solid #f59e0b; }

.mvc-card {
  background: white;
  border-radius: 14px;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  overflow: hidden;
  margin-bottom: 22px;
}

.mvc-card-head {
  background: var(--navy-header);
  color: white;
  padding: 11px 18px;
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  display: flex;
  justify-content: space-between;
}

.mvc-card-body {
  padding: 14px 16px 10px;
}

.mvc-grid-2 {
  display: grid;
  grid-template-columns: repeat(2,minmax(0,1fr));
  gap: 22px;
  margin-bottom: 22px;
}

.mvc-grid-2 .mvc-card {
  margin-bottom: 0;
}

.mvc-toolbar {
  background: white;
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  padding: 14px 20px;
  margin-bottom: 22px;
}

.mvc-toolbar .form-group {
  margin: 0 !important;
}

.mvc-toolbar label {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--navy-header);
}

.mvc-toolbar select {
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  padding: 9px 14px !important;
}

.dataTables_wrapper {
  font-size: 12.5px;
  color: var(--text);
  padding: 6px 4px;
}

table.dataTable thead th {
  background: #f6f2ff;
  color: var(--navy-header);
  font-weight: 700;
  font-size: 11.5px;
  text-transform: uppercase;
  border-bottom: 2px solid var(--border) !important;
}

table.dataTable tbody td {
  border-top: 1px solid #f0ebfa !important;
  padding: 9px 12px;
}

@media(max-width:1000px) {
  .mvc-sidebar {
    position: relative;
    width: 100%;
    flex-direction: row;
    flex-wrap: wrap;
  }

  .mvc-nav-label,
  .mvc-side-card {
    display: none;
  }

  .mvc-main {
    margin-left: 0;
    padding: 0 14px 30px;
  }

  .mvc-kpi-grid,
  .mvc-grid-2 {
    grid-template-columns: 1fr;
  }
}

"

# ============================================================
# 8. NAVIGATION JAVASCRIPT
# ============================================================

nav_js <- "
$(document).on('click', '.mvc-nav-item', function() {
  var target = $(this).data('tab');

  $('#main_nav a[data-value=\"' + target + '\"]').trigger('click');

  $('.mvc-nav-item').removeClass('active');
  $(this).addClass('active');

  window.scrollTo({
    top: 0,
    behavior: 'smooth'
  });
});
"

# ============================================================
# 9. COMPOSANTS D'AFFICHAGE
# ============================================================

nav_item <- function(label, icon_name, active = FALSE) {
  
  tags$a(
    class = paste(
      "mvc-nav-item",
      if (active) "active"
    ),
    `data-tab` = label,
    icon(icon_name),
    label
  )
}

kpi_card <- function(title, value, icon_name, color) {
  
  tags$div(
    class = paste("mvc-kpi", paste0("k-", color)),
    
    tags$div(
      class = "mvc-kpi-head",
      title
    ),
    
    tags$div(
      class = "mvc-kpi-body",
      
      tags$div(
        class = "mvc-kpi-value",
        value
      ),
      
      tags$div(
        class = paste("mvc-kpi-icon", paste0("ic-", color)),
        icon(icon_name)
      )
    )
  )
}

dash_card <- function(title, icon_name, ...) {
  
  tags$div(
    class = "mvc-card",
    
    tags$div(
      class = "mvc-card-head",
      title,
      icon(icon_name)
    ),
    
    tags$div(
      class = "mvc-card-body",
      ...
    )
  )
}

# ============================================================
# 10. INTERFACE UTILISATEUR
# ============================================================

ui <- fluidPage(
  
  title = "Minimum Vertex Cover - Dashboard",
  
  tags$head(
    tags$style(HTML(dashboard_css)),
    tags$script(HTML(nav_js))
  ),
  
  tags$div(
    class = "mvc-sidebar",
    
    tags$div(
      class = "mvc-brand",
      
      tags$div(
        class = "mvc-brand-logo",
        "MVC"
      ),
      
      tags$div(
        tags$div(
          class = "mvc-brand-title",
          "Vertex Cover"
        ),
        
        tags$div(
          class = "mvc-brand-sub",
          "Dashboard d'analyse"
        )
      )
    ),
    
    tags$div(
      class = "mvc-nav-label",
      "Navigation"
    ),
    
    nav_item("Vue générale", "home", TRUE),
    nav_item("Comparaison", "chart-bar"),
    nav_item("Expériences", "flask"),
    nav_item("Comparaison des datasets", "layer-group"),
    nav_item("Passage à l'échelle", "chart-line"),
    
    tags$div(
      class = "mvc-side-card",
      tags$b("Minimum Vertex Cover"),
      tags$span("Comparaison des algorithmes d'optimisation")
    )
  ),
  
  tags$div(
    class = "mvc-main",
    
    tags$div(
      class = "mvc-topbar",
      
      tags$div(
        tags$h1("Minimum Vertex Cover - Dashboard"),
        tags$p("Analyse et comparaison des performances des algorithmes")
      ),
      
      tags$div(
        class = "mvc-badge",
        icon("circle"),
        "Dashboard actif"
      )
    ),
    
    tabsetPanel(
      id = "main_nav",
      
      # ======================================================
      # ONGLET 1 : VUE GENERALE
      # ======================================================
      
      tabPanel(
        "Vue générale",
        
        tags$div(
          class = "mvc-intro",
          h3("Présentation du projet"),
          p(
            "Ce dashboard permet d'analyser et de comparer ",
            "les performances des algorithmes de Minimum Vertex Cover."
          )
        ),
        
        tags$div(
          class = "mvc-section-title",
          "Dataset 1"
        ),
        
        tags$div(
          class = "mvc-kpi-grid",
          
          kpi_card("Nombre de sommets", "450", "circle", "blue"),
          kpi_card("Nombre d'arêtes", "17 827", "link", "green"),
          kpi_card("Solution optimale", "420", "bullseye", "orange")
        ),
        
        tags$div(
          class = "mvc-section-title s2",
          "Dataset 2"
        ),
        
        tags$div(
          class = "mvc-kpi-grid",
          
          kpi_card("Nombre de sommets", "47", "circle", "blue"),
          kpi_card("Nombre d'arêtes", "236", "link", "green"),
          kpi_card("Solution optimale", "24", "bullseye", "orange")
        )
      ),
      
      # ======================================================
      # ONGLET 2 : COMPARAISON
      # ======================================================
      
      tabPanel(
        "Comparaison",
        
        tags$div(
          class = "mvc-toolbar",
          
          selectInput(
            "dataset",
            "Choisir un dataset :",
            choices = c("Dataset 1", "Dataset 2"),
            selected = "Dataset 1"
          )
        ),
        
        tags$div(
          class = "mvc-grid-2",
          
          dash_card(
            "Comparaison des tailles des solutions",
            "chart-bar",
            plotlyOutput("solution_plot", height = "400px")
          ),
          
          dash_card(
            "Comparaison des temps d'exécution",
            "chart-line",
            plotlyOutput("time_plot", height = "400px")
          )
        ),
        
        dash_card(
          "Comparaison de l'écart à l'optimum",
          "bullseye",
          plotlyOutput("gap_plot", height = "400px")
        )
      ),
      
      # ======================================================
      # ONGLET 3 : EXPERIENCES
      # ======================================================
      
      tabPanel(
        "Expériences",
        
        tags$div(
          class = "mvc-toolbar",
          
          selectInput(
            "experiment_dataset",
            "Choisir un dataset :",
            choices = c("Dataset 1", "Dataset 2"),
            selected = "Dataset 1"
          )
        ),
        
        dash_card(
          "Résultats des expériences",
          "table",
          DTOutput("experiments_table")
        )
      ),
      
      # ======================================================
      # ONGLET 4 : COMPARAISON DES DATASETS
      # ======================================================
      
      tabPanel(
        "Comparaison des datasets",
        
        tags$div(
          class = "mvc-grid-2",
          
          dash_card(
            "Comparaison des tailles des solutions",
            "chart-bar",
            plotlyOutput("dataset_solution_plot", height = "400px")
          ),
          
          dash_card(
            "Comparaison des temps d'exécution",
            "chart-line",
            plotlyOutput("dataset_time_plot", height = "400px")
          )
        ),
        
        dash_card(
          "Comparaison de l'écart à l'optimum",
          "bullseye",
          plotlyOutput("dataset_gap_plot", height = "400px")
        )
      ),
      
      # ======================================================
      # ONGLET 5 : PASSAGE A L'ECHELLE
      # ======================================================
      
      tabPanel(
        "Passage à l'échelle",
        
        tags$div(
          class = "mvc-intro",
          
          h3("Analyse du passage à l'échelle"),
          
          p(
            "Cette section compare les caractéristiques des deux graphes, ",
            "les performances des algorithmes et la stabilité des résultats ",
            "obtenus lors des différentes exécutions."
          )
        ),
        
        dash_card(
          "Comparaison des caractéristiques des graphes",
          "table",
          DTOutput("graph_info_table")
        ),
        
        dash_card(
          "Comparaison des performances : Dataset 1 / Dataset 2",
          "table",
          DTOutput("scalability_table")
        ),
        
        dash_card(
          "Stabilité des solutions selon les exécutions",
          "table",
          DTOutput("stability_table")
        ),
        
        tags$div(
          class = "mvc-grid-2",
          
          dash_card(
            "Temps moyen d'exécution (échelle logarithmique)",
            "chart-line",
            plotlyOutput("scalability_time_plot", height = "420px")
          ),
          
          dash_card(
            "Taille des meilleures solutions",
            "chart-bar",
            plotlyOutput("scalability_solution_plot", height = "420px")
          )
        ),
        
        dash_card(
          "Variabilité des solutions entre les exécutions",
          "chart-area",
          plotlyOutput("stability_plot", height = "430px")
        ),
        
        dash_card(
          "Comparaison de l'écart à l'optimum",
          "bullseye",
          plotlyOutput("scalability_gap_plot", height = "400px")
        )
      )
    )
  )
)

# ============================================================
# 11. SERVEUR SHINY
# ============================================================

server <- function(input, output, session) {
  
  # ----------------------------------------------------------
  # SELECTION DES RESULTATS
  # ----------------------------------------------------------
  
  selected_results <- reactive({
    
    req(input$dataset)
    
    if (input$dataset == "Dataset 1") {
      results_d1
    } else {
      results_d2
    }
  })
  
  selected_experiments <- reactive({
    
    req(input$experiment_dataset)
    
    if (input$experiment_dataset == "Dataset 1") {
      experiments_d1
    } else {
      experiments_d2
    }
  })
  
  # ----------------------------------------------------------
  # COMPARAISON ENTRE LES DEUX DATASETS
  # IMPORTANT : DEFINITION AVANT LES GRAPHIQUES
  # ----------------------------------------------------------
  
  dataset_comparison <- reactive({
    
    df1 <- results_d1 %>%
      transmute(
        Algorithm,
        Best_Solution,
        Average_Execution_Time,
        Gap_Percentage,
        Dataset = "Dataset 1"
      )
    
    df2 <- results_d2 %>%
      transmute(
        Algorithm,
        Best_Solution,
        Average_Execution_Time,
        Gap_Percentage,
        Dataset = "Dataset 2"
      )
    
    bind_rows(df1, df2)
  })
  
  # ----------------------------------------------------------
  # DONNEES DE PASSAGE A L'ECHELLE
  # ----------------------------------------------------------
  
  scalability_data <- reactive({
    
    bind_rows(
      results_d1 %>%
        mutate(
          Dataset = "Dataset 1",
          Vertices = 450,
          Edges = 17827,
          Optimal_Solution = optimal_d1
        ),
      
      results_d2 %>%
        mutate(
          Dataset = "Dataset 2",
          Vertices = 47,
          Edges = 236,
          Optimal_Solution = optimal_d2
        )
    )
  })
  
  # ==========================================================
  # GRAPHIQUE 1 : TAILLE DES SOLUTIONS
  # ==========================================================
  
  output$solution_plot <- renderPlotly({
    
    df <- selected_results()
    
    optimal_value <- if (input$dataset == "Dataset 1") {
      optimal_d1
    } else {
      optimal_d2
    }
    
    lo <- min(df$Best_Solution, optimal_value, na.rm = TRUE)
    hi <- max(df$Best_Solution, optimal_value, na.rm = TRUE)
    pad <- max(1, (hi - lo) * 0.3)
    
    p <- ggplot(
      df,
      aes(
        x = reorder(Algorithm, Best_Solution),
        y = Best_Solution
      )
    ) +
      geom_point(color = "#7C3AED", size = 4) +
      geom_hline(
        yintercept = optimal_value,
        linetype = "dashed",
        color = "#F59E0B"
      ) +
      scale_y_continuous(
        limits = c(lo - pad, hi + pad)
      ) +
      labs(
        title = "Taille des meilleures solutions",
        x = "Algorithmes",
        y = "Taille de la solution"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # GRAPHIQUE 2 : TEMPS D'EXECUTION
  # ==========================================================
  
  output$time_plot <- renderPlotly({
    
    df <- selected_results()
    
    p <- ggplot(
      df,
      aes(
        x = reorder(Algorithm, Average_Execution_Time),
        y = Average_Execution_Time
      )
    ) +
      geom_col(fill = "#C026D3", width = 0.7) +
      labs(
        title = "Temps moyen d'exécution",
        x = "Algorithmes",
        y = "Temps (secondes)"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # GRAPHIQUE 3 : ECART A L'OPTIMUM
  # ==========================================================
  
  output$gap_plot <- renderPlotly({
    
    df <- selected_results()
    
    p <- ggplot(
      df,
      aes(
        x = reorder(Algorithm, Gap_Percentage),
        y = Gap_Percentage
      )
    ) +
      geom_col(fill = "#F472B6", width = 0.7) +
      labs(
        title = "Écart à la solution optimale",
        x = "Algorithmes",
        y = "Écart (%)"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # TABLEAU DES EXPERIENCES
  # ==========================================================
  
  output$experiments_table <- renderDT({
    
    datatable(
      selected_experiments(),
      options = list(
        pageLength = 10,
        scrollX = TRUE,
        searching = TRUE
      ),
      rownames = FALSE
    )
  })
  
  # ==========================================================
  # COMPARAISON DES SOLUTIONS ENTRE DATASETS
  # ==========================================================
  
  output$dataset_solution_plot <- renderPlotly({
    
    df <- dataset_comparison() %>%
      mutate(
        Relative_Solution = Best_Solution / ifelse(
          Dataset == "Dataset 1",
          optimal_d1,
          optimal_d2
        )
      )
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Relative_Solution,
        color = Dataset
      )
    ) +
      geom_point(
        size = 4,
        position = position_dodge(width = 0.5)
      ) +
      geom_hline(
        yintercept = 1,
        linetype = "dashed",
        color = "#F59E0B"
      ) +
      scale_color_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Taille de la solution relative à l'optimum",
        x = "Algorithmes",
        y = "Solution / optimum",
        color = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # COMPARAISON DES TEMPS ENTRE DATASETS
  # ==========================================================
  
  output$dataset_time_plot <- renderPlotly({
    
    df <- dataset_comparison()
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Average_Execution_Time,
        fill = Dataset
      )
    ) +
      geom_col(position = "dodge") +
      scale_fill_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Comparaison des temps d'exécution",
        x = "Algorithmes",
        y = "Temps (secondes)",
        fill = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # COMPARAISON DES ECARTS ENTRE DATASETS
  # ==========================================================
  
  output$dataset_gap_plot <- renderPlotly({
    
    df <- dataset_comparison()
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Gap_Percentage,
        fill = Dataset
      )
    ) +
      geom_col(position = "dodge") +
      scale_fill_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Comparaison des écarts à l'optimum",
        x = "Algorithmes",
        y = "Écart (%)",
        fill = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # TABLEAU DES CARACTERISTIQUES DES GRAPHES
  # ==========================================================
  
  output$graph_info_table <- renderDT({
    
    datatable(
      graph_info,
      colnames = c(
        "Critère",
        "Dataset 1",
        "Dataset 2"
      ),
      options = list(
        dom = "t",
        paging = FALSE,
        searching = FALSE,
        ordering = FALSE,
        scrollX = TRUE
      ),
      rownames = FALSE
    ) %>%
      formatRound(
        columns = c("Dataset 1", "Dataset 2"),
        digits = 2
      )
  })
  
  # ==========================================================
  # TABLEAU COMPARATIF DES PERFORMANCES
  # ==========================================================
  
  scalability_wide <- reactive({
    
    d1 <- results_d1 %>%
      transmute(
        Algorithm,
        `Dataset 1 - Meilleure solution` = Best_Solution,
        `Dataset 1 - Temps moyen (s)` = Average_Execution_Time,
        `Dataset 1 - Écart (%)` = Gap_Percentage
      )
    
    d2 <- results_d2 %>%
      transmute(
        Algorithm,
        `Dataset 2 - Meilleure solution` = Best_Solution,
        `Dataset 2 - Temps moyen (s)` = Average_Execution_Time,
        `Dataset 2 - Écart (%)` = Gap_Percentage
      )
    
    full_join(d1, d2, by = "Algorithm") %>%
      select(
        Algorithm,
        `Dataset 1 - Meilleure solution`,
        `Dataset 2 - Meilleure solution`,
        `Dataset 1 - Temps moyen (s)`,
        `Dataset 2 - Temps moyen (s)`,
        `Dataset 1 - Écart (%)`,
        `Dataset 2 - Écart (%)`
      )
  })
  
  output$scalability_table <- renderDT({
    
    df <- scalability_wide()
    
    datatable(
      df,
      colnames = c(
        "Algorithme",
        "Dataset 1 - Solution",
        "Dataset 2 - Solution",
        "Dataset 1 - Temps (s)",
        "Dataset 2 - Temps (s)",
        "Dataset 1 - Écart (%)",
        "Dataset 2 - Écart (%)"
      ),
      options = list(
        pageLength = 10,
        scrollX = TRUE,
        searching = TRUE,
        ordering = TRUE
      ),
      rownames = FALSE
    ) %>%
      formatRound(
        columns = c(
          "Dataset 1 - Temps moyen (s)",
          "Dataset 2 - Temps moyen (s)",
          "Dataset 1 - Écart (%)",
          "Dataset 2 - Écart (%)"
        ),
        digits = 3
      )
  })
  
  # ==========================================================
  # TABLEAU DE STABILITE
  # ==========================================================
  
  stability_wide <- reactive({
    
    d1 <- stability_summary %>%
      filter(Dataset == "Dataset 1") %>%
      transmute(
        Algorithm,
        `Dataset 1 - Meilleure` = Meilleure_solution,
        `Dataset 1 - Moyenne` = Solution_moyenne,
        `Dataset 1 - Pire` = Pire_solution,
        `Dataset 1 - Écart-type` = Ecart_type_solution,
        `Dataset 1 - Exécutions` = Nombre_executions
      )
    
    d2 <- stability_summary %>%
      filter(Dataset == "Dataset 2") %>%
      transmute(
        Algorithm,
        `Dataset 2 - Meilleure` = Meilleure_solution,
        `Dataset 2 - Moyenne` = Solution_moyenne,
        `Dataset 2 - Pire` = Pire_solution,
        `Dataset 2 - Écart-type` = Ecart_type_solution,
        `Dataset 2 - Exécutions` = Nombre_executions
      )
    
    full_join(d1, d2, by = "Algorithm") %>%
      select(
        Algorithm,
        `Dataset 1 - Meilleure`,
        `Dataset 1 - Moyenne`,
        `Dataset 1 - Pire`,
        `Dataset 1 - Écart-type`,
        `Dataset 1 - Exécutions`,
        `Dataset 2 - Meilleure`,
        `Dataset 2 - Moyenne`,
        `Dataset 2 - Pire`,
        `Dataset 2 - Écart-type`,
        `Dataset 2 - Exécutions`
      )
  })
  
  output$stability_table <- renderDT({
    
    df <- stability_wide()
    
    datatable(
      df,
      colnames = c(
        "Algorithme",
        "D1 - Meilleure",
        "D1 - Moyenne",
        "D1 - Pire",
        "D1 - Écart-type",
        "D1 - Nb exécutions",
        "D2 - Meilleure",
        "D2 - Moyenne",
        "D2 - Pire",
        "D2 - Écart-type",
        "D2 - Nb exécutions"
      ),
      options = list(
        pageLength = 10,
        scrollX = TRUE,
        searching = TRUE,
        ordering = TRUE
      ),
      rownames = FALSE
    ) %>%
      formatRound(
        columns = c(
          "Dataset 1 - Moyenne",
          "Dataset 1 - Écart-type",
          "Dataset 2 - Moyenne",
          "Dataset 2 - Écart-type"
        ),
        digits = 2
      )
  })
  
  # ==========================================================
  # GRAPHIQUE : TEMPS MOYEN - PASSAGE A L'ECHELLE
  # ==========================================================
  
  output$scalability_time_plot <- renderPlotly({
    
    df <- scalability_data() %>%
      filter(
        is.finite(Average_Execution_Time),
        Average_Execution_Time > 0
      )
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Average_Execution_Time,
        fill = Dataset
      )
    ) +
      geom_col(position = "dodge") +
      scale_y_log10() +
      scale_fill_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Temps moyen d'exécution",
        subtitle = "Échelle logarithmique",
        x = "Algorithmes",
        y = "Temps (secondes)",
        fill = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # GRAPHIQUE : SOLUTION RELATIVE A L'OPTIMUM
  # ==========================================================
  
  output$scalability_solution_plot <- renderPlotly({
    
    df <- scalability_data() %>%
      mutate(
        Relative_Solution = Best_Solution / Optimal_Solution
      )
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Relative_Solution,
        color = Dataset
      )
    ) +
      geom_point(
        size = 4,
        position = position_dodge(width = 0.5)
      ) +
      geom_hline(
        yintercept = 1,
        linetype = "dashed",
        color = "#F59E0B"
      ) +
      scale_color_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Taille des solutions relative à l'optimum",
        x = "Algorithmes",
        y = "Solution / optimum",
        color = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # GRAPHIQUE : STABILITE DES SOLUTIONS
  # ==========================================================
  
  output$stability_plot <- renderPlotly({
    
    df <- experiments_all %>%
      mutate(
        Optimum = ifelse(
          Dataset == "Dataset 1",
          optimal_d1,
          optimal_d2
        ),
        Ecart_optimum = (
          Solution_Size - Optimum
        ) / Optimum * 100
      )
    
    validate(
      need(
        nrow(df) > 0,
        "Aucune donnée d'expérience valide n'est disponible."
      )
    )
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Ecart_optimum,
        fill = Dataset
      )
    ) +
      geom_boxplot(
        position = position_dodge(width = 0.8),
        outlier.alpha = 0.5
      ) +
      scale_fill_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Distribution de l'écart à l'optimum",
        x = "Algorithmes",
        y = "Écart à l'optimum (%)",
        fill = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
  
  # ==========================================================
  # GRAPHIQUE : ECART A L'OPTIMUM
  # ==========================================================
  
  output$scalability_gap_plot <- renderPlotly({
    
    df <- scalability_data()
    
    p <- ggplot(
      df,
      aes(
        x = Algorithm,
        y = Gap_Percentage,
        fill = Dataset
      )
    ) +
      geom_col(position = "dodge") +
      scale_fill_manual(
        values = c(
          "Dataset 1" = "#7C3AED",
          "Dataset 2" = "#EC4899"
        )
      ) +
      labs(
        title = "Écart à la solution optimale",
        x = "Algorithmes",
        y = "Écart (%)",
        fill = "Dataset"
      ) +
      theme_minimal() +
      theme(
        axis.text.x = element_text(angle = 45, hjust = 1)
      )
    
    ggplotly(p)
  })
}

# ============================================================
# 12. LANCEMENT DE L'APPLICATION
# ============================================================

shinyApp(
  ui = ui,
  server = server
)