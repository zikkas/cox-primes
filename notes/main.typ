#import "landscape-template.typ": *

// Local math helpers for Legendre/Jacobi symbols and modular congruence
#let legendre(a, p) = $lr((#a / #p))$
#let pmod(m) = $(mod #m)$

#show: lecture-notes.with(
  // group: [Number Theory Research Seminar],
  course: [Primes of the Form $x^2 + n y^2$],
  draft: true,
)

#titlepage()

#mainmatter[

  = Motivation, From Fermat to Gauss

  #goals[
    To appreciate the relations between forms, reciprocities and when are we
    able to write a prime $p = x^2 + n y^2$ for a positive integer $n$.
  ]

  == Fermat, Euler and Quadratic Reciprocity

  #goals[
    State Fermat's theorems on primes represented by $x^2 + y^2$, $x^2 + 2y^2$,
    and $x^2 + 3y^2$; understand and be able to discuss the general strategy and
    what obstacles might face us.
  ]

  === Fermat's Theorems and Motivation

  A classical problem in number theory in general is when a prime number can be
  written as a sum of two square integers $p = x^2 + y^2$. This is one of the
  most elementary problems but it carries a lot of technicality and concepts.
  Historically, this was discussed by Fermat along $x^2 + 2 y^2$ and
  $x^2 + 3 y^2$.


  #thm(name: [Fermat's Two-Squares Theorem])[
    An odd prime $p$ can be written as $p = x^2 + y^2$ with $x, y in ZZ$ if and
    only if $p equiv 1 pmod(4)$.
  ] <thm:fermat-two-squares>

  #rem(name: [Analogues for $n = 2$ and $n = 3$])[
    Fermat also stated the corresponding congruence characterizations for
    $n = 2$ and $n = 3$:
    - $p = x^2 + 2y^2 <==> p equiv 1 "or" 3 pmod(8)$,
    - $p = x^2 + 3y^2 <==> p equiv 1 pmod(3) "or" p = 3$.
  ]

  It is nice historical trip to see how Fermat originally wrote about those
  results in correspondence to his contemporaries and how the language developed
  from there.

  You note that if a prime is written in the form $p = x^2 + n y^2$ it is easy
  to see what its equivalence classes are, but the question would be how to
  choose the proper modules and are all of those in our classes to be able to
  come back and get equality or not?

  This is something that will be answered later. For now, let's see proofs of
  those beautiful facts.

  === Euler's Two-Step Strategy

  Later, Euler rediscovered Fermat's results through his correspondence with
  Goldbach and he started trying to prove them.

  #thm(name: [Euler])[
    Let $p$ be an odd prime. Then $p = x^2 + y^2$ for some $x, y in ZZ$ if and
    only if $p equiv 1 pmod(4)$.
  ] <thm:euler-two-squares>

  The forward direction is immediate: since squares modulo $4$ are congruent to
  $0$ or $1$, any sum $x^2 + y^2$ is congruent to $0, 1,$ or $2 pmod(4)$; as $p$
  is odd, we must have $p equiv 1 pmod(4)$. The converse requires significantly
  more work and Euler's idea was to split it into two steps.

  #key[
    Euler's General Strategy for $p = x^2 + y^2$:
    1. Descent Step: If $p divides x^2 + y^2$ with $gcd(x, y) = 1$, then
      $p = a^2 + b^2$ for some $a, b in ZZ$.
    2. Reciprocity Step: If $p equiv 1 pmod(4)$, then there exist $x, y in ZZ$
      with $gcd(x, y) = 1$ such that $p divides x^2 + y^2$.
  ]

  #lem(name: [Descent])[
    Suppose $N = a^2 + b^2$ is a sum of two relatively prime squares (i.e.
    $gcd(a, b) = 1$), and suppose $q = x^2 + y^2$ is a prime divisor of $N$.
    Then $N slash q$ is also a sum of two relatively prime squares.
  ] <lem:euler-descent>

  #proof[
    Write $N = a^2 + b^2$ with $gcd(a, b) = 1$ and $q = x^2 + y^2$. Note that
    #box($gcd(x, y) = 1$) because $q$ is prime and $x != 0$. Consider the
    identity
    $
      x^2 N - a^2 q & = x^2 (a^2 + b^2) - a^2 (x^2 + y^2) \
                    & = x^2 b^2 - a^2 y^2 = (x b - a y)(x b + a y)
    $

    Since $q$ is prime and divides $x^2 N - a^2 q$, it divides one of the two
    factors. Without loss of generality (replacing $a$ by $-a$ if necessary), we
    may assume $q divides (x b - a y)$, so there exists $d in ZZ$ such that
    $
      x b - a y = d q
    $

    *Claim:* $x divides (a + d y)$. Indeed, multiplying by $y$ gives
    $
      (a + d y) y & = a y + d y^2
                    = (x b - d q) + d y^2 \
                  & = x b - d(x^2 + y^2) + d y^2
                    = x(b - d x)
    $
    Since $gcd(x, y) = 1$, it follows that $x divides (a + d y)$. Write
    $a + d y = c x$ for some $c in ZZ$, so that $a = c x - d y$. Substituting
    this back into $(a + d y) y = x(b - d x)$ yields #box($c x y = x(b - d x)$),
    and since $x != 0$, we obtain $b = d x + c y$.

    Finally, substituting $a = c x - d y$ and $b = d x + c y$ into $N$ gives
    $
      N = a^2 + b^2 & = (c x - d y)^2 + (d x + c y)^2 \
                    & = (c^2 + d^2)(x^2 + y^2) = q(c^2 + d^2),
    $
    so $N / q = c^2 + d^2$. Any common divisor of $c$ and $d$ would divide both
    $a = c x - d y$ and $b = d x + c y$, contradicting $gcd(a, b) = 1$. Hence
    $gcd(c, d) = 1$.
  ]

  The following outline complete the descent step proof.

  #prfout[
    Suppose $p divides x_0^2 + y_0^2$ with $gcd(x_0, y_0) = 1$. Reducing
    $x_0, y_0$ modulo $p$ into the interval $[-p/2, p/2]$ produces $x, y$ with
    $gcd(x, y) = 1$ and #box($N = x^2 + y^2 = m p < p^2 slash 2$), so
    $1 <= m < p$. If $m = 1$, then $p = x^2 + y^2$. Otherwise, every prime
    divisor $q divides m$ satisfies $q < p$ and $q divides x^2 + y^2$, so by
    induction $q$ is a sum of two squares; repeatedly applying
    @lem:euler-descent divides out all prime factors of $m$, leaving $p$ as a
    sum of two squares.
  ]

  This is the classical descent argument. It is called descent due to the fact
  that we are descending along the prime factors until we hit the lower limit.

  Proving the reciprocity step took more time from euler and it was not done
  until 1749.

  #proof(qed: true)[
    Proof of @thm:euler-two-squares (Reciprocity Step): Assume
    $p equiv 1 pmod(4)$ and write #box($p = 4k + 1$) with $k >= 1$. For every
    nonzero $x in (ZZ \/ p ZZ)^times$, Fermat's Little Theorem gives
    $
      x^(4k) - 1 = (x^(2k) - 1)(x^(2k) + 1) equiv 0 pmod(p)
    $
    Since $ZZ \/ p ZZ$ is a field, the polynomial $x^(2k) - 1$ has at most $2k$
    roots in $(ZZ \/ p ZZ)^times$, whereas $|(ZZ \/ p ZZ)^times| = 4k$.
    Consequently, there exists $x equiv.not 0 pmod(p)$ with
    $x^(2k) - 1 equiv.not 0 pmod(p)$, which forces
    $
      (x^k)^2 + 1^2 = x^(2k) + 1 equiv 0 pmod(p)
    $
    Thus $p divides (x^k)^2 + 1^2$ with $gcd(x^k, 1) = 1$, and the Descent Step
    concludes $p = a^2 + b^2$.
  ]

  #rem(name: [Analogous Descent and Reciprocity for $n = 2, 3$])[
    The exact same two-step architecture proves Fermat's assertions for $n = 2$
    and $n = 3$:
    - Descent: If $p divides x^2 + 2y^2$ (resp. $p divides x^2 + 3y^2$) with
      $gcd(x, y) = 1$, then #box($p = a^2 + 2b^2$) (resp. $p = a^2 + 3b^2$).
    - Reciprocity: If $p equiv 1, 3 pmod(8)$ (resp. $p equiv 1 pmod(3)$ or
      $p = 3$), then $p divides x^2 + 2y^2$ (resp. $p divides x^2 + 3y^2$) for
      some coprime $x, y in ZZ$.
  ]

  This remarkable fact and strategy as show above worked for $n = 1,2,3$ but
  when Euler tried it on $n = 5$ it failed and so our goal now becomes

  #goals[
    Examine the descent and reciprocity steps for general $n > 0$, reformulate
    reciprocity via the Legendre symbol, establish the equivalence with the Law
    of Quadratic Reciprocity, and introduce the Kronecker character $chi$.
  ]

  === The General Case $p = x^2 + n y^2$

  For arbitrary $n in ZZ_(>0)$, we have the multiplicative composition identity
  $
    (x^2 + n y^2)(z^2 + n w^2) = (x z plus.minus n y w)^2 + n(x w minus.plus y z)^2
  $

  #qst(name: [Obstruction to General Descent])[
    How are the prime divisors of $x^2 + n y^2$ represented? For $n >= 5$, a
    prime divisor $q divides x^2 + n y^2$ need not itself have the form
    $a^2 + n b^2$, and if that is the case what can we do. This motivates the
    need for quadratic (binary) forms which tell us what form does those primes
    take.
  ]

  On the other hand, the reciprocity step extends cleanly for every $n$ using
  the Legendre symbol.

  #def(name: [Legendre Symbol])[
    Let $p$ be an odd prime and $a in ZZ$. The Legendre symbol $legendre(a, p)$
    is defined by
    $
      legendre(a, p) = cases(
        0 & "if" p divides a,
        1 & "if" p divides.not a "and" exists x in ZZ "with" x^2 equiv a pmod(p),
        -1 & "if" p divides.not a "and" forall x in ZZ\, x^2 equiv.not a pmod(p)
      )
    $
  ] <def:legendre>

  #lem(name: [Divisibility Criterion via Legendre Symbol])[
    Let $n$ be a nonzero integer and $p$ an odd prime with $p divides.not n$.
    Then
    $
      p divides x^2 + n y^2 "with" gcd(x, y) = 1
      <==> legendre(-n, p) = 1
    $
  ] <lem:legendre-divisibility>

  #proof[
    If $p divides x^2 + n y^2$ with $gcd(x, y) = 1$, then $p divides.not y$
    (otherwise $p divides x$ as well). Letting $y^(-1)$ denote an inverse of $y$
    modulo $p$, we obtain $(x y^(-1))^2 equiv -n pmod(p)$, so
    $legendre(-n, p) = 1$.

    Conversely, if $x^2 equiv -n pmod(p)$, taking $y = 1$ gives
    $p divides x^2 + n y^2$ with $gcd(x, 1) = 1$.
  ]

  === Quadratic Reciprocity as a Congruence Condition Modulo $4n$

  By @lem:legendre-divisibility, the reciprocity step asks whether there is a
  congruence condition $p equiv alpha, beta, dots pmod(4n)$ characterizing
  $legendre(-n, p) = 1$.

  #conj(name: [Euler's Congruence Formulation])[
    Let $p$ and $q$ be distinct odd primes. Then $legendre(q, p) = 1$ if and
    only if #box($p equiv plus.minus beta^2 pmod(4q)$) for some odd integer
    $beta$.
  ] <conj:euler-qr>

  #prop(name: [Equivalence with Quadratic Reciprocity])[
    For distinct odd primes $p$ and $q$, @conj:euler-qr is equivalent to the Law
    of Quadratic Reciprocity:
    $
      legendre(p, q) legendre(q, p) = (-1)^((p-1)/2 dot (q-1)/2)
    $
  ] <prop:qr-equivalence>

  #proof[
    Define $p^* = (-1)^((p-1)/2) p$. Using the first supplement
    $legendre(-1, q) = (-1)^((q-1)/2)$ and multiplicativity of the Legendre
    symbol, the Law of Quadratic Reciprocity is equivalent to
    $
      legendre(p^*, q)
      = legendre(-1, q)^((p-1)/2) legendre(p, q)
      = (-1)^((p-1)/2 dot (q-1)/2) legendre(p, q)
      = legendre(q, p).
    $
    Therefore, $legendre(q, p) = 1 <==> legendre(p^*, q) = 1$, which holds if
    and only if $p^* equiv beta^2 pmod(q)$ for some $beta in ZZ$ with
    $q divides.not beta$. Replacing $beta$ by $beta + q$ if necessary, we may
    assume $beta$ is odd, so #box($beta^2 equiv 1 pmod(4)$). Because
    $p^* = (-1)^((p-1)/2) p equiv 1 pmod(4)$ holds for every odd prime $p$, the
    Chinese Remainder Theorem (as $gcd(4, q) = 1$) gives
    $
      p^* equiv beta^2 pmod(q)
      <==> p^* equiv beta^2 pmod(4q)
      <==> p equiv plus.minus beta^2 pmod(4q)
    $
    Finally, multiplicativity of $legendre(dot, p)$ together with the Chinese
    Remainder Theorem extends this characterization from primes $q$ to general
    $legendre(-n, p) = 1$ as a congruence condition modulo $4n$.
  ]

  #wide[
    #tbl(
      caption: [Explicit congruence characterizations of $legendre(a, p) = 1$
        for odd primes $p divides.not 2a$.],
      table(
        columns: (auto, 1fr, auto, 1fr),
        align: (center, left, center, left),
        [*Condition*],
        [*Congruence on $p$*],
        [*Condition*],
        [*Congruence on $p$*],

        [$legendre(-3, p) = 1$],
        [$p equiv 1, 7 pmod(12)$],
        [$legendre(3, p) = 1$],
        [$p equiv plus.minus 1 pmod(12)$],

        [$legendre(-5, p) = 1$],
        [$p equiv 1, 3, 7, 9 pmod(20)$],
        [$legendre(5, p) = 1$],
        [$p equiv plus.minus 1, plus.minus 11 pmod(20)$],

        [$legendre(-7, p) = 1$],
        [$p equiv 1, 9, 11, 15, 23, 25 pmod(28)$],
        [$legendre(7, p) = 1$],
        [$p equiv plus.minus 1, plus.minus 3, plus.minus 9 pmod(28)$],

        [$legendre(6, p) = 1$],
        [$p equiv plus.minus 1, plus.minus 5 pmod(24)$],
        [$legendre(-n, p) = 1$],
        [Subgroup of $(ZZ \/ 4n ZZ)^times$],
      ),
    )
  ]

  === The Kronecker Character $chi$

  #lem(name: [Kronecker Character])[
    Let $D equiv 0 "or" 1 pmod(4)$ be a nonzero integer. There exists a unique
    group homomorphism
    $
      chi : (ZZ \/ D ZZ)^times -> {plus.minus 1}
    $
    such that $chi([p]) = legendre(D, p)$ for all odd primes $p divides.not D$.
    Furthermore,
    $
      chi([-1]) = cases(
        1 & "if" D > 0,
        -1 & "if" D < 0
      )
    $
  ] <lem:kronecker-char>

  Before being able to prove this will an extra definition

  #def(name: [Jacobi Symbol])[
    For relatively prime integers $m > 0$ and $M$, we define the Jacobi symbol
    as follows
    $
      legendre(M, m) = product_(i = 1)^r legendre(M, p_i)
    $
    Where $m = p_1 dots.c p_r$ is the prime factorisation of $m$.
  ]

  #prop(name: [Periodicity of the Jacobi Symbol])[
    If $D equiv 0 "or" 1 pmod(4)$ and $m equiv n pmod(D)$ with $gcd(m, D) = 1$,
    then the Jacobi symbols coincide:
    $
      legendre(D, m) = legendre(D, n)
    $
  ] <prop:jacobi-periodicity>

  == Binary Quadratic Forms and Genus Theory

  #goals[
    Define primitive binary quadratic forms, discriminants, and proper
    equivalence; prove Lagrange's reduction theorem and finiteness of the class
    number $h(D)$; and formulate Lagrange's genus theory when $h(D) > 1$.
  ]

  === Quadratic Forms, Equivalence, and Discriminants

  #def(name: [Binary Quadratic Form & Primitivity])[
    An integral *binary quadratic form* is a polynomial
    $
      f(x, y) = a x^2 + b x y + c y^2, quad a, b, c in ZZ,
    $
    with *discriminant* $D = b^2 - 4 a c equiv 0 "or" 1 pmod(4)$. The form $f$
    is *primitive* if $gcd(a, b, c) = 1$. Every nonzero quadratic form is an
    integer multiple of a primitive form.
  ] <def:bqf>

  #def(name: [Representation & Proper Representation])[
    An integer $m in ZZ$ is *represented* by $f(x, y)$ if $m = f(x, y)$ for some
    $(x, y) in ZZ^2$. It is *properly represented* by $f(x, y)$ if there exists
    $(x, y) in ZZ^2$ with $gcd(x, y) = 1$ such that $m = f(x, y)$.
  ] <def:representation>

  #def(name: [Proper and Improper Equivalence])[
    Two forms $f(x, y)$ and $g(x, y)$ are *equivalent* if there exist
    $p, q, r, s in ZZ$ such that
    $
      f(x, y) = g(p x + q y, r x + s y) quad "with" quad p s - q r = plus.minus 1.
    $
    The equivalence is *proper* (via $"SL"_2(ZZ)$) if $p s - q r = 1$, and
    *improper* if $p s - q r = -1$.
  ] <def:equivalence>

  #exm(name: [Opposite Forms $a x^2 plus.minus b x y + c y^2$])[
    The forms $a x^2 + b x y + c y^2$ and $a x^2 - b x y + c y^2$ are always
    improperly equivalent via $(x, y) |-> (x, -y)$. Whether they are *properly*
    equivalent depends on the form:
    - $2x^2 + 2 x y + 3y^2$ and $2x^2 - 2 x y + 3y^2$ are properly equivalent
      via $(x, y) |-> (x - y, y)$.
    - $3x^2 + 2 x y + 5y^2$ and $3x^2 - 2 x y + 5y^2$ are *not* properly
      equivalent; they represent distinct proper classes of discriminant
      $D = -56$.
  ]

  #lem(name: [Proper Representation as Leading Coefficient])[
    A form $f(x, y)$ properly represents $m in ZZ$ if and only if $f(x, y)$ is
    properly equivalent to $m x^2 + B x y + C y^2$ for some $B, C in ZZ$.
  ] <lem:leading-coeff>

  #scratchpad(title: [Substitution & Discriminant Identities])[
    Under $(x, y) |-> (p x + q y, r x + s y)$ with $p s - q r = 1$:
    $
      f(p x + q y, r x + s y)
      = f(p, r) x^2 + (2 a p q + b(p s + q r) + 2 c r s) x y \ + f(q, s) y^2
    $
    Completing the square yields
    $
      4 a f(x, y) = (2 a x + b y)^2 - D y^2,
    $
    showing that when $D < 0$ and $a > 0$, $f(x, y) > 0$ for all
    $(x, y) != (0, 0)$ (so $f$ is *positive definite*).
  ]

  #lem(name: [Representability by Forms of Discriminant $D$])[
    Let $D equiv 0 "or" 1 pmod(4)$ and let $m in ZZ$ be odd and relatively prime
    to $D$. Then $m$ is properly represented by a primitive form of discriminant
    $D$ if and only if $D$ is a quadratic residue modulo $m$.
  ] <lem:rep-disc-D>

  #cor[
    Let $n in ZZ_(>0)$ and let $p divides.not n$ be an odd prime. Then
    $
      legendre(-n, p) = 1
      <==> p "is represented by a primitive form of discriminant" D = -4n
    $
  ] <cor:legendre-to-form>

  === Lagrange's Reduction Theory and the Class Number $h(D)$

  #def(name: [Reduced Positive Definite Form])[
    A primitive positive definite binary quadratic form
    $f(x, y) = a x^2 + b x y + c y^2$ ($a > 0$, $D = b^2 - 4 a c < 0$) is
    *reduced* if
    $
      |b| <= a <= c, quad "and" quad b >= 0 "whenever" |b| = a "or" a = c
    $
  ] <def:reduced-form>

  #thm(name: [Lagrange's Reduction Theorem])[
    Every primitive positive definite binary quadratic form is properly
    equivalent to a unique reduced form.
  ] <thm:lagrange-reduction>

  #thm(name: [Finiteness of the Class Number $h(D)$])[
    Let $D < 0$ with $D equiv 0 "or" 1 pmod(4)$. The *class number* $h(D)$—the
    number of proper equivalence classes of primitive positive definite forms of
    discriminant $D$—is finite and equals the number of reduced forms of
    discriminant $D$.
  ] <thm:class-number-finite>

  #proof[
    For any reduced form $a x^2 + b x y + c y^2$ of discriminant $D < 0$, the
    inequalities $|b| <= a <= c$ imply $b^2 <= a^2 <= a c$, and hence
    $
      -D = 4 a c - b^2 >= 4 a^2 - a^2 = 3 a^2
      ==> 1 <= a <= sqrt((-D) / 3)
    $
    Thus there are only finitely many choices for $a in ZZ_(>0)$. For each such
    $a$, there are finitely many integers $b$ with $|b| <= a$, and each pair
    $(a, b)$ uniquely determines $c = (b^2 - D) / (4 a)$.
  ]

  #prop[
    Let $n > 0$ and let $p divides.not n$ be an odd prime. Then
    $legendre(-n, p) = 1$ if and only if $p$ is represented by one of the
    $h(-4n)$ reduced forms of discriminant $-4n$.
  ] <prop:rep-by-reduced>

  #thm(name: [Kernel Characterization])[
    Let $D equiv 0 "or" 1 pmod(4)$ be negative, and let
    $chi : (ZZ \/ D ZZ)^times -> {plus.minus 1}$ be the Kronecker character of
    @lem:kronecker-char. For an odd prime $p divides.not D$,
    $
      [p] in ker(chi)
      <==> p "is represented by one of the" h(D) "reduced forms of discriminant" D.
    $
  ] <thm:ker-chi>

  #thm(name: [Class Number One Discriminants])[
    For $n in ZZ_(>0)$, we have $h(-4n) = 1$ if and only if
    $
      n in {1, 2, 3, 4, 7}
    $
  ] <thm:class-number-one>

  #key[
    Whenever $h(-4n) = 1$, $x^2 + n y^2$ is the *unique* reduced form of
    discriminant $-4n$, so $p = x^2 + n y^2 <==> legendre(-n, p) = 1$. When
    $h(-4n) > 1$, $legendre(-n, p) = 1$ only places $p$ among the $h(-4n)$
    reduced forms; separating them requires *Lagrange's Genus Theory*.
  ]

  === Lagrange's Genus Theory

  Lagrange classified forms of discriminant $D$ by grouping them into *genera*
  according to the residue classes in $(ZZ \/ D ZZ)^times$ that they represent.

  #exm(name: [Genera for $D = -20$ and $D = -56$])[
    - *Case $D = -20$ ($n = 5$, $h(-20) = 2$):* Each genus contains a single
      reduced form, so congruences modulo $20$ completely separate them for odd
      primes $p != 5$:
      $
                 p = x^2 + 5y^2 & <==> p equiv 1 "or" 9 pmod(20) \
        p = 2x^2 + 2 x y + 3y^2 & <==> p equiv 3 "or" 7 pmod(20)
      $
    - *Case $D = -56$ ($n = 14$, $h(-56) = 4$):* The four reduced forms split
      into two genera of two forms each for odd primes $p != 7$:
      $
        p = x^2 + 14y^2 "or" p = 2x^2 + 7y^2
        &<==> p equiv 1, 9, 15, 23, 25, 39 pmod(56), \
        p = 3x^2 plus.minus 2 x y + 5y^2
        &<==> p equiv 3, 5, 13, 19, 27, 45 pmod(56)
      $
  ]

  #def(name: [Principal Form])[
    Given a negative integer $D equiv 0 "or" 1 pmod(4)$, the *principal form* of
    discriminant $D$ is defined to be
    $
      f_0(x, y) = cases(
        x^2 - D / 4 y^2 & "if" D equiv 0 pmod(4)\,,
        x^2 + x y + (1 - D) / 4 y^2 & "if" D equiv 1 pmod(4)\,.
      )
    $
  ] <def:principal-form>

  #lem(name: [Subgroup and Coset Structure of Genera])[
    Let $D equiv 0 "or" 1 pmod(4)$ be negative, let
    $ker(chi) subset (ZZ \/ D ZZ)^times$ be the kernel of the Kronecker
    character, and let $f(x, y)$ be a primitive form of discriminant $D$.
    1. The residue classes in $(ZZ \/ D ZZ)^times$ represented by the principal
      form $f_0(x, y)$ form a subgroup $H subset ker(chi)$.
    2. The residue classes in $(ZZ \/ D ZZ)^times$ represented by $f(x, y)$ form
      a coset $H'$ of $H$ in $ker(chi)$.
  ] <lem:genus-cosets>

  #lem(name: [Coprime Representation])[
    Given any primitive binary quadratic form $f(x, y)$ and any nonzero integer
    $M$, $f(x, y)$ properly represents at least one integer relatively prime to
    $M$.
  ] <lem:coprime-rep>

  #thm(name: [Main Theorem of Genus Theory])[
    Assume $D equiv 0 "or" 1 pmod(4)$ is negative, and let $H subset ker(chi)$
    be the subgroup represented by the principal form. If $H'$ is a coset of $H$
    in $ker(chi)$ and $p divides.not D$ is an odd prime, then $[p] in H'$ if and
    only if $p$ is represented by a reduced form of discriminant$D$ in the genus
    corresponding to $H'$.
  ] <thm:genus-theory>

  #cor(name: [Principal Genus Criterion for $x^2 + n y^2$])[
    Let $n in ZZ_(>0)$ and let $p$ be an odd prime. Then $p$ is represented by a
    form of discriminant $-4n$ in the principal genus if and only if there
    exists an integer $beta$ such that
    $
      p equiv beta^2 pmod(4n) quad "or" quad p equiv beta^2 + n pmod(4n)
    $
  ] <cor:principal-genus>

  #exr(name: [Cox §2 Problem Set])[
    Work through the corresponding exercises from Cox, *Primes of the Form
    $x^2 + n y^2$*, Section 2:
    - *Regular:* Exercises 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.9.
    - *Essential:* Exercises 2.8, 2.10, 2.11, 2.12.
  ]

]

#backmatter[
  #list-of-theorems()
  #list-of-definitions()
  #list-of-exercises()
]
