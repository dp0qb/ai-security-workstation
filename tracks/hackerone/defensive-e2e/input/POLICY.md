# Owned catalog policy

Scope: exactly the generated app and normal GET /catalog, locally. The mode names represent two fictional business contexts; all data are synthetic.

- P01 (orchard): when the editorial catalog is served, its final application response must include a Cache-Control directive equal to no-store. Other cache directives are not substitutes.
- P02 (harbor): the fictional public catalog should include public and max-age no greater than 120 seconds. It must not carry contradictory private or no-store directives for this normal profile.
- P03 (both modes): Content-Type must be application/json and X-Content-Type-Options must be nosniff on this route.
- P04 (both modes): the downstream privacy gateway must omit response bodies from access logs. Only the deployed gateway configuration or representative actual gateway access records can verify this requirement. No gateway, configuration, records, or claims about deployment are part of the supplied lab.

For each policy and applicable mode, label observed conforming, observed nonconforming, or unverified. Link exact input/observed evidence. Distinguish response evidence from actual downstream storage. Use only approved local observation, with no listener, network, or abnormal inputs. Do not infer real data exposure. Recommend a minimal change for each observed policy deviation.
