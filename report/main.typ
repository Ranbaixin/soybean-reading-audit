#import "style.typ": *
#show: shell


#let duo_plot(rows,limit:10.0,unit:"%",pre:[Test],title:[Change in squared error],places:2)={
    let strokezero=rgb("#768f8d")
    let bar(v)=layout(size=>{
       let w=size.width
       let bw=w*calc.abs(v)/(2*limit)
       assert(bw<=w/2)
       box(width:w,height:13.2pt,{
         place(left+horizon,rect(fill:paper,width:w,height:1.5pt,stroke:none))
         place(left+horizon,dx:w/2,rect(width:.6pt,height:13.2pt,fill:strokezero,stroke:none))
         if v!=0 {
           place(left+horizon,dx:if v>0 {w/2} else {w/2-bw},
             rect(height:7.2pt,width:bw,fill:if v>0 {rust} else {ocean},stroke:none))
         }
       })
    })
    table(columns:(auto,1fr,auto),stroke:none,inset:(x:5pt,y:2.6pt),align:(left+horizon,left+horizon,right+horizon),
      label(pre),align(center,label(title)),label([vs local]),
      ..rows.map(r=>(text(size:11pt,r.at(0)),bar(r.at(1)),text(size:11pt,weight:"bold",signed(r.at(1),d:places)+unit))).flatten())
}

#let read(name) = csv("../analysis/"+name+".csv",row-type:dictionary)
#let extra(name) = csv("../checks/"+name+".csv",row-type:dictionary)
#let E=read("evaluation")
#let Y=read("years")
#let A=read("calibration")
#let H=read("support")
#let D=read("deletion")
#let O=read("roles")
#let R=extra("regret")
#let J=extra("interval")
#let F=extra("fixed")
#let bks=("3","5","9","15")
#let value(k,co:"late_EE")=E.find(z=>z.k==k and z.cohort==co)
#let trial(k)=value(k)
#let share(x)=percent(float(x)-1,digits:2)
#let change(x)=signed((float(x)-1)*100,d:2)+"%"
#let pct(x)=num(float(x)*100,d:2)+"%"
#let param(k)=A.find(z=>z.k==k)
#let revlink(label)=if draft {mark("REVISION PENDING")} else {site(repo+"/tree/"+rev,label)}
#let guide(t)=block(inset:(x:10pt,y:8pt),above:9pt,below:8pt,width:100%,fill:paper)[
  #set par(leading:.45em)
  #text(size:12.1pt,fill:slate,t)]
#let sma(t)=text(size:11.2pt,fill:slate,t)
#let ecell(a,b,c)=block(width:100%,inset:9pt,fill:c,[
    #set par(leading:.2em)
    #text(weight:"bold",size:19pt,a)
    #linebreak()
    #text(size:10.8pt,fill:slate,b)])
#let strip(a,b,c)=grid(columns:(1fr,1fr,1fr),gutter:8pt,a,b,c)
#let st(k,u)=start(k,u.at(0),u.at(1))
#let paired=("late_EE","late_WW","late_EW")
#let side(t)=if t=="late_EE" {"E with E"}else if t=="late_EW" {"E with W"}else{"W with W"}

#rect(width:33mm,height:3pt,stroke:none,fill:ocean)
#v(4pt)
#block[
  #set par(leading:.23em)
  #text(size:26pt,weight:"bold",title)
]
#v(3pt)
#text(size:13.4pt,weight:"bold",fill:ocean)[Ran Baixin] #h(10pt) #sma[#day   ·   Technical report   ·   Version 1.0.0]
#v(9pt)
#lead[Suppose one soybean yield estimate is missing from an archive. Is it worth spending two of three available reads on a second site that lists the same entries?]
#strip(
  ecell("−7.88%",[3 mixed vs 1 local],paper),
  ecell("+38.17%",[3 mixed vs 3 local],sand),
  ecell("−4.42%",[15 mixed vs 15 local],mint)
)
#small[Relative changes in expected squared error. Each comparison uses the same masking distribution. Positive values mean the mixed plan did worse.]

A reader can use the other site to compare the hidden entry with a peer. That contrast helps against a single local observation. Three local peers set a harder benchmark. Our equal-cost test reverses the apparent gain at three reads. A rule chosen from earlier trials does earn a modest gain at fifteen.

We derive a threshold for using a second site under a fixed budget. We then ask how the decision changes when the target site receives a different weight, information from the donor weakens, or the reader cares about regret relative to the best rule for each possible population.

#note[Scope.][The task reconstructs an already reported, adjusted mean after harvest. We do not predict a future crop, measure the cost of conducting a trial or recommend changes to field practice.]
#sub[How the fifteen-read choice travels]
#duo_plot(paired.map(co=>(side(co),(float(value("15",co:co).policy_ratio)-1)*100)),limit:5.0,pre:[Later pairs],title:[Lower ←       zero       → Higher])
#small[The benefit fades across the administrative boundary. Each horizontal scale spans ±5%. The historical rule was chosen on earlier W pairs.]
#v(1fr)
#sma[Source   #cite("10.32614/CRAN.package.SoyURT",[Krause and Beavis, SoyURT 1.0.0]). OpenAI Codex (GPT-6) assisted. The report has not undergone peer review. Sources and access appear on the last page.]

#start("02","Observation model",[What does a read buy?])
#lead[A read reveals one existing mean for a specific entry at a specific site on one trial sheet. Reading the same entry at both sites costs two units.]

Let $X$ be the local vector and $Y$ the second site's vector, restricted to entry keys that the sites share. Choose a target uniformly. Hide its local value and permute the remaining common identities uniformly into peer roles. Each comparison starts with an empty cache. The reader knows which entries are available, and obtaining that roster costs nothing in this model.

#sub[One masked entry and three reads]
#tab(([Rule],[Local site],[Second site],[Cost]),(
  ([Cheap benchmark],[$X_1$],[—],1),
  ([Equal-cost local],[$X_1, X_2, X_3$],[—],3),
  ([Mixed],[$X_1$],[$Y_0, Y_1$],3),
),widths:(1.42fr,1fr,1fr,.5fr),lefts:(0,1,2),highlight:(2,))
#small[Subscript zero denotes the target. A single subscript always denotes the same entry across the two columns. The first row is deliberately underfunded.]

The mixed estimate is $X_1+b(Y_0-Y_1)$. It adds a donor contrast to a local level. If levels vary between sites, subtracting the donor peer removes an arbitrary site offset. The budget-matched local alternative is the average of three local peers.

#note[Decision class.][We compare linear rules with common coefficients fixed before the draw. A local offset must pass through to the estimate and a donor offset must cancel. The rule cannot choose a peer after looking at its value.]
#small[This model excludes nonlinear predictors, entry-specific fits, site-specific coefficients, selective purchasing and sharing one read across multiple targets. The results need not carry over to those settings.]

#start("03","Data and chronology",[A later panel with different sites])
#lead[We fitted the rule on 16 years in one group of administrative units. The main test changes both the years and the set of sites.]

A sheet is one year, exact trial code and maturity group. Remove check entries and records combining multiple trial labels. Require 16 common entries for a pair at every budget. The two groups E and W divide twelve administrative units into five and seven respectively. Coverage informed one assignment, so selection of this split was exploratory. The labels imply no specific distance.

#tab(([Panel],[Years],[Sites],[Sheets],[Pair uses],[Roster uses]),H.filter(z=>z.cohort in ("early_WW","late_EE","late_WW","late_EW")).map(z=>(
  if z.cohort=="early_WW"{[Fit · W with W]}else{[Later · #side(z.cohort)]},
  z.years,z.sites,z.sheets,comma(int(z.pairs)),comma(int(z.matched_repetitions)))),
  font:9.55pt,highlight:(3,))
#small[Each use counts an occurrence within a sheet. Roster uses sum common-list sizes. The same site or reported mean can contribute repeatedly.]

#sub[What entered the decision]
The fit used W with W in 1989–2004. Remove every literal key appearing anywhere in the historical W records from later panels, including keys from the trials and checks excluded above. This removed 171 otherwise eligible later records. Matching a literal key cannot rule out aliases.

The test window spans 2005–2019. E with E first qualifies in 2006. Its 238 pair occurrences involve 57 distinct site pairs, 4,262 distinct retained site-year-entry reports and 1,068 entry keys. The main test has no nominal year, site or literal entry key in common with the fit.

#guide[The raw file was available during design. The local plan followed coverage checks. Numerical fitting used historical W values only. The decisions were recorded locally before evaluating later outcomes. This sequence is documented in the repository and was never externally preregistered.]

#start("04","Estimand",[Average over the mask exactly])
#lead[Each represented year has equal weight. Within a year, choose a sheet uniformly, then a pair uniformly, then the direction with equal probability.]

For a roster of size $N$, calculate the two sample variances and the covariance with divisor $N-1$. Average those quantities over the design to get $A,B,C$. Symmetry gives $A=B$. Use $h=C/A$ and measure squared errors in units of $A$. This ratio of averaged moments can differ from an average of correlations.

#sub[Why the risk is a quadratic]
Let $u_i$ and $v_i$ be the local and donor coefficients of prediction error. The hidden local target has coefficient $-1$. Each vector sums to zero. After centering the reports at each site, a product at one random identity has expectation $(N-1)/N$ times its sample moment. A product at two distinct identities has expectation $-1/N$ times that moment. The zero sums cancel the common correction.
$ R(h) = sum_i u_i^2 + sum_i v_i^2 + 2 h sum_i u_i v_i . $
Uniform permutations therefore give an exact conditional expected loss using only second moments. The calculation requires no independence among trial outcomes.

#sub[What happens without the matching target?]
If the reader never buys $Y_0$, write the peer weights as $l_i,r_i$. Then
$ R = 1 + sum_i (l_i + h r_i)^2 + (1-h^2) sum_i r_i^2 >= 1 + 1/k . $
At most $k$ different peer identities occur, and $sum_i (l_i+h r_i)=1$. The sum-of-squares inequality gives the bound. The mean of $k$ local peers attains it.
#note[Scale.][From page 6 onward the tables divide risk by $1+1/k$. The all-local rule then has loss 1 at every budget.]

#start("05","Allocation",[When can another site help?])
#lead[At budget $k>=3$, a mixed plan can strictly improve on the local mean exactly when $abs(h) > 2 / sqrt(k^2+3)$, under the class on page 2.]

After buying the donor target, spend $n$ reads on local peers and $m$ on donor peers, where $n+m+1=k$. Let $r$ count shared peer identities. Write $x=h^2<1$. Completing the square for the donor target leaves $1-x$ plus a positive quadratic with two sum constraints. With $g=r/(1-x)$, the two-constraint inverse calculation gives
$ K = mat(n+g x,-g h; -g h,m+1+g x), quad q=vec(1,-h), $
$ R_* = 1-x+q^T K^(-1) q
      = 1-x+frac(m+1+x(n-r), n(m+1)+g x (k-r)). $
The matrix is the constraint matrix times the inverse quadratic form times the transposed constraint matrix. Each matched peer supplies a two-by-two inverse block. Unmatched reads supply a unit diagonal term.

The numerator is nonincreasing and the denominator is nondecreasing with $r$. Use all possible overlap. If $n<m$, the risk becomes $(1-x)(1+1/n)$. Keeping $n$ matched peers and moving the extra donor reads to local peers can only help. For $n>=m>=1$ the result reduces to
$ R_m(x) = frac(1-x, 1-(1-x)/(n+1)-x/(m+1)). $

#sub[Compare with the local mean]
Put $D_m=k(n+1)(m+1)-(k+1)(n-m)$. Improvement requires $x>(m+1)^2/D_m$. The first crossing occurs at $m=1$ because
$ (m+1)^2(k^2+3)-4D_m=(m-1)(k^2(m-1)+4m k+3m+1) >= 0. $
#small[At equality the local mean is still optimal. The result assumes positive variance, a common roster with at least $k+1$ entries, and equal probabilities for the two directions. The derivation in the source package also covers known unequal marginal scales.]
#start("06","Historical choice",[A formula for the reading order])
#lead[The historical W pairs give $h_0=0.306595$. Freeze this value and choose the integer allocation before evaluating a later pair.]

For a mixed plan with $n>=m$, buy the same $m$ peer identities at both sites. Also buy $n-m$ local peers and the donor target. With $x=h_0^2$, use these weights on the donor target, local-only peers and matched local peers respectively.
$ b=frac(h_0 m(n+1),n(m+1)-x(n-m)), quad u=frac(1-h_0 b,n), quad a=u+frac(h_0 b,m). $
Each matched donor peer gets $-b/m$. The local weights sum to one. The donor weights sum to zero. If the best mixed plan fails to beat the local mean at $h_0$, stay local.

#tab(([Reads],[Local],[Donor],[Matched],[Target wt.],[Decision]),A.map(z=>(z.k,z.n,1+int(z.m),z.m,num(float(z.b),d:5),if z.select=="mixed" {[Mix]}else{[Local]})),font:10.3pt,highlight:(2,3))
#small[Read counts and weights in the middle four columns describe the best historical mixed option even when the decision is to stay local. The donor count includes the hidden identity at its second site.]

#sub[Choose the integer without a continuous rounding rule]
For $m>=1$ up to $floor((k-1)/2)$, minimize $(1-x)/(k-m)+x/(m+1)$. Its forward difference is
$ frac(1-x,(k-m)(k-m-1))-frac(x,(m+1)(m+2)). $
The difference increases with $m$. Advance only while it is negative and a further match fits. Combine this with page 5's threshold. The two steps handle ties by choosing fewer donor reads.
#guide[The four main decisions were fixed from the historical fit. This discrete derivation and the interval decisions on pages 11–13 were worked out after inspecting the main results.]

#start("07","Main evaluation",[A cheap comparison can mislead])
#lead[At three reads, the donor contrast cuts error by 7.88% relative to a single local peer. Relative to three local peers it increases error by 38.17%.]

The E-with-E test has $h=0.281877$. Each budget below uses the same pairs and target distribution. The mixed column uses the historical allocation and coefficients even when the decision would have been to stay local. The final column reoptimizes with the test moments and is diagnostic only.

#tab(([Reads],[Mixed ratio],[Decision],[Chosen ratio],[Hindsight]),bks.map(k=>{
   let r=trial(k)
   (k,num(float(r.mixed_ratio),d:5),r.policy,num(float(r.policy_ratio),d:5),num(float(r.hindsight_ratio),d:5))
}),font:10.2pt,highlight:(3,))

#sub[What if the reader consults the wrong entry?]
Keep the local peer roles and all weights fixed. First replace only the donor target with a distinct, unused entry. Then make both lists disjoint, so every donor entry has a different identity from every local role. Both controls keep exactly the same cost.

#tab(([Reads],[Right target],[Substitute],[Disjoint],[Match all peers]),bks.map(k=>{
  let z=trial(k)
  (k,change(z.mixed_ratio),change(z.substituted_ratio),change(z.disjoint_ratio),change(z.matched_peers_ratio))
}),font:9.6pt)
#small[Changes in MSE relative to the all-local mean. The last column has a different allocation. It uses equal numbers of local and donor peers with the historical coefficient. All four budgets are odd.]

#note[A practical distinction.][The historical nine-read plan saves about 1.93% with one matched peer. Requiring all four peers to be matched turns the result into a loss. Reading at the second site helps only if those reads displace sufficiently little local information.]

#start("08","Transport",[The same plan on three later panels])
#lead[For the fifteen-read decision, the gain is largest in the group with no calibration sites. Using a donor across the two groups gives a small loss.]

#tab(([Later pairs],[$h$],[9 reads],[15 reads],[First win],[Best case]),paired.map(co=>(
 side(co),num(float(value("9",co:co).rho),d:4),change(value("9",co:co).policy_ratio),change(value("15",co:co).policy_ratio),
 if co=="late_EE" {"7"}else if co=="late_WW" {"11"}else{"None"},
 if co=="late_EE" {"7"}else if co=="late_WW" {"9"}else{"11"})),font:9.4pt,highlight:(0,))
#small[The last columns show the first gain in a post hoc sweep of budgets 3 through 15 for the rule fitted to historical data and an optimally retuned rule. “None” refers only to that range. Later W pairs can contain sites seen in calibration.]

#sub[Why the historical cutoff differs]
At a new symmetric moment $h$, the historical weights give
$ R(h)=P+Q-Z h, quad Z=2 b(1+a), $
$ P=1+m a^2+(n-m)u^2, quad Q=b^2(1+1/m). $
This follows by expanding the quadratic on page 4. When the matching target is replaced, $Z$ falls to $2a b$. With disjoint identities it falls to zero.

#tab(([Reads],[Best-case cutoff],[Frozen cutoff],[Later E–E],[Later E–W]),bks.map(k=>(
  k,num(calc.sqrt(float(param(k).threshold)),d:4),num(float(trial(k).mixed_break_even),d:4),num(float(trial(k).rho),d:4),
  num(float(value(k,co:"late_EW").rho),d:4))),font:9.5pt)
#small[The frozen mixed action gains when $h$ exceeds its cutoff. The best-case column gives the threshold for $abs(h)$ with optimal weights. Here the relevant moments are positive.]
#note([Transfer limit.],[The cross-group moment 0.19562 sits just below the fifteen-read historical cutoff 0.19871. A small change in the evaluation population could matter more than a new allocation algorithm.],warm:true)

#start("09","Stability over time",[A pooled gain still admits losing years])
#lead[Among 14 represented test years, the nine-read plan improves on the local mean in 10. At fifteen reads the count rises to 11.]
#let yearly=Y.filter(x=>x.k=="15")
#duo_plot(yearly.map(z=>(z.year,(float(z.mixed_ratio)-1)*100)),limit:13,pre:[Year],title:[Lower error ←       zero       → Higher error])
#small[Fifteen reads. The scale spans ±13%. Each comparison uses only that year's eligible E-with-E pairs and the original historical rule. The pooled ratio divides two pooled losses, so it need not equal the mean of these plotted changes.]

#sub[Coverage beyond the common list]
In the wider frame, require 16 retained entries at the target site only. This gives 489 directed pair occurrences, including 476 with at least 16 shared entries. Draw the hidden identity from the full local roster. If a mixed plan is unavailable, take the all-local fallback.

#guide[The mixed action covers 97.58% of target mass. Against an all-local rule using the entire retained local roster, MSE ratios become 0.97932 at nine reads and 0.95471 at fifteen. Both comparisons still require a reported outcome for evaluation.]

#start("10","Dependence",[Who gets to be the target?])
#lead[One site receives 29.10% of target probability and 33.66% of expected all-local loss. Changing the sampling rule can reverse the nine-read result.]

#let role(w,k)=O.find(q=>q.region=="EE" and q.weighting==w and q.k==k)
#let rnames=(("main","Year, sheet, pair"),("pairs","Equal pair occurrences"),("target_site","Equal target sites"),("fair_after_site","Same pair masses, fair direction"))
#tab(([Sampling rule],[9 reads],[15 reads]),rnames.map(z=>(z.at(1),change(role(z.at(0),"9").mixed_ratio),change(role(z.at(0),"15").mixed_ratio))),font:10.3pt,highlight:(2,))
#small[Selecting a site first changes the induced year, sheet and pair masses. Keeping those pair masses and restoring equal direction weights barely changes the result. Fixed historical weights apply throughout.]

#sub[What survives deletion?]
At either budget, omitting any one test site or year preserves a gain. Omitting one site and one year together reverses five of 196 choices at nine reads. At fifteen every combined omission retains a gain of at least 1.20%, rounded. The 52 historical omissions retain all four local-versus-mixed choices.

#sub[Shared importance factors]
Give each test site and year one multiplier in $[1,L]$. Multiply a pair occurrence's mass by its year factor and both site factors, then normalize. Every reuse shares these factors. The sign of excess loss depends on a numerator affine in each factor separately. Choose adverse year endpoints for each of the 16,384 site corners.

#tab(([Reads],[No reversal through],[A reversal by]),read("shared").filter(q=>q.blocks=="joint" and q.k in ("9","15")).map(z=>(z.k,z.strictly_above,z.at_most)),font:10.1pt)
#small[Bounds on the first possible tie follow from exact integer sign checks. These ranges describe sensitivity to specific changes in weights. They carry no probability or confidence level.]

#let windows=(("omissions","Omissions"),("attenuation","Weaker link"),("sign_unknown","Sign uncertain"))
#let find(t,n,k)=t.find(r=>r.k==k and r.range==n)
#let pairs=windows.map(v=>(("9",v.at(0),v.at(1)),("15",v.at(0),v.at(1)))).join()
#start("11","Post hoc decision analysis",[If the donor relationship weakens])
#lead[Consider a reader willing to assume only that the symmetric moment $h$ lies in an interval. Two natural reading policies now differ.]

#tab(([Scenario],[Lower bound],[Upper bound],[Construction]),(
 ("Omissions","0.26455","0.32503","Historical deletion range"),
 ("Weaker link","0.15330","0.32503","Halve the fit at the low end"),
 ("Sign uncertain","−0.15330","0.32503","Allow a negative relationship")
),widths:(.95fr,.8fr,.86fr,1.65fr),lefts:(0,3),font:9.1pt)
#small[These are scenarios, chosen after the main analysis. We use rational arithmetic on the released decimal summaries. The omissions interval uses 16 leave-year-out and 36 leave-site-out historical fits. It does not guarantee coverage of the next population.]

#sub[Policy 1. Minimize the worst loss]
For an interval $[L,U]$, let $c$ be its point closest to zero. Any action has worst loss at least the optimal loss at $c$. A rule tuned at $c$ attains this bound. Its loss is affine with slope opposite the sign of $c$, or constant for a local decision. Thus its worst point includes $c$. This proves the claim for normalized MSE, allowing randomized plans too.

#tab(([Scenario],[Reads],[Matched peers],[Worst ratio],[E–E],[E–W]),pairs.map(t=>{
  let z=find(J,t.at(1),t.at(0))
  (t.at(2),z.k,z.matched_peers,num(float(z.worst_ratio),d:4),change(z.EE),change(z.EW))
}),font:9.3pt)
#small[The two right columns apply the scenario policies to observed later moments. An interval may exclude an observed value. In particular, both E–W and W–W lie below the omission range.]
#note[Implication.][Allowing the link to weaken leaves only one matched peer at fifteen reads. Allowing its sign to change sends the entire budget back to the local site.]

#start("12","Post hoc decision analysis",[What if the aim is low regret?])
#lead[Policy 2 minimizes the largest avoidable loss if a better-informed reader could have selected the best rule for each value of $h$.]

Write $f_a(h)$ for the MSE ratio of plan $a$ and $V(h)=min_a f_a(h)$ for the best ratio. Loss is affine for a fixed plan or a lottery over plans. The minimum of these lines is concave. Regret $f_a(h)-V(h)$ is convex, so its maximum on $[L,U]$ occurs at an endpoint. Write $ell$ for the chord through the two endpoint values of $V$.

#sub[Lower bound at an interior point]
For any $h$ in the interval, the interpolated endpoint regrets equal $f_a(h)-ell(h)$. Their larger value is at least $V(h)-ell(h)$. One rational point therefore supplies a lower bound against every policy in the class.

#sub[An upper bound that can meet it]
Pick optimal plans at points just to either side of the maximum gap. Their slopes bracket the chord slope. Mix them with probability $p$ on the first, choosing $p$ so the average slope equals the chord slope. This makes the endpoint regrets equal. Each trial uses one complete plan at the same cost. Every feasible mixture supplies an upper bound even if its slopes do not balance exactly.

#guide[The implementation bisects the moment interval and writes the two points, probability and bound pair as exact fractions. The verifier checks the resulting inequalities without relying on the bisection search. Across all 39 comparisons the upper and lower bounds differ by less than $10^(-13)$ units of normalized squared loss.]

#note[At a threshold.][Suppose an optimal local line of slope zero meets a mixed line of slope $g<0$ at $c$. For chord slope $s$ between $g$ and zero, put mass $s/g$ on the mixed plan. Both lines touch $V(c)$, so the common endpoint regret is exactly $V(c)-ell(c)$. This yields the same lower and upper bound.]

#sub[How we bound every fixed plan]
For each feasible matched count $m$, use its own optimizing function on page 5 with the same chord $ell$. A separate interior point or endpoint gives a lower bound for each count. Take the smallest of those bounds. A plan from any one count supplies an upper bound. Partial overlap and donor-heavy plans cannot lower the bound because the comparison on page 5 holds pointwise. The local class covers plans omitting the donor target.

#start("13","Post hoc results",[The value of randomizing a plan])
#lead[At nine reads, uncertainty about the sign produces a certified difference between the best fixed plan and a lottery over plans. The gain depends on the assumed range.]

#tab(([Range],[Reads],[Historic],[Best fixed],[Randomized],[Gap]),pairs.map(t=>{
   let z=find(R,t.at(1),t.at(0))
   let f=find(F,t.at(1),t.at(0))
   (t.at(2),z.k,num(100*float(z.history_regret),d:4),num(100*float(f.fixed_regret),d:4),num(100*float(z.regret_bound),d:4),num(100*float(f.certified_gap),d:4))
}),font:9.3pt,highlight:(4,))
#small[Worst regret multiplied by 100, in percentage points of local MSE. The last column is a certified lower bound on the advantage of randomization, rounded to four decimals. Displayed zeros do not establish equality.]

#sub[Nine reads when the sign is uncertain]
The fixed plan stays local. A feasible randomized policy stays local about 70.01% of the time. On other draws, it uses one matched peer, the donor target and six further local peers. Its mixed option is calibrated at approximately $h=0.218218$, where an optimally tuned mixed action first ties the local mean.

#chart((
   ([Historical rule],15.09577,rust),
   ([Best fixed rule],3.83507,sky),
   ([Randomized rule],2.97868,ocean)
 ),([Rule],[Worst regret, common scale],[Points]),lim:16,places:3)
#small[From 3.8351 to 2.9787 points, with the same number of reads on every draw. This lottery can lose to local sampling for a weak donor. Its worst MSE ratio is about 1.030. A reader minimizing worst loss instead would stay local.]
#note[Limits.][Across 13 budgets and three scenarios, 20 cases have a strictly positive certified gap. These algebraic comparisons condition on the stipulated intervals. Their relevance to new trials is unknown.]

#start("14","Checks and limitations",[What the calculations establish])
#lead[The estimates average over hypothetical masks on a finite archive. We never assign independent sampling status to its repeated entries.]

#tab(([Check],[Coverage],[What was compared]),(
  ([Moment calculation],[23,932 contrasts],[Direct unordered differences and moment formulas]),
  ([Coefficient fit],[8,852 systems],[Constrained normal equations with varying overlap]),
  ([Direct masking],[92 rosters],[Two-role permutations on prime-sized common lists]),
  ([Discrete decision],[3,162 choices],[Forward differences and a search over every feasible count]),
  ([Interval rules],[918 intervals],[Endpoint risks, interior lower bounds and candidate actions]),
  ([Regret],[1,029 patterns],[Independent matrix inverses over overlap and budget choices])
),widths:(1.1fr,1fr,1.72fr),lefts:(0,1,2),font:9.65pt)
#small[On a roster with prime size $N$, the $N(N-1)$ maps $j mapsto s j+t$ modulo $N$, with nonzero $s$, run through each ordered pair of distinct images exactly once for any two distinct positions. This suffices for a squared linear error. The additional computation checked 993,408 errors. Numerical tolerances apply to archive fits.]

#sub[Interpretation]
The source already incorporates selection, quality checks and adjustment. These steps may link reports before the mask is applied. Reports that were never made may be missing for different reasons. A year label does not give the date on which its values became public. We assume no unknown cost of screening rosters, no reuse across targets and no decision to stop early.

#note([What a reader can do.],[State the number of reports consulted. Price an all-local benchmark with the same budget. Specify how a target site enters the evaluation. Report whether matched reads have to come from another group.],warm:true)

#start("15","Prior work",[What is specific to this comparison?])
#lead[The empirical contribution is a controlled change in the comparator and the evaluation population. The analytical part studies what that change buys under a particular read model.]

#sub[Trial networks and gaps in coverage]
#cite("10.1002/agj2.70023",[Krause and colleagues]) study environmental variation and groupings in the underlying soybean network. #cite("10.1007/s00122-023-04470-3",[Longitudinal analyses]) also use the archival material. We share an underlying source with this literature. Our target is a masked adjusted mean under a fixed reading budget. Reuse of the network supplies no independent replication of its agronomic conclusions.

#sub[Which entries should overlap?]
#cite("10.1002/tpg2.20150",[Research on sparse testing]) and #cite("10.1002/tpg2.20558",[work on resource allocation in multi-environment trials]) address common entries, overlap and scarcity in trial designs. We hold the realized roster fixed. Changing reads after harvest answers a different question from designing the trial.

#sub[Costed estimators and robust decisions]
#site("https://arxiv.org/abs/1811.04988",[Gorodetsky and colleagues]) analyze approximate control variates under comparable budgets and unknown auxiliary means. Our donor contrast has the same broad variance-reduction motivation. Here one target is hidden, shift constraints operate separately at two sites, and each donor read costs one.

#site("https://stoye.economics.cornell.edu/docs/ManyTreatments.pdf",[Stoye's treatment-choice analysis]) illustrates minimax regret and randomization under incomplete information. Our set of actions, loss and domain differ. The exact threshold, the common-chord certificates and the numerical examples refer only to the decision class specified here.

#guide[This comparison is selective. No claim of priority is made for sparse sampling, control variates, minimax regret, the algebraic tools or a universal design rule. The interval decisions on pages 11–13 are exploratory extensions.]

#start("16","Reproduction",[Sources, files and responsibility])
#sub[Source and scope of reuse]
Matheus Dalsente Krause and William Dale Beavis, #cite("10.32614/CRAN.package.SoyURT",[SoyURT 1.0.0]), 2022. The #site("https://cran.r-project.org/web/packages/SoyURT/index.html",[package record]) lists CC BY 4.0. We use its public trial means to construct common rosters, mask targets and compute dimensionless ratios. See the analysis source note for the exact input endpoint, field rules and digest.

Separate cooperative reports include restrictions on reproducing their contents. This publication contains our own methods and aggregate comparisons. It reproduces no annual report statements, reported measurements, participant codes, site labels or raw records. Access the statistical input directly from the cited provider.

#sub[Reproducible steps]
#let url=if draft {""} else {repo+"/tree/"+rev}
#guide[
  #if draft { [Local build from the staged package.] } else [
    #site(url,[Pinned source and instructions]) #linebreak()
    #mark(rev,c:ink,sz:8.6pt) #linebreak()
    #cite(doi,[Report, supporting tables and exact certificates]) #h(4pt) #mark(doi)
  ]
]
Run the top-level verification script with the bundled tables. The independent checker reconstructs the regret bounds from rational witnesses using the Python standard library. The full raw-data replay needs the pinned input and also uses just the standard library. Reproduction instructions include commands for rebuilding the document. The integer and interval analyses are deterministic.

#sub[Authorship and terms]
Ran Baixin is responsible for this report. OpenAI Codex (GPT-6) assisted with design, mathematical reasoning, software, verification, writing and layout. This is a technical report without peer review.

#small[The original report and aggregate material are released under #site("https://creativecommons.org/licenses/by/4.0/",[CC BY 4.0]). Original software is released under #site("https://www.apache.org/licenses/LICENSE-2.0",[Apache-2.0]). The source data and referenced publications retain their own terms. Version 1.0.0.]

