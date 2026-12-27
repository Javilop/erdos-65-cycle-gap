# Why every accepted C.4 score is an upper certificate

Javi Lopez · Erdős 65 · jnef9s · 28 December 2026

This note covers the arithmetic called in [scores.cpp, lines 5–22](replay/scores.cpp#L5-L22). Its inputs are the deletion decisions checked separately by [check.py](replay/check.py), the tree inequality (1) with its refinements in Appendix A, and the pruning argument of C.1 in the [paper](paper.tex). The proof below applies to the second computation. The first uses a different grid, cutoff and arithmetic.

**Claim.** On an accepted score row, every admissible continuation of the prefix contradicts (1) for the retained graph. The continuation may be empty. There is no upper bound on its largest length.

## 1. What one row represents

The increasing prefix $P$ of actual lengths starts at $7\le g\le67$. Set

$$
Q=10^{13},\quad h_l=\lfloor Q/l\rfloor,\quad
B=2501Q/10000-\sum_{l\in P}h_l,\quad a>\max P.
$$

Before deletion any unknown tail $T$ has $\sum_{l\in T}1/l\le B/Q$, since the original sum is at most $2501/10000$ and we undercharge the prefix. In particular $h_l\le B$ implies $l>Q/(B+1)$. The wrapper uses the resulting integer lower bound capped at 417, together with $\max P+1$. It recurses separately for each possible first letter below the chosen cutoff $a$. The score at that node covers **all** tails starting at or above $a$, with $7\le a\le417$. Every child actually visited pays its charge before recursion.

Delete the first "skip" letters certified by Appendix B. Keep the original $B$ because they were paid for before deletion. Write $E$ for the number of retained known even letters. A retained letter may disappear after pruning. We may continue to use an allowed alphabet containing extra lengths, since the mark counts in Appendix A use upper bounds on available split levels and only test absences from that alphabet. Any absent summand can also be added to the upper bound at nonnegative cost.

By C.1 and C.4 the graph left after pruning would satisfy (1) with $D\in\{1,2,3,5\}$. The wrapper checks girth $>3D+2$ on the retained alphabet. The original order is at least 22 by the depth-three tree at girth seven, enough for each $D$.

## 2. Positive gap and the known letters

For a trial $\lambda>1$ put

$$
G=1+\frac{1}{1+2\sum_{j=1}^{D-1}\lambda^{-j}}-\lambda,
\qquad H_m=\frac{\lambda-1}{G(\lambda^m-1)}.
$$

[The rate generator](second/rates.py#L27-L41) uses only $G>0$. Dividing (1) by $G$ forces a sum **greater than 1**. With $m=\lfloor l/2\rfloor$, the light coefficient is $H_m$. For odd $l$ it is also the heavy coefficient. For even $l$ the heavy coefficient is $\min(3H_m/2,H_{m-1})$. Both options in that minimum are always valid, and (1) allows choosing independently for each $l$. Multiply by $2^{k_l}$ where $k_l$ counts even letters strictly below $2l$.

For a retained known $l$, [lines 151–172 and 174–185](second/envelope.hpp#L151-L185) count the known evens below $2l$, then as many unknown evens as can be bought from $2l-2$ down to $a$ with $B$. The decreasing order is cheapest first. Any other list of the same size costs at least as much. All skipped even letters precede $l$, so their number is subtracted exactly once. Reusing the whole balance for different $l$ only raises the separate upper bounds.

An even $l$ counts itself. If the count is bounded by 1, use the light coefficient by A.1. Otherwise a further improvement is used only without deletion and with $a\ge2l$, so every cut distance $l-q/2$ from even $q<2l$ is known. In [lines 136–150](second/envelope.hpp#L136-L150), absence always means a value below $a$ missing from $P$. With $x,y$ the first two remaining distances and $m=l/2$:

- At $x\ge m$ the three-branch case is impossible by A.6. A failed test only forgoes an improvement.
- Line 143 is A.4(1). Lines 144–145 use A.4(2), with “close” meaning the third distance exists and is less than $2y$.
- Line 146 invokes A.6 only if $3l-6x$ is absent and $y=2x$. Each recursive call removes one distance.
- Lines 148–149 are A.4(3) and (4) with the common absence of $3l-4x-2y$ checked first.

There is no use of these three-branch tests on an incomplete list of cuts or after a deletion.

## 3. Unknown lengths at most 416

Set $z=\lceil B/(Q/1024)\rceil$ and $b=z/1024$. This is exact integer rounding since $1024\mid Q$. Even after charging just the first letter, $B\le2501Q/10000-\lfloor Q/67\rfloor$, so $z\le256$. The unknown part costs at most $bQ$ in integer charges. It cannot contain 105 lengths up to 416 since $105\lfloor Q/416\rfloor>2501Q/10000$.

Suppose the $i$-th unknown length is $l\le416$. It requires $l-i+1\ge a$. At [lines 41–56](second/envelope.hpp#L41-L56) charge for $l-i+1,\ldots,l$. These are the cheapest $i$ distinct letters ending at $l$, so this is a lower bound. Stop the loop for this $l$ when the charge exceeds the budget. It increases with $i$.

All $i-1$ predecessors may now be counted as even. Count $l$ itself if even, then buy $q$ more even lengths in $(l,2l)$ with the balance. There are exactly $\lfloor(l-1)/2\rfloor$ candidates. The difference of the even prefix sums in line 51 charges precisely the cheapest $q$ of them. As $i$ increases the affordable $q$ cannot increase. Hence the decreasing pointer is valid, including $q=0$. Counting predecessors as even independently of the cost bound is a relaxation in the safe direction.

Use the heavy coefficient with exponent $i-1+[2\mid l]+q$ for now. At [lines 75–103](second/envelope.hpp#L75-L103) the event for $(l,i)$ enters when the descending cutoff reaches $l-i+1$. Thus at cutoff $a$ the best value stored for rank $i$ dominates every possible contribution at that rank, apart from the common factor $2^E$. Summing those maxima is safe even if no single spectrum realizes them all. At $a=417$ this finite part is empty.

## 4. Every integer from 417 on

For $l\ge417$ let $k$ count the **unknown** even lengths below $2l$. The cheapest are $2(l-1),\ldots,2(l-k)$. Thus

$$
2b\ge\sum_{j=l-k}^{l-1}\frac1j\ge\log\frac{l}{l-k},
\qquad
\frac{k}{l}\le1-e^{-2b}\le2b-2b^2+\frac43 b^3.
$$

This is C.2, including $k=0$. Round the last upper bound up to $w/180$ as in [lines 63–73](second/envelope.hpp#L63-L73). Since $k$ is integral, $\lfloor wl/180\rfloor$ suffices as exponent. Include all integers $l\ge417$, even those missing from the unknown tail.

Stepping by 180 preserves parity, raises either depth by 90 and raises this exponent by $w$. Since $\lambda^{m+90}-1\ge\lambda^{90}(\lambda^m-1)$, **each** alternative for the heavy term at $l+180$ is bounded by the matching alternative at $l$ times $r=2^w/\lambda^{90}$. Taking minima preserves the bound. Hence the sum at 417 through 596, multiplied by $1/(1-r)$ when $r<1$, bounds all these terms. The multiplier is rounded up in units of $2^{-24}$ in [rates.py, lines 36–41](second/rates.py#L36-L41). A missing or excessively large multiplier makes this trial fail. This 180-step estimate replaces the first computation's geometric estimate (8).

Both parts of the unknown tail still omit the retained even prefix. Every one of its $E$ letters is below every unknown $l$. Multiply the combined tail by $2^E$ exactly once, in line 185.

## 5. Rounding, saturation and the final strict test

[Encoding](second/rates.py#L16-L25) replaces a positive rational $x$ by $\lceil x2^j\rceil/2^j$. The numerator $m$ satisfies $0<m<2^{62}$. With $U=2^{60}$, [lines 18–36](second/envelope.hpp#L18-L36) then compute

$$
\min\left(U,\left\lceil m\,2^{60+k-j}\right\rceil\right).
$$

For a right shift by $s>0$ the rounded value is $1+\lfloor(m-1)/2^s\rfloor$, hence 1 for $s\ge64$. For a left shift, the check against $U$ is made before shifting. With a zero operand a shift by at least 60 can return $U$ even for zero. This can only reject a trial. In the coefficient formula the operand is positive.

All prices fit in 64 bits since even $832Q<2^{64}$. The cubic rounding numerator before division is at most $180\cdot 2\cdot256(3\cdot1024^2+2\cdot256^2)+3\cdot1024^3<2^{40}$. A pair of saturated scores sums to at most $2U$. The raw sum of 104 ranks and one infinite tail is at most $105U$ and uses 128 bits. The geometric product including rounding is below $2^{100}+2^{24}$ and also uses 128 bits.

Every affected term is nonnegative. Once a contribution reaches $U$, the whole trial must fail. Stopping the descending sweep there is safe since lowering the cutoff only adds events. With no saturation the final comparison in [line 185](second/envelope.hpp#L185) proves an upper bound **strictly below** $U$ for the normalized sum in units $1/U$, contradicting (1). Failure at any one rate establishes nothing. A single passing rate suffices for the row.

## Reproduction

Run `bash replay/run.sh` from the repository root. The [wrapper](replay/scores.cpp#L25-L39) requires all 61 starting girths, exactly 2,576,295 visited rows and end of input. The [separate arithmetic cross-check](second/spot.py) uses geometric sums and checks every coefficient plus a sample of 315 tail entries. The universal argument for the remaining entries is the bound above.
