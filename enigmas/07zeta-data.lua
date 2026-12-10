-- Hardy Z(t) for 2 <= t <= 50, computed with the Riemann-Siegel formula.
-- (not accurate for t < 2, so the plot starts there)
-- Writes zeta-data.dat, plotted by 07enigma.tex.
local N = 2000
local tmin = 2
local tmax = 50

-- Riemann-Siegel theta function
local function theta(t)
-- Lanczos approximation for log Gamma is avoided here:
-- use the Riemann-Siegel asymptotic expansion.
return (t/2)*math.log(t/(2*math.pi))
- t/2 - math.pi/8
+ 1/(48*t)
+ 7/(5760*t^3)
end

-- Exact finite sum plus leading Riemann-Siegel correction.
local function Z(t)
if t == 0 then return -0.5 end

local a = math.sqrt(t/(2*math.pi))
local M = math.floor(a)

local sum = 0
for n = 1, M do
sum = sum + math.cos(theta(t)-t*math.log(n))/math.sqrt(n)
end

-- Riemann-Siegel leading correction
local p = a - M
local C0 = math.cos(2*math.pi*(p*p-p-1/16))
/ math.cos(2*math.pi*p)

return 2*sum + (-1)^(M-1)*C0/math.sqrt(a)
end

local f = assert(io.open("zeta-data.dat","w"))

for i = 0, N do
local t = tmin + (tmax-tmin)*i/N
f:write(string.format("%.8f %.12f\n",t,Z(t)))
end

f:close()
