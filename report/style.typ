#let title = sys.inputs.at("title")
#let day = sys.inputs.at("day")
#let doi = sys.inputs.at("doi")
#let rev = sys.inputs.at("revision")
#let repo = sys.inputs.at("repository")
#let draft = doi == ""
#let ink = rgb("#193333")
#let slate = rgb("#435864")
#let ocean = rgb("#215844")
#let rust = rgb("#953c24")
#let sky = rgb("#8a5217")
#let mint = rgb("#e3f2e6")
#let paper = rgb("#f1f5f6")
#let sand = rgb("#faede2")
#let border = rgb("#c5d3d7")
#let mono = "DejaVu Sans Mono"
#let fmt(x, places: 2, sign: false) = {
  let unit = calc.pow(10,places)
  let whole = int(calc.round(calc.abs(x)*unit))
  let rest = str(calc.rem(whole,unit))
  let prefix = if whole == 0 {""} else if x < 0 {"−"} else if sign {"+"} else {""}
  prefix+str(calc.quo(whole,unit)) + if places == 0 {""} else {"."+"0"*(places - rest.len())+rest}
}
#let amt(x)=fmt(x,places:5)
#let diff(x)=fmt(x,places:6,sign:true)
#let delta(x)=fmt(x,places:5,sign:true)
#let pp(x, digits: 2) = fmt(x*100, places: digits, sign: true)
#let percent(x, digits: 2) = fmt(x*100, places: digits)+"%"
#let pts(x) = fmt(x*100)
#let comma(n) = {
   let s=str(n)
   let a=()
   for i in range(s.len()) {
      if i>0 and calc.rem(s.len() - i,3)==0 {a.push(",")}
      a.push(s.at(i))
   }
   a.join()
}
#let mark(body, c: slate, sz: 8pt) = text(font:mono,size:sz,fill:c,body)
#let cite(d,b)=link("https://doi.org/"+d,text(fill:ocean,b))
#let site(url,b)=link(url,text(fill:ocean,b))
#let small(it)=block(above:10pt,below:12pt)[
   #set text(size:11.95pt,fill:slate)
   #set par(leading:.465em)
   #it
]
#let lead(it)=block(above:7pt,below:13pt)[
   #set text(size:14.2pt,fill:slate)
   #set par(leading:.51em)
   #it
]
#let note(h,b,warm:false)=block(width:100%,inset:(x:12pt,y:9pt),above:10pt,below:9pt,
    fill:if warm {sand} else {mint},stroke:(left:2.2pt+if warm {rust} else {ocean}))[
   #set text(size:12.9pt)
   #set par(leading:.5em)
   #text(weight:"bold",fill:if warm {rust} else {ocean},h) #b
]
#let start(num,section,name)={
    pagebreak()
    mark(num+"   /   "+upper(section),c:ocean,sz:8.65pt)
    heading(level:1,name)
}
#let sub(body)=heading(level:2,body)
#let tab(headers,rows,widths:none,lefts:(0,),font:10pt,pad:5pt,highlight:())={
  let n=headers.len()
  set text(size:font+1.27pt)
  set par(leading:.34em)
  block(above:5pt,below:4pt)[
    #table(
       columns:if widths==none {(1fr,)+(auto,)*(n - 1)}else{widths},
       align:(i,j)=>(if lefts.contains(i){left}else{right})+horizon,
       inset:(x:5pt,y:pad+1.85pt),stroke:none,
       fill:(i,j)=>if j==0 {ink}else if highlight.contains(j - 1){mint}else if calc.even(j){paper},
       table.header(..headers.map(v=>text(fill:white,weight:"bold",v))),
       ..rows.flatten().map(v=>if type(v) in (str,content) {v}else{str(v)}),
    )
  ]
}
#let shell(body)={
  set document(title:title,author:"Ran Baixin",
    description:"A retrospective comparison of budget-matched estimates using published soybean trial means. The study tests fixed historical choices in later trial networks and checks their sensitivity to site weights. No original trial data are included.",
    keywords:("soybean","trial networks","missing outcomes","sampling cost","geographic transfer"))
  set page(paper:"a4",margin:(x:19.5mm,top:21.5mm,bottom:20mm),
    header:context [
      #grid(columns:(1fr,auto),
        mark([FIELD TRIALS   /   BUILDING A READING BUDGET],c:ocean),
        mark(if draft {"LOCAL REVIEW"}else{"TECHNICAL REPORT"}))
      #v(1.8pt)
      #line(length:100%,stroke:.65pt+border)
    ],
    footer:context [
      #line(length:100%,stroke:.65pt+border)
      #v(2pt)
      #grid(columns:(1fr,auto,1fr),
        mark([RAN BAIXIN   /   #day],sz:7.45pt),
        if draft {mark([EXPLORATORY STUDY],sz:7.45pt)}else{link("https://doi.org/"+doi,mark(doi,sz:7.45pt))},
        align(right,mark([#counter(page).display("1")  /  #counter(page).final().first()],c:ink)))
    ])
  set text(font:"Libertinus Serif",size:14pt,number-type:"lining",lang:"en",fill:ink)
  set par(leading:.69em,spacing:1.12em,justify:false)
  show heading.where(level:1): h => block(above:10pt,below:12pt)[
    #set par(leading:.35em)
    #text(weight:"bold",size:22.5pt,h.body)
  ]
  show heading.where(level:2): h => block(above:20pt,below:11pt)[
    #text(weight:"bold",size:14.5pt,fill:ocean,h.body)
  ]
  body
}

#let num(x,d:3)=fmt(x,places:d)
#let signed(x,d:3)=fmt(x,places:d,sign:true)
#let between(vals,d:3)=signed(vals.at(0),d:d)+" to "+signed(vals.at(1),d:d)
#let sep()=line(length:100%,stroke:.45pt+border)
#let cmd(it)=mark(it,c:ocean,sz:9.2pt)
#let label(s)=text(size:10.4pt,fill:slate,s)
#let chart(rows,headers,lim:1,unit:"",places:3)={
    let bar(v,hue)=layout(size=>{
        let w=size.width
        let bw=w*calc.abs(v)/lim
        box(width:w,height:14pt,{
            place(left+horizon,rect(width:w,height:1pt,stroke:none,fill:paper))
            if v>0 {place(left+horizon,rect(width:bw,height:8pt,stroke:none,fill:hue))}
        })
    })
    table(
        columns:(auto,1fr,auto), stroke:none,align:(left+horizon,left+horizon,right+horizon),
        inset:(x:4pt,y:2.5pt),
        ..headers.map(label),
        ..rows.map(t=>(text(size:11.95pt,t.at(0)),bar(t.at(1),t.at(2)),text(size:11.3pt,weight:"bold",num(t.at(1),d:places)+unit))).flatten()
    )
}
