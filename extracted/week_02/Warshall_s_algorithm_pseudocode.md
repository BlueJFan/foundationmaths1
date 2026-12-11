--- PAGE 1 ---
Warshall’s algorithm for the transitive closure – pseudocode
input: n ∈N+
a 0-1 matrix representation of a relation
R
on an n-element set,
where mij, for i, j = 1, . . . , n, denotes the entry in row i column j
output: mij, for i, j = 1, . . . , n, denoting the entries
in a 0-1 matrix representation of
R∗
for k = 1 to n do
for i = 1 to n do
for j = 1 to n do
if mij = 0 and mik = 1 and mkj = 1
then
mij := 1
else
do nothing
end
end
end
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
