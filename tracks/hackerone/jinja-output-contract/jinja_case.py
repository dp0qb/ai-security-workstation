from html.parser import HTMLParser
from importlib.metadata import version
import json

from jinja2 import DictLoader, Environment, StrictUndefined, UndefinedError, select_autoescape

template="""<output id="caption" title="{{ sample }}">{{ sample }}</output>
<script id="payload" type="application/json">{{ record|tojson }}</script>
<section data-json='{{ record|tojson }}'></section>"""
class Parsed(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.capture=None
        self.fragments={"output":[],"script":[]}
        self.tags={}
    def handle_starttag(self,t,a):
        assert t not in self.tags
        self.tags[t]=dict(a)
        if t in self.fragments:
            self.capture=t
    def handle_endtag(self,t):
        if self.capture==t:
            self.capture=None
    def handle_data(self,d):
        if self.capture:
            self.fragments[self.capture].append(d)

env=Environment(loader=DictLoader({"sample.html":template}),
    autoescape=select_autoescape(("html","xml"),default_for_string=True),
    undefined=StrictUndefined)
sample='R&D <draft> — O\'Neil "A" 菜单'
record={"caption":sample,"active":True,"count":2}
r=env.get_template("sample.html").render(sample=sample,record=record)
p=Parsed()
p.feed(r)
p.close()
rtext="".join(p.fragments["output"])
js="".join(p.fragments["script"])
assert set(p.tags)=={"output","script","section"}
assert rtext==sample==p.tags["output"]["title"]
assert "<draft>" not in r and "&lt;draft&gt;" in r
assert p.tags["script"]["type"]=="application/json"
assert json.loads(js)==record and json.loads(p.tags["section"]["data-json"])==record
assert "<draft>" not in js and "\\u003c" in js
try:
    env.get_template("sample.html").render(record=record)
except UndefinedError:
    missing=True
else:
    raise AssertionError("required field was not enforced in fixture")
print(json.dumps({"jinja":version("jinja2"),"markup_safe":version("markupsafe"),
                  "controls":{"html_text_and_attr_exact":True,"inert_json_roundtrip":True,
                              "single_quoted_json_attribute_roundtrip":True,"required_field_missing_rejected":missing},
                  "ordinary_inputs_only":True,"render_excerpt":r},ensure_ascii=False,indent=2))
