-- Divisor sums sigma(n)/n for n <= 20000, computed with a sieve.
-- Writes robin-data.dat, plotted by 05enigma.tex.
local N = 20000
local s = {}
for n = 1, N do s[n] = 0 end

for d = 1, N do
for n = d, N, d do
s[n] = s[n] + d
end
end

local f = assert(io.open("robin-data.dat", "w"))
for n = 1, N do
f:write(n, " ", s[n]/n, "\n")
end
f:close()
