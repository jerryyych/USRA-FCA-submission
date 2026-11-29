# Source the unmodified script. Export the values it actually computes and its FCA objects.
out <- commandArgs(trailingOnly = TRUE)[[1]]
source("codes/fca.r")
options(digits = 16)
contexts <- list(oxygen = context_OH, phlogiston = context_PH,
                 peyer_guilt = context_G, peyer_innocence = context_I,
                 toy_good = context_good, toy_bad = context_bad)
records <- list()
membership <- list()
for (name in names(contexts)) {
  context <- contexts[[name]]
  peyer <- name %in% c("peyer_guilt", "peyer_innocence")
  scopes <- list(full = context)
  if (peyer) {
    input <- t(as.matrix(context$I))
    scopes$shared_evidence <- FormalContext$new(input[1:17, , drop = FALSE])
    scopes$shared_evidence$find_concepts()
  }
  for (scope in names(scopes)) {
    selected <- scopes[[scope]]
    storage <- as.matrix(selected$I)
    incidence <- t(storage)
    evidence_rows <- if (peyer) 17L else nrow(incidence)
    extents <- as.matrix(selected$concepts$extents())
    intents <- as.matrix(selected$concepts$intents())
    n_concepts <- selected$concepts$size()
    aligned <- all(dim(extents) == c(nrow(incidence), n_concepts)) &&
               all(dim(intents) == c(ncol(incidence), n_concepts))
    records[[length(records) + 1L]] <- data.frame(
      context = name, scope = scope, rows = nrow(incidence), attributes = ncol(incidence),
      incidences = sum(incidence), density = mean(incidence),
      evidence_covered = sum(rowSums(incidence[seq_len(evidence_rows), , drop = FALSE]) > 0),
      evidence_rows = evidence_rows, all_rows_covered = sum(rowSums(incidence) > 0),
      fcaR_size = n_concepts,
      legacy_attribute_entropy_bits = attribute_entropy(selected),
      legacy_extent_entropy_bits = context_extent_entropy(selected),
      r_storage_dimensions = paste(dim(storage), collapse = "x"),
      extent_dimensions = paste(dim(extents), collapse = "x"),
      intent_dimensions = paste(dim(intents), collapse = "x"),
      membership_arrays_aligned = aligned)
    if (!aligned) {
      cat("Inconsistent native membership dimensions for", name, scope, "\n")
      print(extents)
      print(intents)
      next
    }
    for (i in seq_len(n_concepts)) {
      membership[[length(membership) + 1L]] <- data.frame(
        context = name, scope = scope, r_concept = i,
        extent = paste(rownames(incidence)[extents[, i] == 1], collapse = " "),
        intent = paste(colnames(incidence)[intents[, i] == 1], collapse = " "))
    }
  }
}
write.csv(do.call(rbind, records), file.path(out, "r_metrics.csv"), row.names = FALSE)
write.csv(do.call(rbind, membership), file.path(out, "r_concepts.csv"), row.names = FALSE)
print(sessionInfo())

