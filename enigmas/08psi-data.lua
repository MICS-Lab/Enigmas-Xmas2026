-- Chebyshev function psi(x) and the explicit formula truncated to the
-- first K pairs of zeta zeros, for 1.5 <= x <= 30.
-- Writes psi-steps.dat (the staircase) and psi-data.dat (x, K = 1, 10, 100),
-- plotted by 08enigma.tex.

-- Imaginary parts of the first 100 non-trivial zeros (from mpmath.zetazero)
local gammas = {
  14.134725, 21.022040, 25.010858, 30.424876, 32.935062,
  37.586178, 40.918719, 43.327073, 48.005151, 49.773832,
  52.970321, 56.446248, 59.347044, 60.831779, 65.112544,
  67.079811, 69.546402, 72.067158, 75.704691, 77.144840,
  79.337375, 82.910381, 84.735493, 87.425275, 88.809111,
  92.491899, 94.651344, 95.870634, 98.831194, 101.317851,
  103.725538, 105.446623, 107.168611, 111.029536, 111.874659,
  114.320221, 116.226680, 118.790783, 121.370125, 122.946829,
  124.256819, 127.516684, 129.578704, 131.087689, 133.497737,
  134.756510, 138.116042, 139.736209, 141.123707, 143.111846,
  146.000982, 147.422765, 150.053520, 150.925258, 153.024694,
  156.112909, 157.597592, 158.849988, 161.188964, 163.030710,
  165.537069, 167.184440, 169.094515, 169.911976, 173.411537,
  174.754192, 176.441434, 178.377408, 179.916484, 182.207078,
  184.874468, 185.598784, 187.228923, 189.416159, 192.026656,
  193.079727, 195.265397, 196.876482, 198.015310, 201.264752,
  202.493595, 204.189672, 205.394697, 207.906259, 209.576510,
  211.690863, 213.347919, 214.547045, 216.169539, 219.067596,
  220.714919, 221.430706, 224.007000, 224.983325, 227.421444,
  229.337413, 231.250189, 231.987235, 233.693404, 236.524230,
}

local xmin, xmax, N = 1.5, 30, 4000
local Ks = {1, 10, 100}

-- Explicit formula: x - sum_rho x^rho/rho - log(2 pi) - 1/2 log(1 - x^-2)
-- A pair rho = 1/2 +- i*g contributes -2 Re(x^rho / rho)
--   = -2 sqrt(x) (cos(g L)/2 + g sin(g L)) / (1/4 + g^2),  with L = log x
local function explicit(x, K)
  local L = math.log(x)
  local s = x - math.log(2*math.pi) - 0.5*math.log(1 - x^(-2))
  for k = 1, K do
    local g = gammas[k]
    s = s - 2*math.sqrt(x)*(0.5*math.cos(g*L) + g*math.sin(g*L))/(0.25 + g*g)
  end
  return s
end

local f = assert(io.open("psi-data.dat", "w"))
for i = 0, N do
  local x = xmin + (xmax - xmin)*i/N
  f:write(string.format("%.5f", x))
  for _, K in ipairs(Ks) do f:write(string.format(" %.5f", explicit(x, K))) end
  f:write("\n")
end
f:close()

-- psi(x) = sum of log p over prime powers p^k <= x, as a staircase
local function prime_power_base(n)
  for p = 2, n do
    if n % p == 0 then
      while n % p == 0 do n = n // p end
      if n == 1 then return p else return nil end
    end
  end
end

f = assert(io.open("psi-steps.dat", "w"))
local psi = 0
f:write(string.format("%.5f %.5f\n", xmin, 0))
for n = 2, math.floor(xmax) do
  local p = prime_power_base(n)
  if p then
    psi = psi + math.log(p)
    f:write(string.format("%d %.5f\n", n, psi))
  end
end
f:write(string.format("%.5f %.5f\n", xmax, psi))
f:close()
