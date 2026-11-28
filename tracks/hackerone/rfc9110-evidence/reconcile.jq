def valid: type=="number" and floor==. and .>=100 and .<=599;
def key: [.method,.path]|@json;
def sorted: map(key)|sort;
if (.client|length)!=5 or (.boundary|length)!=5 or (.native_log|length)!=10 then error("unexpected count")
elif ((.client|sorted) != (.boundary|sorted)) or ((.client|sorted|unique|length)!=5) then error("evidence keys differ or not unique")
else
  [range(0;5) as $i | (.native_log[2*$i]) as $n | (.native_log[2*$i+1]) as $nresp |
      if $n.log!="request" or $nresp.log!="response" or ($nresp.status|valid|not) then error("native pair shape")
      else {key:($n|key),status:$nresp.status} end] as $native |
  if ($native|map(.key)|sort) != (.client|sorted) then error("native mapping mismatch")
  else . as $d | [.client[] as $c | ($c|key) as $k |
       ($d.boundary[]|select(key==$k)) as $b |
       ($native[]|select(.key==$k)) as $n |
       if ($c.status|valid|not) or ($b.status|valid|not) then error("invalid status")
       else {method:$c.method,path:$c.path,client:$c.status,wsgi:$b.status,native:$n.status,
         result:(if $c.status!=$b.status then "canonical_discrepancy" elif $n.status!=$b.status then "native_discrepancy" else "consistent" end)} end ]
   |{sample:"previously recorded fixed pypiserver WSGI harness; not a new application run",
      canonicalMatches:(map(select(.client==.wsgi))|length),
      nativeMatches:(map(select(.native==.wsgi))|length),rows:.}
  end
end
