library(fcaR)
library(hasseDiagram)

find_fca_data <- function(start) {
  root <- normalizePath(start, mustWork = TRUE)
  while (!file.exists(file.path(root, "reorganize.py"))) {
    parent <- dirname(root)
    if (identical(root, parent)) return(NULL)
    root <- parent
  }
  file.path(root, "data", "raw")
}

data_dir <- find_fca_data(getwd())
if (is.null(data_dir)) {
  for (frame in rev(sys.frames())) {
    if (is.character(frame$ofile) && file.exists(frame$ofile)) {
      data_dir <- find_fca_data(dirname(frame$ofile))
      if (!is.null(data_dir)) break
    }
  }
}
if (is.null(data_dir)) {
  script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
  if (length(script_arg)) {
    data_dir <- find_fca_data(dirname(sub("^--file=", "", script_arg[[1]])))
  }
}
if (is.null(data_dir)) stop("Could not locate the USRA repository.")

source(file.path(data_dir, "..", "..", "codes", "fca_metrics.r"), local = TRUE)

objects <- paste0("E", 1:8)
attrs_OH <- paste0("OH", 1:6)
attrs_PH <- paste0("PH", 1:6)
I_OH <- read_context(file.path(data_dir, "FCA_OH.csv"), objects, attrs_OH)
I_PH <- read_context(file.path(data_dir, "FCA_PH.csv"), objects, attrs_PH)

context_OH <- FormalContext$new(I_OH)
context_PH <- FormalContext$new(I_PH)
context_OH$find_concepts()
context_PH$find_concepts()
concepts_OH <- context_OH$concepts
concepts_PH <- context_PH$concepts


objects_G <- c(paste0("E", 1:17), paste0("G", 1:8))
objects_I <- c(paste0("E", 1:17), paste0("I", 1:9))

attrs_G <- paste0("G", 1:8)
attrs_I <- paste0("I", 1:9)


I_G <- read_context(file.path(data_dir, "FCA_guilty.csv"), objects_G, attrs_G)
I_I <- read_context(file.path(data_dir, "FCA_innocent.csv"), objects_I, attrs_I)


context_G <- FormalContext$new(I_G)
context_I <- FormalContext$new(I_I)

context_G$find_concepts()
context_I$find_concepts()

concepts_G <- context_G$concepts
concepts_I <- context_I$concepts

objects <- paste0("E", 1:10)
attrs_good <- paste0("G", 1)
attrs_bad <- paste0("B", 1:10)

I_good <- read_context(file.path(data_dir, "FCA_toy_good.csv"), objects, attrs_good)
I_bad <- read_context(file.path(data_dir, "FCA_toy_bad.csv"), objects, attrs_bad)


context_good <- FormalContext$new(I_good)
context_bad <- FormalContext$new(I_bad)
context_good$find_concepts()
context_bad$find_concepts()
concepts_good <- context_good$concepts
concepts_bad <- context_bad$concepts

evidence_rows <- paste0("E", 1:17)
I_G_shared <- I_G[evidence_rows, , drop = FALSE]
I_I_shared <- I_I[evidence_rows, , drop = FALSE]
context_G_shared <- FormalContext$new(I_G_shared)
context_I_shared <- FormalContext$new(I_I_shared)

metrics <- rbind(
  context_metrics("oxygen", "full", I_OH, rownames(I_OH), context_OH),
  context_metrics("phlogiston", "full", I_PH, rownames(I_PH), context_PH),
  context_metrics("peyer_guilt", "full", I_G, evidence_rows, context_G),
  context_metrics("peyer_guilt", "shared_evidence", I_G_shared, evidence_rows,
                  context_G_shared),
  context_metrics("peyer_innocence", "full", I_I, evidence_rows, context_I),
  context_metrics("peyer_innocence", "shared_evidence", I_I_shared, evidence_rows,
                  context_I_shared),
  context_metrics("toy_good", "full", I_good, rownames(I_good), context_good),
  context_metrics("toy_bad", "full", I_bad, rownames(I_bad), context_bad)
)
print(metrics, row.names = FALSE)

for (i in which(metrics$fcaR_concepts != metrics$concepts)) {
  with(metrics[i, ], cat(sprintf(
    "Note: %s (%s): fcaR reports %d concepts and independent enumeration gives %d.\n",
    context, scope, fcaR_concepts, concepts
  )))
}
