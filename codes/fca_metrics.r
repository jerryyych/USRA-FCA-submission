read_context <- function(path, row_ids, col_ids) {
  m <- tryCatch(
    as.matrix(read.csv(path, header = FALSE, fileEncoding = "UTF-8-BOM",
                       colClasses = "character", blank.lines.skip = FALSE)),
    error = function(err) stop(path, ": ", conditionMessage(err), call. = FALSE)
  )
  if (!identical(dim(m), c(length(row_ids), length(col_ids)))) {
    stop(path, ": unexpected dimensions", call. = FALSE)
  }
  if (anyNA(m) || any(trimws(m) == "")) {
    stop(path, ": missing incidence values", call. = FALSE)
  }
  values <- suppressWarnings(as.numeric(m))
  if (!all(values %in% c(0, 1))) {
    stop(path, ": incidence values must be 0 or 1", call. = FALSE)
  }
  matrix(values, nrow = length(row_ids), ncol = length(col_ids),
         dimnames = list(row_ids, col_ids))
}

attribute_entropy <- function(m) {
  p <- colMeans(m)
  p <- p[p > 0 & p < 1]
  entropy <- -sum(p * log2(p) + (1 - p) * log2(1 - p))
  stopifnot(entropy >= -1e-10, entropy <= ncol(m) + 1e-10)
  entropy
}

# Extents and intents contain row and column indices, respectively.
enumerate_concepts <- function(m) {
  nodes <- lapply(seq_len(2^ncol(m)) - 1L, function(mask) {
    attrs <- as.logical(intToBits(mask)[seq_len(ncol(m))])
    extent <- which(rowSums(m[, attrs, drop = FALSE]) == sum(attrs))
    intent <- which(colSums(m[extent, , drop = FALSE]) == length(extent))
    list(extent = unname(extent), intent = unname(intent))
  })
  unique(nodes)
}

# Each edge is a pair of concept indices, from smaller to larger extent.
cover_edges <- function(extents) {
  sizes <- lengths(extents)
  n <- length(extents)
  smaller <- matrix(FALSE, nrow = n, ncol = n)
  for (i in seq_along(extents)) {
    for (j in which(sizes > sizes[i])) {
      smaller[i, j] <- all(extents[[i]] %in% extents[[j]])
    }
  }
  # A nonzero two-step path means there is an intermediate extent.
  edges <- which(smaller & (smaller %*% smaller == 0), arr.ind = TRUE)
  colnames(edges) <- c("from", "to")
  edges
}

lattice_height <- function(nodes) {
  if (!length(nodes)) return(0L)
  extents <- lapply(nodes, function(node) node$extent)
  edges <- cover_edges(extents)
  heights <- rep(1L, length(nodes))
  for (i in order(lengths(extents))) {
    predecessors <- edges[edges[, "to"] == i, "from"]
    heights[i] <- 1L + max(c(0L, heights[predecessors]))
  }
  max(heights)
}

context_density <- function(m) {
  mean(m)
}

evidence_coverage <- function(m, evidence_rows) {
  sum(rowSums(m[evidence_rows, , drop = FALSE]) > 0)
}

extent_entropy <- function(extents) {
  sizes <- lengths(extents)
  sizes <- sizes[sizes > 0]
  p <- sizes / sum(sizes)
  -sum(p * log2(p))
}

context_metrics <- function(label, scope, m, evidence_rows, fc = NULL) {
  nodes <- enumerate_concepts(m)
  fcaR_concepts <- NA_integer_
  if (!is.null(fc)) {
    if (fc$concepts$size() == 0L) fc$find_concepts()
    fcaR_concepts <- fc$concepts$size()
  }
  data.frame(
    context = label,
    scope = scope,
    rows = nrow(m),
    attributes = ncol(m),
    incidences = sum(m),
    density = context_density(m),
    evidence_covered = evidence_coverage(m, evidence_rows),
    evidence_rows = length(evidence_rows),
    concepts = length(nodes),
    fcaR_concepts = fcaR_concepts,
    height_nodes = lattice_height(nodes),
    attribute_entropy = attribute_entropy(m),
    extent_entropy = extent_entropy(lapply(nodes, function(node) node$extent))
  )
}
