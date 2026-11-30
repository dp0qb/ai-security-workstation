"""Independently compare terminal outcomes, XML cases, and collected exit codes."""
import json
from pathlib import Path
import re,xml.etree.ElementTree as ET
verify={
'mixed':({'ordinary_pass':'PASSED','ordinary_fail':'FAILED','ordinary_skip':'SKIPPED','expected_failure':'XFAIL','unexpected_pass':'XPASS'},1),
'green':({'ordinary_pass':'PASSED','ordinary_skip':'SKIPPED','expected_failure':'XFAIL','unexpected_pass':'XPASS'},0),
'strict':({'strict_unexpected_pass':'FAILED'},1),
}
record={}
for label,(exact,code) in verify.items():
  term=Path(label+'.terminal').read_text()
  found=dict(re.findall(r'^test_outcomes\.py::test_(\S+) (PASSED|FAILED|SKIPPED|XFAIL|XPASS)\b',term,re.M))
  assert found==exact,(label,found,exact)
  assert int(Path(label+'.exit').read_text())==code
  suite=ET.parse(label+'.xml').getroot().find('testsuite')
  assert int(suite.attrib['tests'])==len(exact)
  skipped=int(suite.attrib['skipped']); failures=int(suite.attrib['failures']); errors=int(suite.attrib['errors'])
  expected_skipped=sum(v in ('XFAIL','SKIPPED') for v in exact.values())
  assert skipped==expected_skipped and failures==sum(v=='FAILED' for v in exact.values()) and errors==0
  cases={c.attrib['name'].removeprefix('test_'):c for c in suite.findall('testcase')}
  assert set(cases)==set(exact)
  for name,outcome in exact.items():
    c=cases[name]; k=[ch.tag for ch in c if ch.tag in ('error','skipped','failure')]
    assert k==({'FAILED':['failure'],'XFAIL':['skipped'],'SKIPPED':['skipped']}.get(outcome,[]))
    if outcome in ('XFAIL','SKIPPED'):
      assert c.find('skipped').attrib['type']==('pytest.xfail' if outcome=='XFAIL' else 'pytest.skip')
  if label=='strict': assert 'XPASS(strict)' in cases['strict_unexpected_pass'].find('failure').attrib['message']
  record[label]=dict(exit=code,exact=found,xml=dict(tests=int(suite.attrib['tests']),skipped=skipped,failures=failures,errors=errors,implicit_pass=int(suite.attrib['tests'])-skipped-failures-errors))
print(json.dumps(record,indent=2))
