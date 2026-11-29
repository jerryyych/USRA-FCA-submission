library(fcaR)

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
codes_dir <- if (length(script_arg)) {
  dirname(normalizePath(sub("^--file=", "", script_arg[[1]]), mustWork = TRUE))
} else {
  file.path(getwd(), "codes")
}
source(file.path(codes_dir, "fca_metrics.r"))

# Check FormalContext construction with the I parameter.
objects <- c("E1", "E2")
attrs <- c("A1", "A2")
I_matrix <- matrix(c(1, 0, 1, 1), nrow = 2, byrow = TRUE,
                   dimnames = list(objects, attrs))
context <- FormalContext$new(I = I_matrix)
stopifnot(identical(t(as.matrix(context$I)), I_matrix))

data_dir <- file.path(codes_dir, "..", "data", "raw")
id_map <- read.csv(file.path(data_dir, "id_map.csv"), fileEncoding = "UTF-8-BOM")
files <- paste0("FCA_", c("OH", "PH", "guilty", "innocent", "toy_good", "toy_bad"),
                ".csv")
expected_dims <- list(c(8L, 6L), c(8L, 6L), c(25L, 8L), c(26L, 9L),
                      c(10L, 1L), c(10L, 10L))
expected_attribute_entropy <- c(4.664, 3.797, 2.551, 3.022, 0, 4.690)
expected_concepts <- c(11, 6, 10, 11, 1, 12)
expected_covered <- c(8, 3, 11, 14, 10, 10)
expected_evidence_rows <- c(8, 8, 17, 17, 10, 10)
expected_extent_entropy <- c(2.941, 1.700, 1.805, 2.066, 0, 2.661)

for (i in seq_along(files)) {
  ids <- id_map[id_map$file == files[i], ]
  ids <- ids[order(ids$position), ]
  row_ids <- ids$project_id[ids$axis == "row"]
  col_ids <- ids$project_id[ids$axis == "column"]
  evidence_rows <- ids$project_id[ids$role %in% c("evidence", "toy_object")]
  m <- read_context(file.path(data_dir, files[i]), row_ids, col_ids)
  entropy <- attribute_entropy(m)
  nodes <- enumerate_concepts(m)
  extents <- lapply(nodes, function(node) node$extent)

  stopifnot(
    identical(dim(m), expected_dims[[i]]),
    is.numeric(m[, 1]),
    identical(rownames(m), row_ids),
    identical(colnames(m), col_ids),
    entropy >= 0, entropy <= ncol(m),
    abs(entropy - expected_attribute_entropy[i]) < 1e-3,
    length(nodes) == expected_concepts[i],
    length(evidence_rows) == expected_evidence_rows[i],
    evidence_coverage(m, evidence_rows) == expected_covered[i],
    abs(extent_entropy(extents) - expected_extent_entropy[i]) < 1e-3
  )

  if (files[i] == "FCA_guilty.csv") {
    stopifnot(round(context_density(m), 4) == 0.0700,
              round(context_density(m[evidence_rows, , drop = FALSE]), 4) == 0.0809)
  }
  if (files[i] == "FCA_innocent.csv") {
    stopifnot(round(context_density(m), 4) == 0.0641,
              round(context_density(m[evidence_rows, , drop = FALSE]), 4) == 0.0915)
  }
  if (files[i] == "FCA_toy_good.csv") {
    stopifnot(identical(nodes[[1]], list(extent = 1:10, intent = 1L)))
  }
  if (files[i] == "FCA_toy_bad.csv") {
    stopifnot(list(list(extent = integer(0), intent = 1:10)) %in% nodes)
  }
}

local({
  path <- tempfile(fileext = ".csv")
  on.exit(unlink(path))

  check_read_error <- function(row_ids, col_ids, expected) {
    error <- tryCatch(read_context(path, row_ids, col_ids), error = identity)
    stopifnot(inherits(error, "error"),
              grepl(path, conditionMessage(error), fixed = TRUE),
              grepl(expected, conditionMessage(error), fixed = TRUE))
  }
  writeLines("0,2", path)
  check_read_error("E1", attrs, "0 or 1")
  check_read_error(objects, attrs, "dimensions")

  writeLines("0,", path)
  check_read_error("E1", attrs, "missing")

  writeBin(c(as.raw(c(0xEF, 0xBB, 0xBF)), charToRaw("1,0\r\n0,1\r\n")), path)
  bom_matrix <- read_context(path, objects, attrs)
  stopifnot(is.numeric(bom_matrix[, 1]), identical(unname(bom_matrix), diag(2)))
})

cat("PASS test_fca\n")
