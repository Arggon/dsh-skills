const sum = add(2, 3)
let denied = false
try {
  require("fs").readFileSync("/etc/hostname", "utf8")
} catch {
  denied = true
}
return { sum, denied }
