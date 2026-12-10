# Age at onset of foraging (Requier et al. 2020), as used by Prado et al. 2020.
# Input: one row per bee per flight day (name, age, Number, Duration, Time).
# Output: one row per bee: the mean of the onset ages found in Number, Duration, and Time.
suppressMessages(library(aof))
args <- commandArgs(trailingOnly = TRUE)
b <- read.csv(args[1])
out <- data.frame(name = unique(b$name), AOF = NA)
for (i in seq_len(nrow(out))) {
  s <- b[b$name == out$name[i], ]
  found <- c()
  for (p in c("Number", "Duration", "Time")) {
    r <- tryCatch(
      suppressWarnings({
        capture.output(a <- aof(name = s$name, Age = s$age, x = s[p]))
        a$AOF
      }),
      error = function(e) NA
    )
    found <- c(found, suppressWarnings(as.numeric(r)))
  }
  if (any(!is.na(found))) out$AOF[i] <- mean(found, na.rm = TRUE)
}
write.csv(out, args[2], row.names = FALSE)
