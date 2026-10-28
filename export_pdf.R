rmds <- list.files(pattern = "\\.qmd$")
rmds <- rmds[rmds != "crc.qmd"]
rmds <- rmds[rmds != "index.qmd"]

system("cat index.qmd > crc.qmd")

for (f in rmds) {
    cat("\n\n\n", file = "crc.qmd", append=TRUE)
    cmd <- paste("cat", f, ">> crc.qmd")
    system(cmd)
}

library(rmarkdown)
library(pagedown)

render("crc.qmd", "book_crc")
print("print to pdf")
chrome_print('crc.html', timeout=10000)


file.rename("crc.pdf", "docs/treedata.pdf")

file.remove("crc.qmd")
file.remove("html.qmd")

print("done...")
