library(fcaR)

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
codes_dir <- if (length(script_arg)) {
  dirname(normalizePath(sub("^--file=", "", script_arg[[1]]), mustWork = TRUE))
} else {
  file.path(getwd(), "codes")
}
source(file.path(codes_dir, "fca_metrics.r"))

objects <- paste0("E", 1:3)
attrs <- paste0("A", 1:2)

I_test <- matrix(c(
  1, 0,  # E1 has A1
  1, 1,  # E2 has A1, A2
  0, 1   # E3 has A2
), nrow = 3, byrow = TRUE, dimnames = list(objects, attrs))

context_test <- FormalContext$new(I_test)
context_test$find_concepts()
concepts_test <- context_test$concepts

nodes <- enumerate_concepts(I_test)
extents <- lapply(nodes, function(node) node$extent)
expected_extents <- list(1:3, 1:2, 2:3, 2L)

extents_matrix <- as.matrix(concepts_test$extents())
fcaR_extents <- lapply(seq_len(ncol(extents_matrix)), function(j) {
  unname(which(extents_matrix[, j] == 1))
})
stopifnot(
  length(nodes) == 4L,
  concepts_test$size() == 4L,
  setequal(extents, expected_extents),
  setequal(fcaR_extents, extents)
)

# Under extent inclusion, the top has the full extent and the bottom the minimum.
top_idx <- which.max(lengths(extents))
bottom_idx <- which.min(lengths(extents))
stopifnot(identical(extents[[top_idx]], 1:3),
          identical(extents[[bottom_idx]], 2L))

a1_idx <- match(list(1:2), extents)
a2_idx <- match(list(2:3), extents)
expected_edges <- rbind(c(bottom_idx, a1_idx), c(bottom_idx, a2_idx),
                        c(a1_idx, top_idx), c(a2_idx, top_idx))
edges <- cover_edges(extents)
stopifnot(nrow(edges) == 4L,
          setequal(asplit(unname(edges), 1), asplit(expected_edges, 1)),
          lattice_height(nodes) == 3L)

cat("PASS test_lattice\n")
